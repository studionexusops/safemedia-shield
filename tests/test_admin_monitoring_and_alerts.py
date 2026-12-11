"""
Unit & Behavioral Tests for Admin Tenant Funnel Monitor & Lifecycle Alerts.
Verifies:
1. notify.ts SSRF protection (blocks HTTP, localhost, loopback, link-local, RFC1918).
2. notify.ts Slack vs Discord payload formatting and fail-safe no-op when unconfigured.
3. GET /api/admin/tenants enforces strict ADMIN_API_SECRET (403 without secret).
4. GET /api/admin/tenants aggregates multi-tenant R2 billing/auth metadata accurately
   and NEVER exposes accessToken / refreshToken.
5. scripts/check_tenants.py dashboard renderer works cleanly without external calls.
"""
from __future__ import annotations

import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ESBUILD_BIN = REPO_ROOT / "cloudflare_worker" / "node_modules" / ".bin" / "esbuild"
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_tenants  # noqa: E402


class TestAdminMonitoringAndAlerts(unittest.TestCase):
    def _run_node_test(self, entry_rel: str, script_body: str) -> dict:
        if not shutil.which("node") or not ESBUILD_BIN.exists():
            self.skipTest("node or esbuild binary not available in PATH")

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            bundle_path = tmp / "bundle.mjs"
            build_res = subprocess.run(
                [
                    str(ESBUILD_BIN),
                    str(REPO_ROOT / entry_rel),
                    "--bundle",
                    "--format=esm",
                    "--platform=neutral",
                    f"--outfile={bundle_path}",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(
                build_res.returncode,
                0,
                f"esbuild failed for {entry_rel}:\n{build_res.stderr}",
            )

            runner_path = tmp / "runner.mjs"
            runner_path.write_text(script_body.replace("__BUNDLE__", str(bundle_path)), encoding="utf-8")
            run_res = subprocess.run(
                ["node", str(runner_path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(
                run_res.returncode,
                0,
                f"node test failed:\nSTDOUT:\n{run_res.stdout}\nSTDERR:\n{run_res.stderr}",
            )
            return json.loads(run_res.stdout.strip())

    def test_notify_ssrf_and_formatting(self) -> None:
        script = r"""
import { isSafeAlertWebhookUrl, buildAdminAlertBody, dispatchAdminAlert } from "__BUNDLE__";

const allowed = [
  isSafeAlertWebhookUrl("https://hooks.slack.com/services/T000/B000/XXXX"),
  isSafeAlertWebhookUrl("https://discord.com/api/webhooks/12345/abcdef"),
];
const blocked = [
  isSafeAlertWebhookUrl("http://hooks.slack.com/services/T000/B000/XXXX"),
  isSafeAlertWebhookUrl("https://localhost/webhook"),
  isSafeAlertWebhookUrl("https://127.0.0.1/webhook"),
  isSafeAlertWebhookUrl("https://169.254.169.254/latest/meta-data"),
  isSafeAlertWebhookUrl("https://10.0.0.5/internal"),
  isSafeAlertWebhookUrl("https://192.168.1.10/hook"),
  isSafeAlertWebhookUrl(""),
  isSafeAlertWebhookUrl(undefined),
];

const discordBody = buildAdminAlertBody("https://discord.com/api/webhooks/123/abc", {
  event: "APP_INSTALLED",
  shop: "demo-store.myshopify.com",
  planStatus: "CANARY_TRIAL",
});
const slackBody = buildAdminAlertBody("https://hooks.slack.com/services/T1/B1/X1", {
  event: "BILLING_ACTIVATED",
  shop: "demo-store.myshopify.com",
  planStatus: "ACTIVE",
});

const noOpResult = await dispatchAdminAlert({ ENVIRONMENT: "production" }, {
  event: "APP_INSTALLED",
  shop: "demo-store.myshopify.com",
});
const unsafeBlockedResult = await dispatchAdminAlert(
  { ENVIRONMENT: "production", ADMIN_ALERT_WEBHOOK_URL: "http://127.0.0.1:9999/hook" },
  { event: "APP_INSTALLED", shop: "demo-store.myshopify.com" }
);

console.log(JSON.stringify({
  allowed,
  blocked,
  hasDiscordEmbeds: Array.isArray(discordBody.embeds) && typeof discordBody.content === "string",
  hasSlackText: typeof slackBody.text === "string" && slackBody.event === "BILLING_ACTIVATED",
  noOpResult,
  unsafeBlockedResult,
}));
"""
        res = self._run_node_test("cloudflare_worker/src/notify.ts", script)
        self.assertEqual(res["allowed"], [True, True])
        self.assertEqual(res["blocked"], [False] * 8)
        self.assertTrue(res["hasDiscordEmbeds"])
        self.assertTrue(res["hasSlackText"])
        self.assertFalse(res["noOpResult"])
        self.assertFalse(res["unsafeBlockedResult"])

    def test_admin_tenants_endpoint_auth_and_aggregation(self) -> None:
        script = r"""
import worker from "__BUNDLE__";

const store = new Map([
  ["state/store-a.myshopify.com/billing.json", JSON.stringify({
    shop: "store-a.myshopify.com",
    planStatus: "CANARY_TRIAL",
    planName: "AdFeed Clean Standard",
    priceUsd: 65,
    trialDays: 14,
    canaryUsedCount: 0,
    canaryLimit: 5,
    trialUsedCount: 0,
    trialLimit: 50,
    monthlyUsageCount: 0,
    monthlyIncludedCount: 500,
    circuitBreakerTripped: false,
    autoSyncEnabled: false,
    updatedAtMs: 1000,
  })],
  ["state/store-a.myshopify.com/auth.json", JSON.stringify({
    shop: "store-a.myshopify.com",
    accessToken: "shpat_SECRET_SHOULD_NEVER_LEAK_A",
    refreshToken: "shprt_SECRET_REFRESH_A",
    scope: "read_products,write_products",
    installedAt: "2026-12-10T10:00:00.000Z",
  })],
  ["state/store-b.myshopify.com/billing.json", JSON.stringify({
    shop: "store-b.myshopify.com",
    planStatus: "ACTIVE",
    planName: "AdFeed Clean Standard",
    priceUsd: 65,
    trialDays: 0,
    canaryUsedCount: 3,
    canaryLimit: 5,
    trialUsedCount: 18,
    trialLimit: 50,
    monthlyUsageCount: 42,
    monthlyIncludedCount: 500,
    circuitBreakerTripped: false,
    autoSyncEnabled: true,
    hasEverSubscribed: true,
    activatedAt: "2026-12-11T01:00:00.000Z",
    updatedAtMs: 3000,
  })],
  ["state/store-b.myshopify.com/auth.json", JSON.stringify({
    shop: "store-b.myshopify.com",
    accessToken: "shpat_SECRET_SHOULD_NEVER_LEAK_B",
    scope: "read_products,write_products",
    installedAt: "2026-12-09T10:00:00.000Z",
  })],
  ["state/store-c.myshopify.com/billing.json", JSON.stringify({
    shop: "store-c.myshopify.com",
    planStatus: "CANARY_TRIAL",
    planName: "AdFeed Clean Standard",
    priceUsd: 65,
    trialDays: 14,
    canaryUsedCount: 2,
    canaryLimit: 5,
    circuitBreakerTripped: true,
    autoSyncEnabled: false,
    updatedAtMs: 2000,
  })],
  ["state/store-c.myshopify.com/auth.json", JSON.stringify({
    shop: "store-c.myshopify.com",
    accessToken: "shpat_SECRET_SHOULD_NEVER_LEAK_C",
    scope: "read_products,write_products",
    installedAt: "2026-12-08T10:00:00.000Z",
    uninstalledAt: "2026-12-10T12:00:00.000Z",
  })],
]);

const mockBucket = {
  async list({ prefix = "" } = {}) {
    const objects = [];
    for (const key of store.keys()) {
      if (key.startsWith(prefix)) objects.push({ key });
    }
    return { objects, truncated: false };
  },
  async get(key) {
    if (!store.has(key)) return null;
    const raw = store.get(key);
    return {
      async json() { return JSON.parse(raw); },
      async text() { return raw; },
    };
  },
  async put(key, val) { store.set(key, String(val)); },
  async delete(key) { store.delete(key); },
};

const env = {
  ENVIRONMENT: "production",
  ADMIN_API_SECRET: "super-secret-admin-key-123",
  SNAPSHOT_BUCKET: mockBucket,
};
const ctx = { waitUntil() {}, passThroughOnException() {} };

const unauthResp = await worker.fetch(new Request("https://example.workers.dev/api/admin/tenants"), env, ctx);
const wrongResp = await worker.fetch(
  new Request("https://example.workers.dev/api/admin/tenants", {
    headers: { "X-Admin-Secret": "wrong-key" },
  }),
  env,
  ctx
);
const okResp = await worker.fetch(
  new Request("https://example.workers.dev/api/admin/tenants", {
    headers: { "X-Admin-Secret": "super-secret-admin-key-123" },
  }),
  env,
  ctx
);
const okText = await okResp.text();
const okJson = JSON.parse(okText);

console.log(JSON.stringify({
  unauthStatus: unauthResp.status,
  wrongStatus: wrongResp.status,
  okStatus: okResp.status,
  leakedSecret: okText.includes("shpat_") || okText.includes("shprt_") || okText.includes("accessToken"),
  summary: okJson.summary,
  tenantShopsOrder: okJson.tenants.map((t) => t.shop),
  followUpFlags: okJson.tenants.map((t) => ({ shop: t.shop, installed: t.installed, needsFollowUp: t.needsFollowUp })),
}));
"""
        res = self._run_node_test("cloudflare_worker/src/index.ts", script)
        self.assertEqual(res["unauthStatus"], 403)
        self.assertEqual(res["wrongStatus"], 403)
        self.assertEqual(res["okStatus"], 200)
        self.assertFalse(res["leakedSecret"], "accessToken/refreshToken must NEVER leak in /api/admin/tenants")
        self.assertEqual(res["summary"]["totalTenants"], 3)
        self.assertEqual(res["summary"]["activeInstalled"], 2)
        self.assertEqual(res["summary"]["uninstalled"], 1)
        self.assertEqual(res["summary"]["killSwitch60d"]["paidOrActiveCount"], 1)
        self.assertEqual(res["summary"]["killSwitch60d"]["installProgressPct"], 15)
        self.assertEqual(
            res["tenantShopsOrder"],
            ["store-b.myshopify.com", "store-c.myshopify.com", "store-a.myshopify.com"],
        )

    def test_cli_dashboard_renderer(self) -> None:
        sample = {
            "success": True,
            "generatedAt": "2026-12-11T04:00:00Z",
            "environment": "production",
            "summary": {
                "totalTenants": 2,
                "activeInstalled": 2,
                "uninstalled": 0,
                "byPlanStatus": {"CANARY_TRIAL": 1, "ACTIVE": 1},
                "totalCanaryImagesUsed": 3,
                "totalTrialImagesUsed": 10,
                "totalMonthlyImagesUsed": 25,
                "killSwitch60d": {
                    "installTarget": 20,
                    "currentInstalls": 2,
                    "installProgressPct": 10,
                    "paidOrActiveCount": 1,
                    "trialActiveCount": 0,
                },
            },
            "tenants": [
                {
                    "shop": "alpha.myshopify.com",
                    "installed": True,
                    "planStatus": "CANARY_TRIAL",
                    "canaryUsedCount": 0,
                    "canaryLimit": 5,
                    "trialUsedCount": 0,
                    "trialLimit": 50,
                    "monthlyUsageCount": 0,
                    "monthlyIncludedCount": 500,
                    "autoSyncEnabled": False,
                    "needsFollowUp": True,
                    "followUpReason": "Installed with 0 canary tests — send Day 0/3 concierge check-in",
                }
            ],
        }
        buf = io.StringIO()
        with redirect_stdout(buf):
            check_tenants.print_dashboard(sample)
        output = buf.getvalue()
        self.assertIn("60-Day Install Goal", output)
        self.assertIn("alpha.myshopify.com", output)
        self.assertIn("[ACTION NEEDED]", output)


if __name__ == "__main__":
    unittest.main()
