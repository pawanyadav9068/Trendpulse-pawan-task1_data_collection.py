import requests
import json
import os
from datetime import datetime

headers = {"User-Agent": "TrendPulse/1.0"}

# Fetch top story IDs
try:
    top_ids = requests.get("https://hacker-news.firebaseio.com/v0/topstories.json", headers=headers, timeout=10).json()[:500]  # more IDs to help reach 200
    print(f"Got {len(top_ids)} story IDs")
except:
    print("Failed to fetch top stories:")
    exit()

categories = {
    "technology": ["ai", "software", "tech", "code", "computer", "data", "cloud", "api", "gpu", "llm"],
    "worldnews": ["war", "government", "country", "president", "election", "climate", "attack", "global"],
    "sports": ["nfl", "nba", "fifa", "sport", "game", "team", "player", "league", "championship"],
    "science": ["research", "study", "space", "physics", "biology", "discovery", "nasa", "genome"],
    "entertainment": ["movie", "film", "music", "netflix", "game", "book", "show", "award", "streaming"],
}

stories = []
counts = {cat: 0 for cat in categories}

for i, story_id in enumerate(top_ids):
    if i % 50 == 0:
        print(f"Processed {i} stories.")

    try:
        story = requests.get(
            f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json",
            headers=headers,
            timeout=5,
        ).json()

        if not story or "title" not in story:
            continue

        title = story["title"].lower()
        assigned = False
        for cat in categories:
            if counts[cat] >= 50 or assigned:
                continue
            if any(kw in title for kw in categories[cat]):
                stories.append({
                    "post_id": story["id"],
                    "title": story["title"],
                    "category": cat,
                    "score": story.get("score", 0),
                    "num_comments": story.get("descendants", 0),
                    "author": story.get("by", "unknown"),
                    "collected_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                })
                counts[cat] += 1
                assigned = True

    except:
        continue

    # Break early only when we have at least 100 stories
    if len(stories) >= 100 and sum(counts.values()) >= 100:
        break

date_str = datetime.now().strftime("%Y%m%d")
pawan1999 = f"data/trends_{date_str}.json"
os.makedirs("data", exist_ok=True)
with open(pawan1999, "w") as f:
    json.dump(stories, f, indent=2)

print(f"Collected {len(stories)} stories. Saved to {pawan1999}")
print(counts)