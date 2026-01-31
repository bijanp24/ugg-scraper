import json
import re

def check_pick_rates():
    with open("ugg_scraper/temp_tierlist.html", "r", encoding="utf-8") as f:
        content = f.read()
    
    match = re.search(r'window\.__SSR_DATA__\s*=\s*({.*?})\s*window\.__APOLLO_STATE__', content, re.DOTALL)
    data = json.loads(match.group(1))
    ranking_key = next((k for k in data.keys() if "champion_ranking" in k), None)
    rankings = data[ranking_key]["data"]["win_rates"]
    
    # Check ADC role
    adcs = rankings.get("adc", [])
    print(f"Total ADCs: {len(adcs)}")
    
    # Sort by matches to see high vs low
    adcs.sort(key=lambda x: x["matches"], reverse=True)
    
    print("\nTop 3 ADCs (by matches):")
    for c in adcs[:3]:
        print(f"ID: {c['champion_id']}, Matches: {c['matches']}, Pick Rate Raw: {c['pick_rate']}, Win Rate Raw: {c['win_rate']}")

    print("\nBottom 3 ADCs:")
    for c in adcs[-3:]:
        print(f"ID: {c['champion_id']}, Matches: {c['matches']}, Pick Rate Raw: {c['pick_rate']}, Win Rate Raw: {c['win_rate']}")

if __name__ == "__main__":
    check_pick_rates()

