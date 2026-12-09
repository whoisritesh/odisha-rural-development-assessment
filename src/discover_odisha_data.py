import urllib.request
import urllib.parse
import json

queries = [
    "NFHS-5 Odisha district",
    "Odisha district data csv",
    "Odisha rural development csv",
    "Census 2011 Odisha district"
]

for q in queries:
    url = f"https://api.github.com/search/repositories?q={urllib.parse.quote(q)}&per_page=5"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            print(f"\n=== Query: {q} ===")
            for item in data.get("items", []):
                print(f"- {item['full_name']} | {item['html_url']} | {item.get('description', '')}")
    except Exception as e:
        print(f"Error for {q}: {e}")
