#!/usr/bin/env python3
"""
AdFeed Clean: Remote Community Sniping & Draft Generator

Fetches recent Google Merchant Center / Shopify image disapproval discussions
from configured RSS/Atom feeds (e.g. Google Alerts RSS, Shopify Community RSS,
Reddit search RSS), filters & deduplicates new threads, generates tailored
non-spammy reply drafts via Gemini API (with safe template fallback), and
dispatches actionable notifications to Discord.

Zero external dependencies (Python 3.11+ standard library only).
"""

from __future__ import annotations

import argparse
import hashlib
import html
import ipaddress
import json
import os
import re
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Any

APP_STORE_URL = "https://apps.shopify.com/adfeed-clean-google-shopping"
DEFAULT_USER_AGENT = "AdFeedClean-CommunityMonitor/1.0 (+https://apps.shopify.com/adfeed-clean-google-shopping)"
DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"

# Default fallback RSS feeds when GOOGLE_ALERTS_RSS_URLS is not set.
# Note: Reddit may rate-limit/403 cloud IPs; failures are gracefully ignored.
DEFAULT_FALLBACK_RSS_URLS = [
    "https://www.reddit.com/r/shopify/search.rss?q=promotional+overlay&sort=new&restrict_sr=1",
    "https://www.reddit.com/r/googleads/search.rss?q=promotional+overlay&sort=new&restrict_sr=1",
    "https://www.reddit.com/r/PPC/search.rss?q=merchant+center+overlay&sort=new&restrict_sr=1",
]

HIGH_SIGNAL_KEYWORDS: tuple[tuple[str, int], ...] = (
    ("promotional overlay", 5),
    ("overlay on image", 5),
    ("プロモーション用のオーバーレイ", 5),
    ("merchant center", 3),
    ("google shopping", 2),
    ("disapproved", 3),
    ("disapproval", 3),
    ("不承認", 3),
    ("text on image", 4),
    ("watermark", 2),
    ("透かし", 2),
    ("sale badge", 3),
    ("セール帯", 3),
    ("image_link", 3),
    ("supplemental feed", 2),
    ("shopify", 2),
)


@dataclass
class CommunityThread:
    """Normalized thread item parsed from an Atom or RSS 2.0 feed."""

    url: str
    url_hash: str
    title: str
    snippet: str
    published: str
    source_feed: str
    relevance_score: int = 0
    platform: str = "Web"


def strip_html(raw_text: str) -> str:
    """Removes HTML tags and collapses whitespace."""
    if not raw_text:
        return ""
    unescaped = html.unescape(raw_text)
    no_tags = re.sub(r"<[^>]+>", " ", unescaped)
    return re.sub(r"\s+", " ", no_tags).strip()


def unwrap_google_redirect_url(raw_url: str) -> str:
    """Extracts the target URL from Google Alerts redirect links (google.com/url?...)."""
    trimmed = (raw_url or "").strip()
    if not trimmed:
        return ""
    try:
        parsed = urllib.parse.urlparse(trimmed)
        if parsed.netloc.endswith("google.com") and parsed.path == "/url":
            qs = urllib.parse.parse_qs(parsed.query)
            for param in ("url", "q"):
                if param in qs and qs[param]:
                    return qs[param][0].strip()
    except Exception:
        pass
    return trimmed


def detect_platform(url: str) -> str:
    lower = url.lower()
    if "reddit.com" in lower:
        return "Reddit"
    if "community.shopify.com" in lower:
        return "Shopify Community"
    if "x.com" in lower or "twitter.com" in lower:
        return "X (Twitter)"
    return "Web"


def compute_relevance_score(title: str, snippet: str) -> int:
    combined = f"{title} {snippet}".lower()
    score = 0
    for kw, weight in HIGH_SIGNAL_KEYWORDS:
        if kw in combined:
            score += weight
    return score


def is_safe_public_https_url(raw_url: str) -> bool:
    """Strict SSRF guard: HTTPS only, no private/loopback/link-local hosts."""
    if not raw_url or not isinstance(raw_url, str):
        return False
    try:
        parsed = urllib.parse.urlparse(raw_url.strip())
        if parsed.scheme != "https":
            return False
        hostname = (parsed.hostname or "").lower()
        if not hostname or hostname in ("localhost", "localhost.localdomain"):
            return False
        if hostname.endswith(".local") or hostname.endswith(".internal"):
            return False

        # Direct IP literal check
        try:
            ip_obj = ipaddress.ip_address(hostname.strip("[]"))
            if (
                ip_obj.is_private
                or ip_obj.is_loopback
                or ip_obj.is_link_local
                or ip_obj.is_reserved
                or ip_obj.is_multicast
            ):
                return False
            return True
        except ValueError:
            pass

        # DNS resolution check (if resolvable in current environment)
        try:
            infos = socket.getaddrinfo(hostname, None)
            for info in infos:
                addr = info[4][0]
                ip_obj = ipaddress.ip_address(addr)
                if (
                    ip_obj.is_private
                    or ip_obj.is_loopback
                    or ip_obj.is_link_local
                    or ip_obj.is_reserved
                    or ip_obj.is_multicast
                ):
                    return False
        except socket.gaierror:
            # Allow unresolved hostnames only if they look like valid public FQDNs
            if "." not in hostname:
                return False
        return True
    except Exception:
        return False


def parse_feed_xml(xml_text: str, source_feed: str) -> list[CommunityThread]:
    """Parses both Atom (<entry>) and RSS 2.0 (<item>) XML feeds into CommunityThread objects."""
    threads: list[CommunityThread] = []
    if not xml_text or not xml_text.strip():
        return threads

    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        print(f"[WARN] Failed to parse XML from {source_feed}: {exc}", file=sys.stderr)
        return threads

    # Strip namespaces for resilient parsing
    for elem in root.iter():
        if "}" in elem.tag:
            elem.tag = elem.tag.split("}", 1)[1]

    # Atom (<feed><entry>...)
    entries = root.findall(".//entry")
    for entry in entries:
        title = strip_html(entry.findtext("title") or "")
        link_url = ""
        for link_el in entry.findall("link"):
            href = link_el.attrib.get("href", "").strip()
            rel = link_el.attrib.get("rel", "alternate")
            if href and (rel == "alternate" or not link_url):
                link_url = href
        if not link_url:
            link_url = (entry.findtext("id") or "").strip()

        clean_url = unwrap_google_redirect_url(link_url)
        if not clean_url.startswith("http"):
            continue

        raw_content = entry.findtext("content") or entry.findtext("summary") or ""
        snippet = strip_html(raw_content)[:600]
        published = (entry.findtext("published") or entry.findtext("updated") or "").strip()
        url_hash = hashlib.sha256(clean_url.encode("utf-8")).hexdigest()[:16]

        threads.append(
            CommunityThread(
                url=clean_url,
                url_hash=url_hash,
                title=title or "(No title)",
                snippet=snippet,
                published=published,
                source_feed=source_feed,
                relevance_score=compute_relevance_score(title, snippet),
                platform=detect_platform(clean_url),
            )
        )

    # RSS 2.0 (<rss><channel><item>...)
    items = root.findall(".//item")
    for item in items:
        title = strip_html(item.findtext("title") or "")
        link_url = (item.findtext("link") or "").strip()
        clean_url = unwrap_google_redirect_url(link_url)
        if not clean_url.startswith("http"):
            continue

        raw_desc = item.findtext("description") or item.findtext("encoded") or ""
        snippet = strip_html(raw_desc)[:600]
        published = (item.findtext("pubDate") or "").strip()
        url_hash = hashlib.sha256(clean_url.encode("utf-8")).hexdigest()[:16]

        threads.append(
            CommunityThread(
                url=clean_url,
                url_hash=url_hash,
                title=title or "(No title)",
                snippet=snippet,
                published=published,
                source_feed=source_feed,
                relevance_score=compute_relevance_score(title, snippet),
                platform=detect_platform(clean_url),
            )
        )

    return threads


def fetch_feed(url: str, timeout_sec: int = 12) -> str | None:
    if not is_safe_public_https_url(url):
        print(f"[WARN] Skipping unsafe feed URL: {url}", file=sys.stderr)
        return None
    req = urllib.request.Request(
        url,
        method="GET",
        headers={
            "User-Agent": DEFAULT_USER_AGENT,
            "Accept": "application/atom+xml, application/rss+xml, application/xml, text/xml;q=0.9",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        print(f"[INFO] Feed returned HTTP {exc.code} (skipping): {url}", file=sys.stderr)
        return None
    except Exception as exc:
        print(f"[INFO] Feed fetch failed (skipping): {url} ({exc})", file=sys.stderr)
        return None


def is_no_promo_platform(thread: CommunityThread) -> bool:
    """Reddit strictly bans self-promotion links/pitches in comments; enforce 100% pure technical help."""
    return thread.platform == "Reddit"


def compute_x_weight(text: str) -> int:
    """Computes X (Twitter) weighted character count (URLs=23, wide chars=2, ASCII=1)."""
    normalized = re.sub(r"https?://\S+", "X" * 23, text)
    return sum(2 if ord(ch) > 0x10FF else 1 for ch in normalized)


def contains_promo_leak(text: str) -> bool:
    lower = text.lower()
    return (
        "apps.shopify.com" in lower
        or "adfeed clean" in lower
        or "full disclosure" in lower
        or "free trial" in lower
    )


def fallback_reply_draft(thread: CommunityThread) -> str:
    """Deterministic, high-quality reply template fallback if Gemini API is unavailable."""
    combined = f"{thread.title} {thread.snippet}".lower()
    is_ja = any(ord(c) > 0x3000 for c in thread.title + thread.snippet)

    if is_no_promo_platform(thread):
        if is_ja:
            return (
                "Google Merchant Centerの「プロモーション用のオーバーレイ」不承認は、メイン画像（およびカルーセルに出る追加画像）に"
                "文字・セール帯・透かしが入っていると高確率で発生します。\n\n"
                "ストアフロントの装飾を残したまま審査を通す実務的な手順は以下の通りです：\n"
                "1. まずGMCの「商品 ＞ 自動改善（Automatic image improvements）」をONにして、軽微なオーバーレイが自動除去されるか確認。\n"
                "2. 根本対策としては、元画像をクリーンなままにし、セール帯はテーマ側のHTML/CSSで重ねて表示する。\n"
                "3. 既存SKUが多くストア画像を変えたくない場合は、GMCの「設定 ＞ データソース ＞ 補助ソース（Supplemental sources）」に"
                "`shopify_US_{productId}_{variantId}` 形式でクリーン画像URLを登録し、`g:image_link` だけを上書きする。\n\n"
                "反映後（24〜48時間）に「診断」タブから審査リクエストを送ると解消しやすいです。"
            )
        if "supplier" in combined or "watermark" in combined or "dropship" in combined:
            return (
                "Supplier watermarks and baked-in text are one of the most common triggers for GMC image disapprovals—and "
                "remember Google checks **both** your main product image and **variant-specific images**, so even one "
                "watermarked variant photo will keep the item disapproved.\n\n"
                "Since Shopify's built-in Google & YouTube app only pushes your primary Shopify media slot, the cleanest way "
                "to override images at scale without breaking your storefront or variant links is connecting a **GMC Supplemental "
                "Feed** (*Settings -> Data sources -> Supplemental sources*) mapped to `shopify_US_{productId}_{variantId}` so "
                "Google overrides only `g:image_link` with clean, watermark-free versions. Once synced, trigger a manual Fetch "
                "and click *Request Review* under Diagnostics."
            )
        return (
            "Google strictly forbids promo badges, discount text, or watermarks on the primary `image_link` in Merchant Center, "
            "even though removing them from your Shopify storefront hurts conversion rate.\n\n"
            "Here are the 3 practical ways to fix this without ruining your storefront UX:\n"
            "1. **Quick free check**: In GMC, go to *Products > Automations* and turn on **Automatic image improvements**.\n"
            "2. **Theme CSS instead of baked-in images**: Keep your raw Shopify photo clean and render sale badges via theme HTML/CSS.\n"
            "3. **GMC Supplemental Feed (if you want to keep store images as-is)**: Host clean versions separately and plug a "
            "**Supplemental Source (XML/TSV)** into GMC (*Settings -> Data sources -> Supplemental sources*) mapped to "
            "`shopify_US_{productId}_{variantId}` so Google overrides *only* `g:image_link` for Shopping ads.\n\n"
            "Once synced (24-48h), hit *Request Review* under Diagnostics."
        )

    if thread.platform == "X (Twitter)":
        if is_ja:
            return (
                "GMCの画像不承認は、GMCの「補助ソース」にクリーン画像のXMLフィードを1回登録してg:image_linkだけ上書きするのが確実です。"
                "（※開発者開示）AIで約5秒でセール帯を消去しXMLを自動生成するShopifyアプリ公開中（5件無料）:\n"
                f"{APP_STORE_URL}"
            )
        return (
            "You can fix GMC overlay disapprovals without touching your Shopify store images by using a GMC Supplemental XML feed for g:image_link.\n\n"
            "Full disclosure: I built AdFeed Clean to automate this (~5s AI cleanup across all variants, 5 free tests): "
            f"{APP_STORE_URL}"
        )

    if is_ja:
        return (
            "Google Merchant Centerの「プロモーション用のオーバーレイ」不承認、厄介ですよね。\n"
            "Shopify標準の「Google & YouTube」チャネルだと自社用と広告用で別画像を指定できないため、"
            "GMCの「補助ソース（Supplemental sources）」にクリーン画像のXMLフィードURLを1回登録して"
            "`g:image_link` だけを上書きするのが一番確実です。\n\n"
            "（※開発者としての開示ですが）この作業を自動化するShopifyアプリ「AdFeed Clean: Google Shopping」を公開しました。"
            "商品を登録すると裏側のAIが約5秒でセール帯・文字だけを消去し、GMCに貼るだけのXML補助フィードを自動生成します"
            "（自社ストア画像は100%不変）。5商品の無料プレビュー枠＋14日無料トライアルがあるのでよろしければお試しください:\n"
            f"{APP_STORE_URL}"
        )

    if "automatic image" in combined or "improvements" in combined:
        return (
            "Google's \"Automatic image improvements\" is pretty hit-or-miss—it occasionally clears tiny corner stamps, "
            "but usually fails on bold sale badges or full-width banners.\n\n"
            "The reliable fix without stripping badges from your Shopify storefront is plugging a **Supplemental Feed** into GMC "
            "(Settings -> Data sources -> Supplemental sources) to override only `g:image_link`.\n\n"
            "Full disclosure: I built a Shopify app (**AdFeed Clean: Google Shopping**) that automates this end-to-end. "
            "AI removes only the promo overlays/text in ~5s (leaving your storefront & variant links untouched) and gives you "
            "a ready-to-paste GMC Supplemental XML feed URL. There are 5 free preview tests + a 14-day trial if you want to "
            f"test it on your flagged SKUs: {APP_STORE_URL}"
        )

    if "supplier" in combined or "watermark" in combined or "dropship" in combined:
        return (
            "Supplier watermarks and baked-in text are one of the most common triggers for GMC image disapprovals—and "
            "remember Google checks variant-specific images too, not just the main photo.\n\n"
            "Since Shopify's native Google & YouTube app doesn't let you map a separate clean image metafield directly, "
            "using a **GMC Supplemental Source (XML/TSV)** mapped to `shopify_US_{productId}_{variantId}` is the cleanest way "
            "to override only `g:image_link` without editing your storefront.\n\n"
            "Full disclosure: I built **AdFeed Clean: Google Shopping** to automate this. AI cleans watermarks/badges across "
            "all variants in the background and hosts an auto-updating GMC Supplemental XML feed URL you paste once. "
            f"5 free preview tests + 14-day trial: {APP_STORE_URL}"
        )

    return (
        "Google strictly forbids promo badges, discount text, or watermarks on the primary `image_link` in Merchant Center, "
        "even though removing them from your Shopify storefront hurts conversion rate.\n\n"
        "The cleanest workaround without redesigning your catalog is a Dual-Feed setup using a **GMC Supplemental Feed** "
        "(Settings -> Data sources -> Supplemental sources) so Google receives clean images while your storefront keeps its badges.\n\n"
        "Full disclosure: I built a Shopify app (**AdFeed Clean: Google Shopping**) to automate this—AI strips only promo "
        "overlays/text in ~5s and generates a ready-to-paste GMC Supplemental XML feed URL covering all variants "
        f"(100% non-destructive to your store). 5 free preview tests + 14-day trial: {APP_STORE_URL}"
    )


def generate_reply_with_gemini(
    thread: CommunityThread,
    api_key: str,
    model: str = DEFAULT_GEMINI_MODEL,
    timeout_sec: int = 20,
) -> tuple[str, str]:
    """
    Calls Gemini API to generate a natural, helpful, non-spammy reply draft tailored to the thread.
    Enforces strict zero-promotion mode on Reddit. Falls back safely on any error.
    """
    if not api_key:
        return fallback_reply_draft(thread), "template-fallback"

    no_promo = is_no_promo_platform(thread)
    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{urllib.parse.quote(model)}:generateContent"

    if no_promo:
        prompt = f"""You are a helpful Shopify & Google Shopping specialist.
Write a short, genuine, purely technical community reply to the following Reddit post.

CRITICAL COMPLIANCE RULES (Reddit strictly bans self-promotion):
1. Match the language of the post (English if English, Japanese if Japanese).
2. STRICTLY NO self-promotion, NO app names, NO URLs, NO links, NO "I built...", and NO mention of free trials.
3. Give concrete, honest technical help (explaining why GMC flags promotional overlays/watermarks, checking variant-specific images, theme CSS overlays vs baked-in badges, GMC Automatic image improvements, or using a GMC Supplemental Feed mapped to `shopify_US_{{productId}}_{{variantId}}`).
4. Keep it concise (under 160 words), helpful, and human.

Platform: {thread.platform}
Post Title: {thread.title}
Post Snippet: {thread.snippet}
"""
    elif thread.platform == "X (Twitter)":
        prompt = f"""You are a helpful Shopify & Google Shopping specialist replying on X (Twitter).
Write a helpful, non-spammy reply that STRICTLY FITS WITHIN 260 WEIGHTED CHARACTERS (including the URL, which counts as 23 chars; Japanese chars count as 2).

Rules:
1. Match the language of the post (English if English, Japanese if Japanese).
2. Briefly explain using a GMC Supplemental XML feed to override only `g:image_link` without touching storefront images.
3. Add a brief honest disclosure mentioning AdFeed Clean ({APP_STORE_URL}) with 5 free tests.
4. Keep it ultra-concise so it posts cleanly on X free tier (under 260 weighted chars).

Post Title: {thread.title}
Post Snippet: {thread.snippet}
"""
    else:
        prompt = f"""You are a helpful Shopify & Google Shopping specialist.
Write a short, genuine, non-spammy community reply to the following merchant post.

Rules:
1. Match the language of the post (English if English, Japanese if Japanese).
2. First, give concrete, honest technical help (mentioning why Google flags promotional overlays, checking variant images, or using a GMC Supplemental Feed since Shopify's native Google & YouTube app cannot map separate image metafields).
3. Then, include a transparent 1-sentence "Full disclosure: I built..." mention of "AdFeed Clean: Google Shopping" ({APP_STORE_URL}) explaining how it automates AI badge/text removal in ~5s and provides a ready-to-paste GMC Supplemental XML feed URL without touching storefront images, with 5 free preview tests + a 14-day free trial.
4. Keep it concise (under 180 words), helpful, and human. Do NOT use hype or pushy sales language.

Platform: {thread.platform}
Post Title: {thread.title}
Post Snippet: {thread.snippet}
"""

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 450},
    }
    req = urllib.request.Request(
        endpoint,
        method="POST",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            candidates = data.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                text = "".join(str(p.get("text", "")) for p in parts).strip()
                if text:
                    if no_promo and contains_promo_leak(text):
                        print("[WARN] Gemini output contained promo text on Reddit; enforcing safe fallback.", file=sys.stderr)
                        return fallback_reply_draft(thread), "template-fallback-no-promo"
                    if thread.platform == "X (Twitter)" and compute_x_weight(text) > 280:
                        print("[WARN] Gemini output exceeded 280 X weighted chars; enforcing concise fallback.", file=sys.stderr)
                        return fallback_reply_draft(thread), "template-fallback-x-limit"
                    return text, f"gemini:{model}"
    except Exception as exc:
        print(f"[WARN] Gemini API fallback triggered ({exc})", file=sys.stderr)

    return fallback_reply_draft(thread), "template-fallback"


def load_seen_hashes(cache_path: Path, max_entries: int = 2000) -> list[str]:
    if not cache_path.exists():
        return []
    try:
        raw = json.loads(cache_path.read_text(encoding="utf-8"))
        if isinstance(raw, list):
            return [str(x) for x in raw[-max_entries:]]
    except Exception:
        pass
    return []


def save_seen_hashes(cache_path: Path, hashes: list[str], max_entries: int = 2000) -> None:
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    trimmed = hashes[-max_entries:]
    cache_path.write_text(json.dumps(trimmed, indent=2), encoding="utf-8")


def send_discord_notification(
    webhook_url: str,
    thread: CommunityThread,
    draft: str,
    generator: str,
    timeout_sec: int = 10,
) -> bool:
    if not is_safe_public_https_url(webhook_url):
        print("[ERROR] DISCORD_ALERT_WEBHOOK_URL failed SSRF safety check.", file=sys.stderr)
        return False

    # Discord embed description limit is 4096 chars; keep draft safely bounded.
    bounded_draft = draft[:1800]
    mode_badge = " 🛡️ `[Reddit安全モード: 宣伝・URLなし]`" if is_no_promo_platform(thread) else ""
    body = {
        "content": f"🎯 **[{thread.platform}] 新着スレッド候補 (Score: {thread.relevance_score})**{mode_badge}",
        "embeds": [
            {
                "title": thread.title[:250],
                "url": thread.url,
                "color": 0x5865F2,
                "description": (
                    f"**URL:** {thread.url}\n"
                    f"**Published:** {thread.published or 'N/A'} | **Draft:** `{generator}`\n\n"
                    f"**Snippet:**\n> {thread.snippet[:300]}\n\n"
                    f"**📋 コピペ用返信ドラフト:**\n```\n{bounded_draft}\n```"
                ),
            }
        ],
    }

    req = urllib.request.Request(
        webhook_url,
        method="POST",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": DEFAULT_USER_AGENT,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            return 200 <= resp.status < 300
    except Exception as exc:
        print(f"[ERROR] Failed to send Discord notification: {exc}", file=sys.stderr)
        return False


def parse_feed_url_list(env_value: str) -> list[str]:
    if not env_value or not env_value.strip():
        return []
    parts = re.split(r"[\s,]+", env_value.strip())
    return [p.strip() for p in parts if p.strip()]


def main() -> int:
    parser = argparse.ArgumentParser(description="Remote Community Sniping & Draft Notifier")
    parser.add_argument("--dry-run", action="store_true", help="Print matches & drafts without sending to Discord or updating cache")
    parser.add_argument("--max-items", type=int, default=5, help="Max threads to notify per run (default: 5)")
    parser.add_argument("--min-score", type=int, default=3, help="Minimum relevance score (default: 3)")
    parser.add_argument("--cache-file", default=".snipe_cache/seen_urls.json", help="Path to seen URL hashes cache")
    args = parser.parse_args()

    configured_feeds = parse_feed_url_list(os.environ.get("GOOGLE_ALERTS_RSS_URLS", ""))
    extra_feeds = parse_feed_url_list(os.environ.get("EXTRA_RSS_URLS", ""))
    feed_urls = configured_feeds + extra_feeds
    if not feed_urls:
        feed_urls = list(DEFAULT_FALLBACK_RSS_URLS)
        print("[INFO] GOOGLE_ALERTS_RSS_URLS not set; using default fallback RSS feeds.")

    cache_path = Path(args.cache_file)
    seen_list = load_seen_hashes(cache_path)
    seen_set = set(seen_list)

    collected: dict[str, CommunityThread] = {}
    for feed_url in feed_urls:
        xml_text = fetch_feed(feed_url)
        if not xml_text:
            continue
        for t in parse_feed_xml(xml_text, feed_url):
            if t.url_hash in seen_set:
                continue
            if t.relevance_score < args.min_score:
                continue
            existing = collected.get(t.url_hash)
            if not existing or t.relevance_score > existing.relevance_score:
                collected[t.url_hash] = t

    ranked = sorted(collected.values(), key=lambda x: x.relevance_score, reverse=True)[: max(1, args.max_items)]
    print(f"[INFO] Found {len(collected)} new matching thread(s); processing top {len(ranked)}.")

    if not ranked:
        return 0

    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    discord_webhook = os.environ.get("DISCORD_ALERT_WEBHOOK_URL", "").strip()

    if not args.dry_run and not discord_webhook:
        print("[ERROR] DISCORD_ALERT_WEBHOOK_URL is required unless --dry-run is specified.", file=sys.stderr)
        return 2

    sent_count = 0
    for idx, thread in enumerate(ranked):
        draft, generator = generate_reply_with_gemini(thread, gemini_key)
        if args.dry_run:
            print("=" * 72)
            print(f"[{idx + 1}] ({thread.platform} | Score={thread.relevance_score} | {generator})")
            print(f"Title: {thread.title}")
            print(f"URL  : {thread.url}")
            print("-" * 72)
            print(draft)
            continue

        ok = send_discord_notification(discord_webhook, thread, draft, generator)
        if ok:
            sent_count += 1
            seen_list.append(thread.url_hash)
            seen_set.add(thread.url_hash)
            if idx < len(ranked) - 1:
                time.sleep(1.0)

    if not args.dry_run and sent_count > 0:
        save_seen_hashes(cache_path, seen_list)
        print(f"[INFO] Dispatched {sent_count} notification(s) to Discord and updated cache.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
