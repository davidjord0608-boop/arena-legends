from __future__ import annotations
from datetime import datetime, timezone
import feedparser
from .config import settings

def fetch_news(limit: int = 30) -> list[dict]:
    items = []
    feeds = [u.strip() for u in settings.news_feeds.split(",") if u.strip()]
    for url in feeds:
        parsed = feedparser.parse(url)
        source = parsed.feed.get("title", url)
        for entry in parsed.entries[:limit]:
            published = None
            if entry.get("published_parsed"):
                import time
                published = datetime.fromtimestamp(time.mktime(entry.published_parsed), tz=timezone.utc).isoformat()
            items.append({"source": source, "title": entry.get("title", ""),
                          "url": entry.get("link", ""), "published_at": published,
                          "summary": entry.get("summary", "")[:1200]})
    return items[:limit]

def assess_news(items: list[dict]) -> dict:
    """Conservative metadata assessment; no sentiment hallucination or auto-trade trigger."""
    now = datetime.now(timezone.utc)
    dated = []
    for item in items:
        try:
            dt = datetime.fromisoformat(item["published_at"].replace("Z", "+00:00"))
            age = max(0, (now - dt).total_seconds() / 60)
            dated.append((item, age))
        except Exception:
            continue
    fresh = [x for x in dated if x[1] <= settings.max_news_age_minutes]
    return {"items_seen": len(items), "timestamped_items": len(dated),
            "fresh_items": len(fresh), "stale_or_undated": len(items) - len(fresh),
            "latest_age_minutes": round(min((x[1] for x in dated), default=999999), 1),
            "warning": "Headlines require human/source verification; news alone never authorizes an order."}
