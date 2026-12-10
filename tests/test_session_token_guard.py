"""
Regression tests for App Bridge Session Token handling & Self-Healing guardrails.
Verifies:
1. Expired or forged Bearer JWTs return 401 SESSION_TOKEN_EXPIRED and NEVER delete
   state/{shop}/auth.json or reset billing state to CANARY_TRIAL (prevents 60s expiry
   breakage during long-running rollback/batch and unauthenticated DoS).
2. Legitimate Session Tokens within 5s clock skew are accepted.
3. No loose err.message.includes("401") remains in index.ts.
4. ui.ts apiFetch retries once on SESSION_TOKEN_EXPIRED and checkAuthAndHandleRedirect
   does not trigger OAuth redirect for SESSION_TOKEN_EXPIRED.
5. docs/SYSTEM_DESIGN.md documents SESSION_TOKEN_EXPIRED.
"""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ESBUILD_BIN = REPO_ROOT / "cloudflare_worker" / "node_modules" / ".bin" / "esbuild"


def read_repo_file(rel_path: str) -> str:
    return (REPO_ROOT / rel_path).read_text(encoding="utf-8")


class TestSessionTokenGuard(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.index_ts = read_repo_file("cloudflare_worker/src/index.ts")
        cls.ui_ts = read_repo_file("cloudflare_worker/src/ui.ts")
        cls.design_md = read_repo_file("docs/SYSTEM_DESIGN.md")

    def test_static_session_token_and_auth_guard_contracts(self) -> None:
        self.assertIn("async function resolveTenantTokenWithStatus(", self.index_ts)
        self.assertIn('if (tokenResolution.reason === "store_token_missing") {', self.index_ts)
        self.assertIn('if (tokenResolution.reason === "session_token_invalid") {', self.index_ts)
        self.assertIn('code: "SESSION_TOKEN_EXPIRED"', self.index_ts)
        self.assertIn("function isShopifyAuthFailure(err: unknown): boolean", self.index_ts)
        self.assertNotIn('err.message.includes("401")', self.index_ts)
        self.assertNotIn("if (bearerToken) {\n            await clearInvalidShopAuth", self.index_ts)

        self.assertIn("errData && errData.code === 'SESSION_TOKEN_EXPIRED'", self.ui_ts)
        self.assertIn("if (data.code === 'SESSION_TOKEN_EXPIRED') return false;", self.ui_ts)
        self.assertIn("SESSION_TOKEN_EXPIRED", self.design_md)

    def test_runtime_forged_and_expired_jwt_never_reset_auth_or_billing(self) -> None:
        node_bin = shutil.which("node")
        if not node_bin or not ESBUILD_BIN.exists():
            self.skipTest("node or esbuild binary not available in PATH")

        ts_driver = f"""
import worker from "{(REPO_ROOT / 'cloudflare_worker/src/index.ts').as_posix()}";

const SHOP = "guard-test-shop.myshopify.com";
const SECRET = "test_shopify_api_secret_12345";
const API_KEY = "test_api_key_abc";

function b64url(input) {{
  const str = typeof input === "string" ? input : String.fromCharCode(...new Uint8Array(input));
  return btoa(str).replace(/\\+/g, "-").replace(/\\//g, "_").replace(/=+$/g, "");
}}

async function signJwt(payload) {{
  const header = b64url(JSON.stringify({{ alg: "HS256", typ: "JWT" }}));
  const body = b64url(JSON.stringify(payload));
  const data = `${{header}}.${{body}}`;
  const key = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(SECRET),
    {{ name: "HMAC", hash: "SHA-256" }},
    false,
    ["sign"]
  );
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(data));
  return `${{data}}.${{b64url(sig)}}`;
}}

function createMockR2() {{
  const store = new Map();
  return {{
    store,
    async get(key) {{
      const v = store.get(key);
      if (v === undefined) return null;
      return {{ async json() {{ return JSON.parse(v); }}, async text() {{ return v; }} }};
    }},
    async put(key, val) {{ store.set(key, String(val)); }},
    async delete(key) {{ store.delete(key); }},
    async list() {{ return {{ objects: [] }}; }},
  }};
}}

async function main() {{
  const r2 = createMockR2();
  await r2.put(`state/${{SHOP}}/auth.json`, JSON.stringify({{
    shop: SHOP,
    accessToken: "shpat_valid_offline_token",
    scope: "read_products,write_products",
    installedAt: "2026-12-01T00:00:00Z",
  }}));
  await r2.put(`state/${{SHOP}}/billing.json`, JSON.stringify({{
    shop: SHOP,
    planStatus: "ACTIVE",
    subscriptionId: "gid://shopify/AppSubscription/999",
    canaryUsedCount: 0,
    canaryLimit: 5,
    trialProcessedCount: 0,
    trialCapLimit: 50,
    monthlyUsageCount: 10,
    monthlyIncludedCount: 500,
    autoSyncEnabled: true,
    circuitBreakerTripped: false,
    updatedAtMs: Date.now(),
  }}));

  const env = {{
    SNAPSHOT_BUCKET: r2,
    ENVIRONMENT: "production",
    SHOPIFY_SHOP: "primary-other.myshopify.com",
    SHOPIFY_API_KEY: API_KEY,
    SHOPIFY_API_SECRET: SECRET,
  }};
  const ctx = {{ waitUntil() {{}}, passThroughOnException() {{}} }};

  // 1. Forged Bearer JWT (unauthenticated DoS attempt)
  const reqForged = new Request(`https://worker.example/api/rollback?shop=${{SHOP}}`, {{
    method: "POST",
    headers: {{
      "Content-Type": "application/json",
      "Authorization": "Bearer eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJhdHRhY2tlciJ9.invalid_sig",
    }},
    body: JSON.stringify({{ shop: SHOP }}),
  }});
  const resForged = await worker.fetch(reqForged, env, ctx);
  const bodyForged = await resForged.json();

  // 2. Real signed JWT expired 20s ago (beyond 5s clock skew)
  const nowSec = Math.floor(Date.now() / 1000);
  const expiredJwt = await signJwt({{
    iss: `https://${{SHOP}}/admin`,
    dest: `https://${{SHOP}}`,
    aud: API_KEY,
    exp: nowSec - 20,
    nbf: nowSec - 80,
  }});
  const reqExpired = new Request(`https://worker.example/api/rollback?shop=${{SHOP}}`, {{
    method: "POST",
    headers: {{
      "Content-Type": "application/json",
      "Authorization": `Bearer ${{expiredJwt}}`,
    }},
    body: JSON.stringify({{ shop: SHOP }}),
  }});
  const resExpired = await worker.fetch(reqExpired, env, ctx);
  const bodyExpired = await resExpired.json();

  // 3. Real signed JWT expired 2s ago (within 5s clock skew) -> passes auth gate
  const skewJwt = await signJwt({{
    iss: `https://${{SHOP}}/admin`,
    dest: `https://${{SHOP}}`,
    aud: API_KEY,
    exp: nowSec - 2,
    nbf: nowSec - 62,
  }});
  const reqSkew = new Request(`https://worker.example/api/snapshot/list?shop=${{SHOP}}`, {{
    method: "GET",
    headers: {{ "Authorization": `Bearer ${{skewJwt}}` }},
  }});
  const resSkew = await worker.fetch(reqSkew, env, ctx);

  const authStillExists = r2.store.has(`state/${{SHOP}}/auth.json`);
  const billingAfter = JSON.parse(r2.store.get(`state/${{SHOP}}/billing.json`));

  console.log(JSON.stringify({{
    forgedStatus: resForged.status,
    forgedCode: bodyForged.code,
    expiredStatus: resExpired.status,
    expiredCode: bodyExpired.code,
    skewStatus: resSkew.status,
    authStillExists,
    billingPlanAfter: billingAfter.planStatus,
  }}));
}}

main();
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            ts_path = Path(tmpdir) / "driver.ts"
            mjs_path = Path(tmpdir) / "driver.mjs"
            ts_path.write_text(ts_driver, encoding="utf-8")

            build_proc = subprocess.run(
                [str(ESBUILD_BIN), str(ts_path), "--bundle", "--platform=node", "--format=esm", f"--outfile={mjs_path}"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(build_proc.returncode, 0, f"esbuild failed: {build_proc.stderr}")

            run_proc = subprocess.run(
                [node_bin, str(mjs_path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(run_proc.returncode, 0, f"node failed: {run_proc.stderr}\n{run_proc.stdout}")
            data = json.loads(run_proc.stdout.strip().splitlines()[-1])
            self.assertEqual(data["forgedStatus"], 401)
            self.assertEqual(data["forgedCode"], "SESSION_TOKEN_EXPIRED")
            self.assertEqual(data["expiredStatus"], 401)
            self.assertEqual(data["expiredCode"], "SESSION_TOKEN_EXPIRED")
            self.assertEqual(data["skewStatus"], 200)
            self.assertTrue(data["authStillExists"])
            self.assertEqual(data["billingPlanAfter"], "ACTIVE")


if __name__ == "__main__":
    unittest.main()
