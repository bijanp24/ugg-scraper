import json
import re

def inspect_ranking_data():
    try:
        with open("ugg_scraper/temp_tierlist.html", "r", encoding="utf-8") as f:
            content = f.read()
        
        match = re.search(r'window\.__SSR_DATA__\s*=\s*({.*?})\s*window\.__APOLLO_STATE__', content, re.DOTALL)
        if match:
            data = json.loads(match.group(1))
            # Find the ranking key
            ranking_key = next((k for k in data.keys() if "champion_ranking" in k), None)
            if ranking_key:
                print(f"Found key: {ranking_key}")
                ranking_data = data[ranking_key]
                print(json.dumps(ranking_data, indent=2)[:1000]) # Print first 1000 chars
            else:
                print("No champion_ranking key found.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect_ranking_data()
