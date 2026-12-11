/**
 * Fail-Safe Admin Lifecycle Notification Dispatcher (Slack / Discord / Generic Webhook)
 *
 * Security & Reliability invariants:
 * - Strictly enforces HTTPS and rejects private/loopback/metadata IP targets (SSRF defense).
 * - Never includes secrets, access tokens, or customer PII in notification payloads.
 * - Uses a 5-second timeout and swallows all network/runtime errors so core OAuth,
 *   billing, and webhook flows are never impacted.
 */

import type { AdminAlertEventType, Env } from "./types";

export interface AdminAlertPayload {
  event: AdminAlertEventType;
  shop: string;
  environment?: string;
  planStatus?: string;
  details?: Record<string, string | number | boolean | undefined>;
}

const PRIVATE_OR_LOCAL_HOST_PATTERNS: RegExp[] = [
  /^localhost$/i,
  /\.local$/i,
  /\.internal$/i,
  /^127\./,
  /^10\./,
  /^192\.168\./,
  /^169\.254\./,
  /^0\./,
  /^172\.(1[6-9]|2\d|3[0-1])\./,
  /^\[?::1\]?$/,
  /^\[?fe80:/i,
  /^\[?fc00:/i,
  /^\[?fd/i,
];

/**
 * Validates that an alert webhook URL is safe to call (HTTPS only, no SSRF targets).
 */
export function isSafeAlertWebhookUrl(rawUrl: string | undefined): boolean {
  if (!rawUrl || typeof rawUrl !== "string") return false;
  const trimmed = rawUrl.trim();
  if (!trimmed) return false;

  try {
    const parsed = new URL(trimmed);
    if (parsed.protocol !== "https:") return false;
    const hostname = parsed.hostname.toLowerCase();
    if (!hostname) return false;
    for (const pattern of PRIVATE_OR_LOCAL_HOST_PATTERNS) {
      if (pattern.test(hostname)) return false;
    }
    return true;
  } catch {
    return false;
  }
}

function getEventPresentation(event: AdminAlertEventType): {
  emoji: string;
  title: string;
  color: number;
} {
  switch (event) {
    case "APP_INSTALLED":
      return { emoji: "🎉", title: "New Store Installed", color: 0x2ecc71 };
    case "BILLING_TRIAL_STARTED":
      return { emoji: "🚀", title: "14-Day Free Trial Started", color: 0x3498db };
    case "BILLING_ACTIVATED":
      return { emoji: "💰", title: "Paid Subscription Activated ($65/mo)", color: 0x27ae60 };
    case "BILLING_DECLINED":
      return { emoji: "⚠️", title: "Billing Approval Declined (Follow-Up Opportunity)", color: 0xf39c12 };
    case "APP_UNINSTALLED":
      return { emoji: "👋", title: "App Uninstalled", color: 0xe74c3c };
  }
}

/**
 * Formats notification body for Discord or Slack/Generic webhooks.
 */
export function buildAdminAlertBody(
  webhookUrl: string,
  payload: AdminAlertPayload
): Record<string, unknown> {
  const { emoji, title, color } = getEventPresentation(payload.event);
  const envLabel = payload.environment || "production";
  const detailLines: string[] = [
    `• Shop: ${payload.shop}`,
    `• Environment: ${envLabel}`,
  ];
  if (payload.planStatus) {
    detailLines.push(`• Plan Status: ${payload.planStatus}`);
  }
  if (payload.details) {
    for (const [k, v] of Object.entries(payload.details)) {
      if (v !== undefined) {
        detailLines.push(`• ${k}: ${String(v)}`);
      }
    }
  }

  const isDiscord =
    webhookUrl.includes("discord.com/api/webhooks/") ||
    webhookUrl.includes("discordapp.com/api/webhooks/");

  if (isDiscord) {
    return {
      content: `${emoji} **[AdFeed Clean] ${title}** — \`${payload.shop}\``,
      embeds: [
        {
          title: `${emoji} ${title}`,
          color,
          description: detailLines.join("\n"),
          timestamp: new Date().toISOString(),
        },
      ],
    };
  }

  // Slack Incoming Webhook & Generic JSON Webhook compatible format
  return {
    text: `${emoji} *[AdFeed Clean] ${title}*\n${detailLines.join("\n")}`,
    event: payload.event,
    shop: payload.shop,
    environment: envLabel,
    planStatus: payload.planStatus ?? null,
    timestamp: new Date().toISOString(),
  };
}

/**
 * Dispatches an asynchronous, fail-safe admin notification when ADMIN_ALERT_WEBHOOK_URL is configured.
 * Returns true if dispatched and accepted (2xx), false otherwise. Never throws.
 */
export async function dispatchAdminAlert(
  env: Pick<Env, "ADMIN_ALERT_WEBHOOK_URL" | "ENVIRONMENT">,
  payload: AdminAlertPayload
): Promise<boolean> {
  const webhookUrl = env.ADMIN_ALERT_WEBHOOK_URL?.trim();
  if (!webhookUrl) return false;

  if (!isSafeAlertWebhookUrl(webhookUrl)) {
    console.warn("[AdminAlert] Skipped unsafe ADMIN_ALERT_WEBHOOK_URL (SSRF guard).");
    return false;
  }

  try {
    const body = buildAdminAlertBody(webhookUrl, {
      ...payload,
      environment: payload.environment || env.ENVIRONMENT || "production",
    });

    const resp = await fetch(webhookUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(5_000),
    });

    if (!resp.ok) {
      console.warn(`[AdminAlert] Webhook responded with HTTP ${resp.status} for ${payload.event}`);
      return false;
    }
    return true;
  } catch (err: unknown) {
    console.warn("[AdminAlert] Non-fatal error sending alert:", err);
    return false;
  }
}
