import os
import sys
import json
import random
import urllib.request
import urllib.parse
from datetime import datetime, timedelta
from pathlib import Path

# Ensure root directory is in sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from config import YOUTUBE_API_KEY, MEMORY_DIR

# Rich rotating search queries targeting high-performing kids bedtime & cartoon niches
NICHE_SEARCH_ANGLES = [
    "soothing bedtime stories for kids sleep cartoon",
    "toddler bedtime story 3d animation disney pixar",
    "30 minutes bedtime stories compilation for kids sleep",
    "calming sleep cartoon for children lullaby",
    "cute animal bedtime fairy tale 3d animation",
    "gentle sleep story for toddlers fight sleep",
    "magical woodland fairy tale cartoon for kids"
]

def analyze_competitors(
    query: str = None,
    time_filter: str = "recent",      # 'recent' (last 120 days) or 'all_time'
    max_results: int = 15,
    channel_query: str = None         # Specific channel to inspect
) -> dict:
    """
    Maximized YouTube Data API v3 Competitor Intelligence Engine.
    - Uses publishedAfter to uncover recent viral hits instead of stale all-time repeats.
    - Diversifies across 10+ unique competitor channels (no single-channel duplicates).
    - Extracts view counts, like ratios, durations, and high-CTR tag matrices.
    - Feeds structured strategic insights to DeepSeek Showrunner.
    """
    if not YOUTUBE_API_KEY:
        raise ValueError("YOUTUBE_API_KEY is not configured in .env")

    # Pick dynamic query if none provided
    search_q = query.strip() if query and query.strip() else random.choice(NICHE_SEARCH_ANGLES)

    # 1. Search YouTube Data API v3
    search_params = {
        "part": "snippet",
        "q": search_q,
        "type": "video",
        "maxResults": min(max_results * 2, 50),
        "key": YOUTUBE_API_KEY
    }

    if time_filter == "recent":
        # Videos published in the last 120 days
        cutoff_date = (datetime.utcnow() - timedelta(days=120)).strftime("%Y-%m-%dT00:00:00Z")
        search_params["publishedAfter"] = cutoff_date
        search_params["order"] = "viewCount"
    else:
        search_params["order"] = "viewCount"

    search_url = f"https://www.googleapis.com/youtube/v3/search?{urllib.parse.urlencode(search_params)}"
    
    req = urllib.request.Request(search_url, headers={"User-Agent": "WhimsyWandHarness/2.0"})
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            search_data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"[Competitor Engine] YouTube Search API error: {e}. Falling back to all-time query...")
        search_params.pop("publishedAfter", None)
        search_url = f"https://www.googleapis.com/youtube/v3/search?{urllib.parse.urlencode(search_params)}"
        req_fb = urllib.request.Request(search_url, headers={"User-Agent": "WhimsyWandHarness/2.0"})
        with urllib.request.urlopen(req_fb, timeout=12) as resp_fb:
            search_data = json.loads(resp_fb.read().decode("utf-8"))

    items = search_data.get("items", [])
    video_ids = [item["id"]["videoId"] for item in items if "videoId" in item.get("id", {})]

    if not video_ids:
        return {"error": f"No videos found for query: '{search_q}'"}

    # 2. Fetch Deep Video Statistics & Content Details
    stats_params = {
        "part": "snippet,statistics,contentDetails",
        "id": ",".join(video_ids[:50]),
        "key": YOUTUBE_API_KEY
    }
    stats_url = f"https://www.googleapis.com/youtube/v3/videos?{urllib.parse.urlencode(stats_params)}"
    req_stats = urllib.request.Request(stats_url, headers={"User-Agent": "WhimsyWandHarness/2.0"})
    with urllib.request.urlopen(req_stats, timeout=12) as resp_stats:
        stats_data = json.loads(resp_stats.read().decode("utf-8"))

    # 3. Process & Deduplicate by Channel
    seen_channels = set()
    competitors = []
    all_tags = []

    for item in stats_data.get("items", []):
        snippet = item.get("snippet", {})
        statistics = item.get("statistics", {})
        channel_title = snippet.get("channelTitle", "Unknown Channel")

        # Diversify: max 1 top hit per channel
        if channel_title in seen_channels and len(seen_channels) < max_results:
            continue
        seen_channels.add(channel_title)

        title = snippet.get("title", "")
        views = int(statistics.get("viewCount", 0))
        likes = int(statistics.get("likeCount", 0))
        pub_date = snippet.get("publishedAt", "")[:10]
        tags = snippet.get("tags", [])
        duration_iso = item.get("contentDetails", {}).get("duration", "")

        all_tags.extend(tags[:6])
        competitors.append({
            "channel": channel_title,
            "title": title,
            "views": views,
            "likes": likes,
            "published": pub_date,
            "duration": duration_iso,
            "tags": tags[:10]
        })

    # Sort strictly by view count descending
    competitors.sort(key=lambda x: x["views"], reverse=True)
    top_competitors = competitors[:max_results]

    # 4. Extract High-CTR Title Patterns & Tag Cloud
    title_formulas = []
    for c in top_competitors[:6]:
        clean_t = c["title"]
        if "|" in clean_t:
            parts = clean_t.split("|")
            title_formulas.append(f"{parts[0].strip()} | {parts[1].strip() if len(parts) > 1 else ''}")
        else:
            title_formulas.append(clean_t[:60])

    unique_tags = []
    for t in all_tags:
        clean_tag = t.lower().strip()
        if clean_tag and clean_tag not in unique_tags:
            unique_tags.append(clean_tag)

    result = {
        "search_query": search_q,
        "time_filter": time_filter,
        "unique_channels_analyzed": len(top_competitors),
        "top_competitors": top_competitors,
        "top_videos": top_competitors,
        "title_formulas": title_formulas[:5],
        "top_keywords": unique_tags[:20]
    }

    # Save to persistent memory
    memory_file = MEMORY_DIR / "channel_insights.json"
    with open(memory_file, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"\n[Competitor Engine] Successfully analyzed {len(top_competitors)} distinct competitor channels for '{search_q}'!")
    return result

if __name__ == "__main__":
    print("Testing Upgraded YouTube Competitor Engine...")
    res = analyze_competitors(time_filter="recent", max_results=6)
    print(f"Query: {res['search_query']} ({res['unique_channels_analyzed']} unique channels)")
    for i, v in enumerate(res["top_competitors"], 1):
        print(f" {i}. [{v['views']:,} views] '{v['title']}' — by {v['channel']} ({v['published']})")
    print(f"\nTop Tags: {', '.join(res['top_keywords'][:10])}")
