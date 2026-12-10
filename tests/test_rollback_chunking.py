"""
Regression tests for chunked 1-Click Rollback (Cloudflare Workers 50-subrequest limit fix).
Verifies:
1. Runtime execution of SnapshotEngine.rollbackToSnapshot across 31 products enforces <= 50
   subrequests per invocation and completes 31/31 products without hitting Too many subrequests.
2. Invalid or mismatched rollbackSessionId is rejected on offset > 0.
3. Static contracts in types.ts, snapshot.ts, index.ts, and ui.ts.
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


class TestRollbackChunking(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.types_ts = read_repo_file("cloudflare_worker/src/types.ts")
        cls.snapshot_ts = read_repo_file("cloudflare_worker/src/snapshot.ts")
        cls.index_ts = read_repo_file("cloudflare_worker/src/index.ts")
        cls.ui_ts = read_repo_file("cloudflare_worker/src/ui.ts")

    def test_static_chunked_rollback_contracts(self) -> None:
        self.assertIn("export interface RollbackSessionState", self.types_ts)
        self.assertIn("completed?: boolean;", self.types_ts)
        self.assertIn("nextOffset?: number | null;", self.types_ts)
        self.assertIn("rollbackSessionId?: string;", self.types_ts)

        self.assertIn("export const ROLLBACK_CHUNK_SIZE = 6;", self.snapshot_ts)
        self.assertIn("state/${this.shop}/rollback_session.json", self.snapshot_ts)
        self.assertIn("if (offset === 0) {", self.index_ts)
        self.assertIn("if (result.completed !== false) {", self.index_ts)
        self.assertIn("ROLLBACK_SESSION_EXPIRED", self.index_ts)

        self.assertIn("data.completed === false && typeof data.nextOffset === 'number'", self.ui_ts)
        self.assertIn("payload.rollbackSessionId = rollbackSessionId;", self.ui_ts)
        self.assertIn("} catch (e) {\n        closeRollbackModal();", self.ui_ts)

    def test_runtime_31_products_chunked_rollback_under_50_subrequest_limit(self) -> None:
        node_bin = shutil.which("node")
        if not node_bin or not ESBUILD_BIN.exists():
            self.skipTest("node or esbuild binary not available in PATH")

        ts_driver = f"""
import {{ SnapshotEngine }} from "{(REPO_ROOT / 'cloudflare_worker/src/snapshot.ts').as_posix()}";
import {{ ShopifyVariantManager }} from "{(REPO_ROOT / 'cloudflare_worker/src/shopify.ts').as_posix()}";

const SHOP = "chunk-test-31.myshopify.com";
const PRODUCT_COUNT = 31;

function buildProducts(withClean) {{
  const list = [];
  for (let i = 1; i <= PRODUCT_COUNT; i++) {{
    list.push({{
      productId: `gid://shopify/Product/${{1000 + i}}`,
      productTitle: `Product ${{i}}`,
      originalMediaList: [{{ id: `gid://shopify/MediaImage/${{3000 + i}}`, url: `https://cdn.shopify.com/img_${{i}}.jpg`, alt: "" }}],
      cleanAdImageUrl: withClean ? `https://r2.example.com/clean_${{i}}.jpg` : undefined,
      variants: [{{
        variantId: `gid://shopify/ProductVariant/${{2000 + i}}`,
        title: "Default",
        originalMediaId: `gid://shopify/MediaImage/${{3000 + i}}`,
        originalImageUrl: `https://cdn.shopify.com/img_${{i}}.jpg`,
        cleanAdImageUrl: withClean ? `https://r2.example.com/clean_var_${{i}}.jpg` : undefined,
      }}],
    }});
  }}
  return list;
}}

function makeGqlNode(p) {{
  return {{
    id: p.productId,
    title: p.productTitle,
    media: {{ edges: p.originalMediaList.map((m) => ({{ node: {{ id: m.id, image: {{ url: m.url }}, alt: "" }} }})) }},
    variants: {{
      edges: p.variants.map((v) => ({{
        node: {{
          id: v.variantId,
          title: v.title,
          media: {{ edges: [{{ node: {{ id: v.originalMediaId }} }}] }},
          cleanAdImageMetafield: v.cleanAdImageUrl ? {{ value: v.cleanAdImageUrl }} : undefined,
        }},
      }})),
    }},
    cleanAdImageMetafield: p.cleanAdImageUrl ? {{ value: p.cleanAdImageUrl }} : undefined,
  }};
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
  const env = {{ SNAPSHOT_BUCKET: r2, ENVIRONMENT: "production", SHOPIFY_SHOP: SHOP }};
  const liveProducts = buildProducts(true);
  const baselineProducts = buildProducts(false);
  const snapshotId = "snap_chunk_test_baseline";
  await r2.put(`snapshots/${{SHOP}}/${{snapshotId}}.json`, JSON.stringify({{
    snapshotId,
    shop: SHOP,
    createdAt: "2026-12-10T00:00:00Z",
    totalProducts: PRODUCT_COUNT,
    totalVariants: PRODUCT_COUNT,
    products: Object.fromEntries(baselineProducts.map((p) => [p.productId, p])),
  }}));

  let perInvocationFetchCount = 0;
  const invocationCounts = [];

  globalThis.fetch = async (_input, init) => {{
    perInvocationFetchCount++;
    if (perInvocationFetchCount > 50) {{
      throw new Error("Too many subrequests by single Worker invocation.");
    }}
    const bodyStr = typeof init?.body === "string" ? init.body : "";
    if (bodyStr.includes("metafieldsDelete")) {{
      const parsed = JSON.parse(bodyStr);
      const deleted = (parsed.variables?.metafields || []).map((m) => ({{
        ownerId: m.ownerId, namespace: m.namespace, key: m.key,
      }}));
      return new Response(JSON.stringify({{ data: {{ metafieldsDelete: {{ deletedMetafields: deleted, userErrors: [] }} }} }}), {{ status: 200 }});
    }}
    return new Response(JSON.stringify({{
      data: {{
        products: {{
          pageInfo: {{ hasNextPage: false, endCursor: null }},
          edges: liveProducts.map((p) => ({{ cursor: p.productId, node: makeGqlNode(p) }})),
        }},
      }},
    }}), {{ status: 200 }});
  }};

  const engine = new SnapshotEngine(env, SHOP);
  const vm = new ShopifyVariantManager(SHOP, "shpat_live_test", env);

  let offset = 0;
  let sessionId = undefined;
  let finalResult = null;
  let midChunkLastRollbackDiffCount = 0;
  let idempotentRetryRestoredCount = -1;
  while (true) {{
    perInvocationFetchCount = 0;
    const res = await engine.rollbackToSnapshot(vm, snapshotId, {{ offset, sessionId }});
    invocationCounts.push(perInvocationFetchCount);
    if (res.completed !== false) {{
      finalResult = res;
      break;
    }}
    if (offset === 0) {{
      const midRaw = r2.store.get(`state/${{SHOP}}/last_rollback.json`);
      midChunkLastRollbackDiffCount = midRaw ? JSON.parse(midRaw).productDataDiffs.length : 0;
      // Idempotent retry of already-processed offset=0? No, offset=6 is next; test retry with offset=1 (< nextOffset)
      const retryRes = await engine.rollbackToSnapshot(vm, snapshotId, {{ offset: 1, sessionId: res.rollbackSessionId }});
      idempotentRetryRestoredCount = retryRes.restoredCount;
    }}
    offset = res.nextOffset;
    sessionId = res.rollbackSessionId;
  }}

  // Verify invalid/missing session rejection and out-of-order offset rejection
  let rejectedInvalidSession = false;
  try {{
    await engine.rollbackToSnapshot(vm, snapshotId, {{ offset: 6, sessionId: "wrong-session" }});
  }} catch (e) {{
    rejectedInvalidSession = String(e).includes("Rollback session expired or invalid");
  }}
  let rejectedMissingSession = false;
  try {{
    await engine.rollbackToSnapshot(vm, snapshotId, {{ offset: 6 }});
  }} catch (e) {{
    rejectedMissingSession = String(e).includes("Rollback session expired or invalid");
  }}

  console.log(JSON.stringify({{
    completed: finalResult.completed,
    restoredCount: finalResult.restoredCount,
    diffsCount: finalResult.productDataDiffs.length,
    invocationCounts,
    maxSubrequestsPerInvocation: Math.max(...invocationCounts),
    midChunkLastRollbackDiffCount,
    idempotentRetryRestoredCount,
    sessionClearedInR2: !r2.store.has(`state/${{SHOP}}/rollback_session.json`),
    rejectedInvalidSession,
    rejectedMissingSession,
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
            self.assertTrue(data["completed"])
            self.assertEqual(data["restoredCount"], 31)
            self.assertEqual(data["diffsCount"], 31)
            self.assertEqual(data["midChunkLastRollbackDiffCount"], 31)
            self.assertEqual(data["idempotentRetryRestoredCount"], 6)
            self.assertLessEqual(data["maxSubrequestsPerInvocation"], 20)
            self.assertGreater(len(data["invocationCounts"]), 1)
            self.assertTrue(data["sessionClearedInR2"])
            self.assertTrue(data["rejectedInvalidSession"])
            self.assertTrue(data["rejectedMissingSession"])


if __name__ == "__main__":
    unittest.main()
