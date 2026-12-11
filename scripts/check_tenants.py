#!/usr/bin/env python3
"""
AdFeed Clean: Admin Tenant Funnel & Kill-Switch Monitor CLI

Fetches live tenant install/trial/paid funnel metrics from GET /api/admin/tenants
using ADMIN_API_SECRET and displays a clean summary table plus follow-up alerts.

Usage:
  export ADMIN_API_SECRET="your-admin-secret"
  python3 scripts/check_tenants.py
  python3 scripts/check_tenants.py --url https://safemedia-shield-worker.safemedia.workers.dev
  python3 scripts/check_tenants.py --json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any

DEFAULT_PROD_URL = "https://safemedia-shield-worker.safemedia.workers.dev"


def fetch_tenants(base_url: str, admin_secret: str, timeout_sec: int = 15) -> dict[str, Any]:
    endpoint = f"{base_url.rstrip('/')}/api/admin/tenants"
    req = urllib.request.Request(
        endpoint,
        method="GET",
        headers={
            "X-Admin-Secret": admin_secret,
            "Accept": "application/json",
            "User-Agent": "AdFeedClean-AdminMonitor/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            raw = resp.read().decode("utf-8")
            data = json.loads(raw)
            if not isinstance(data, dict):
                raise RuntimeError("Unexpected JSON response format (expected object).")
            return data
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} from {endpoint}: {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error contacting {endpoint}: {exc.reason}") from exc


def render_progress_bar(current: int, target: int, width: int = 20) -> str:
    if target <= 0:
        return "[" + ("-" * width) + "]"
    ratio = min(1.0, max(0.0, current / target))
    filled = int(round(ratio * width))
    return "[" + ("#" * filled) + ("-" * (width - filled)) + "]"


def print_dashboard(data: dict[str, Any]) -> None:
    summary = data.get("summary", {})
    ks = summary.get("killSwitch60d", {})
    tenants = data.get("tenants", [])

    print("=" * 78)
    print(" AdFeed Clean: Google Shopping — Live Tenant Funnel & 60-Day Kill-Switch Monitor")
    print("=" * 78)
    print(f" Generated At : {data.get('generatedAt', 'N/A')}")
    print(f" Environment  : {data.get('environment', 'N/A')}")
    print("-" * 78)

    install_target = int(ks.get("installTarget", 20))
    current_installs = int(ks.get("currentInstalls", 0))
    install_pct = ks.get("installProgressPct", 0)
    paid_count = int(ks.get("paidOrActiveCount", 0))
    trial_count = int(ks.get("trialActiveCount", 0))

    bar = render_progress_bar(current_installs, install_target)
    print(f" 60-Day Install Goal : {bar} {current_installs}/{install_target} ({install_pct}%)")
    print(
        f" Active Installed    : {summary.get('activeInstalled', 0)}  |  "
        f"Trial Active: {trial_count}  |  Paid Active: {paid_count}  |  "
        f"Uninstalled: {summary.get('uninstalled', 0)}"
    )
    print(
        f" Total Images Used   : Canary={summary.get('totalCanaryImagesUsed', 0)}  "
        f"Trial={summary.get('totalTrialImagesUsed', 0)}  "
        f"Monthly={summary.get('totalMonthlyImagesUsed', 0)}"
    )

    by_plan = summary.get("byPlanStatus", {})
    if by_plan:
        breakdown = ", ".join(f"{k}={v}" for k, v in sorted(by_plan.items()))
        print(f" Plan Breakdown      : {breakdown}")
    print("-" * 78)

    if not tenants:
        print(" No tenants found in R2 yet.")
        print("=" * 78)
        return

    header = (
        f" {'Shop':<32} {'Plan':<18} {'Canary':<7} {'Trial':<7} {'Month':<7} {'Auto':<5} {'Follow-Up'}"
    )
    print(header)
    print("-" * 78)
    for t in tenants:
        shop = str(t.get("shop", ""))[:31]
        plan = str(t.get("planStatus", "UNKNOWN"))[:17]
        if not t.get("installed", True):
            plan = "UNINSTALLED"
        canary = f"{t.get('canaryUsedCount', 0)}/{t.get('canaryLimit', 5)}"
        trial = f"{t.get('trialUsedCount', 0)}/{t.get('trialLimit', 50)}"
        monthly = f"{t.get('monthlyUsageCount', 0)}/{t.get('monthlyIncludedCount', 500)}"
        auto = "ON" if t.get("autoSyncEnabled") else "OFF"
        follow = str(t.get("followUpReason") or "-")
        print(f" {shop:<32} {plan:<18} {canary:<7} {trial:<7} {monthly:<7} {auto:<5} {follow}")

    follow_ups = [t for t in tenants if t.get("needsFollowUp")]
    if follow_ups:
        print("-" * 78)
        print(f" [ACTION NEEDED] {len(follow_ups)} store(s) flagged for concierge follow-up:")
        for t in follow_ups:
            print(f"   - {t.get('shop')}: {t.get('followUpReason')}")
    print("=" * 78)


def main() -> int:
    parser = argparse.ArgumentParser(description="Check AdFeed Clean live tenant funnel metrics.")
    parser.add_argument(
        "--url",
        default=os.environ.get("APP_URL", DEFAULT_PROD_URL),
        help=f"Worker base URL (default: env APP_URL or {DEFAULT_PROD_URL})",
    )
    parser.add_argument(
        "--secret",
        default=os.environ.get("ADMIN_API_SECRET", ""),
        help="Admin API secret (default: env ADMIN_API_SECRET)",
    )
    parser.add_argument("--json", action="store_true", help="Output raw JSON response")
    args = parser.parse_args()

    if not args.secret.strip():
        print(
            "Error: ADMIN_API_SECRET is required. Set env ADMIN_API_SECRET or pass --secret.",
            file=sys.stderr,
        )
        return 2

    try:
        data = fetch_tenants(args.url, args.secret.strip())
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print_dashboard(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
