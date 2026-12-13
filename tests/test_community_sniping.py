"""
Unit tests for scripts/snipe_community.py.
Verifies Atom/RSS parsing, Google Alerts redirect unwrapping, SSRF URL validation,
relevance scoring, template fallback generation, and seen-hash cache persistence.
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import snipe_community  # noqa: E402


SAMPLE_GOOGLE_ALERTS_ATOM = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>Google Alert - promotional overlay</title>
  <entry>
    <id>tag:google.com,2013:googlealerts/feed:111</id>
    <title type="html">Google Merchant Center &lt;b&gt;promotional overlay&lt;/b&gt; on image Shopify</title>
    <link href="https://www.google.com/url?rct=j&amp;sa=t&amp;url=https://www.reddit.com/r/shopify/comments/abc123/gmc_overlay/&amp;ct=ga"/>
    <published>2026-12-11T01:00:00Z</published>
    <content type="html">My Shopify store got disapproved in Google Merchant Center for promotional overlay on image because of sale badges.</content>
  </entry>
  <entry>
    <id>tag:google.com,2013:googlealerts/feed:222</id>
    <title type="html">Unrelated weather post</title>
    <link href="https://example.com/weather"/>
    <published>2026-12-11T01:00:00Z</published>
    <content type="html">Sunny day today.</content>
  </entry>
</feed>
"""

SAMPLE_RSS_2 = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Shopify Forum</title>
    <item>
      <title>Supplier watermark causing Merchant Center disapproval</title>
      <link>https://community.shopify.com/c/google/supplier-watermark/td-p/999</link>
      <pubDate>Fri, 11 Dec 2026 02:00:00 GMT</pubDate>
      <description>Our supplier photos have watermarks and Google Shopping disapproved them.</description>
    </item>
  </channel>
</rss>
"""


class TestCommunitySniping(unittest.TestCase):
    def test_atom_parse_and_google_redirect_unwrap(self) -> None:
        threads = snipe_community.parse_feed_xml(SAMPLE_GOOGLE_ALERTS_ATOM, "https://www.google.com/alerts/feeds/test")
        self.assertEqual(len(threads), 2)
        first = threads[0]
        self.assertEqual(first.url, "https://www.reddit.com/r/shopify/comments/abc123/gmc_overlay/")
        self.assertEqual(first.platform, "Reddit")
        self.assertGreaterEqual(first.relevance_score, 8)
        self.assertEqual(threads[1].relevance_score, 0)

        # Reddit threads MUST strictly exclude app URLs and self-promotion
        reddit_draft, reddit_gen = snipe_community.generate_reply_with_gemini(first, api_key="")
        self.assertEqual(reddit_gen, "template-fallback")
        self.assertFalse(snipe_community.contains_promo_leak(reddit_draft))
        self.assertNotIn(snipe_community.APP_STORE_URL, reddit_draft)
        self.assertIn("Supplemental", reddit_draft)

    def test_rss2_parse_and_fallback_draft(self) -> None:
        threads = snipe_community.parse_feed_xml(SAMPLE_RSS_2, "https://community.shopify.com/rss")
        self.assertEqual(len(threads), 1)
        t = threads[0]
        self.assertEqual(t.platform, "Shopify Community")
        draft, gen = snipe_community.generate_reply_with_gemini(t, api_key="")
        self.assertEqual(gen, "template-fallback")
        self.assertIn(snipe_community.APP_STORE_URL, draft)
        self.assertIn("Supplemental", draft)

    def test_ssrf_guard(self) -> None:
        self.assertTrue(snipe_community.is_safe_public_https_url("https://discord.com/api/webhooks/123/abc"))
        self.assertFalse(snipe_community.is_safe_public_https_url("http://discord.com/api/webhooks/123/abc"))
        self.assertFalse(snipe_community.is_safe_public_https_url("https://127.0.0.1/hook"))
        self.assertFalse(snipe_community.is_safe_public_https_url("https://169.254.169.254/latest/meta-data"))
        self.assertFalse(snipe_community.is_safe_public_https_url("https://localhost/hook"))
        self.assertFalse(snipe_community.is_safe_public_https_url("https://10.0.0.5/hook"))

    def test_cache_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            cache_path = Path(tmpdir) / ".snipe_cache" / "seen_urls.json"
            self.assertEqual(snipe_community.load_seen_hashes(cache_path), [])
            snipe_community.save_seen_hashes(cache_path, ["hash1", "hash2"])
            self.assertEqual(snipe_community.load_seen_hashes(cache_path), ["hash1", "hash2"])

    def test_x_twitter_280_weight_limit(self) -> None:
        en_thread = snipe_community.CommunityThread(
            url="https://x.com/merchant/status/123",
            url_hash="abc123",
            title="Google Merchant Center disapproved my Shopify images for promotional overlay",
            snippet="Can't remove sale badges without hurting conversion.",
            published="2026-12-13T00:00:00Z",
            source_feed="https://www.google.com/alerts/feeds/x",
            relevance_score=10,
            platform="X (Twitter)",
        )
        en_draft, _ = snipe_community.generate_reply_with_gemini(en_thread, api_key="")
        self.assertLessEqual(snipe_community.compute_x_weight(en_draft), 280)
        self.assertIn(snipe_community.APP_STORE_URL, en_draft)

        ja_thread = snipe_community.CommunityThread(
            url="https://x.com/jp_shop/status/456",
            url_hash="def456",
            title="Merchant Centerの画像不承認がプロモーションオーバーレイで出た",
            snippet="Shopifyのセール帯を外したくない。",
            published="2026-12-13T00:00:00Z",
            source_feed="https://www.google.com/alerts/feeds/x",
            relevance_score=10,
            platform="X (Twitter)",
        )
        ja_draft, _ = snipe_community.generate_reply_with_gemini(ja_thread, api_key="")
        self.assertLessEqual(snipe_community.compute_x_weight(ja_draft), 280)
        self.assertIn(snipe_community.APP_STORE_URL, ja_draft)


if __name__ == "__main__":
    unittest.main()
