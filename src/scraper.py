import json
import re
import requests
from fake_useragent import UserAgent
import pandas as pd
from typing import Dict, List, Any, Optional

class UGGScraper:
    def __init__(self):
        self.ua = UserAgent()
        self.headers = {'User-Agent': self.ua.random}
        self.base_url = "https://u.gg/lol/tier-list"
        self.ssr_data = None

    def fetch_page(self) -> str:
        """Fetches the main tier list page."""
        print(f"Fetching {self.base_url}...")
        response = requests.get(self.base_url, headers=self.headers)
        response.raise_for_status()
        return response.text

    def parse_ssr_data(self, html_content: str) -> Dict[str, Any]:
        """Extracts the window.__SSR_DATA__ JSON blob."""
        print("Parsing SSR data...")
        match = re.search(r'window\.__SSR_DATA__\s*=\s*({.*?})\s*window\.__APOLLO_STATE__', html_content, re.DOTALL)
        if not match:
            raise ValueError("Could not find window.__SSR_DATA__ in HTML.")
        
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to decode SSR JSON: {e}")

    def get_champion_mapping(self) -> Dict[int, str]:
        """Creates a mapping of Champion ID to Name from the embedded champion.json."""
        if not self.ssr_data:
            raise RuntimeError("SSR data not loaded.")

        # Find the key containing 'champion.json'
        # It usually looks like: https://static.bigbrain.gg/assets/lol/riot_static/16.2.1/data/en_US/champion.json
        champion_key = next((k for k in self.ssr_data.keys() if "champion.json" in k), None)
        
        if not champion_key:
            print("Warning: champion.json key not found in SSR data. IDs will be used.")
            return {}

        raw_data = self.ssr_data[champion_key]
        # Structure is usually { "data": { "Aatrox": { "key": "266", "name": "Aatrox", ... }, ... } }
        # We need Key (ID) -> Name
        
        id_to_name = {}
        if "data" in raw_data:
            for champ_key, champ_info in raw_data["data"].items():
                # Riot API uses string IDs for keys ("266")
                c_id = int(champ_info.get("key", -1))
                name = champ_info.get("name", champ_key)
                id_to_name[c_id] = name
        
        return id_to_name

    def extract_tier_list(self) -> pd.DataFrame:
        """Main method to get the tier list as a DataFrame."""
        html = self.fetch_page()
        self.ssr_data = self.parse_ssr_data(html)
        
        # 1. Get Champion Mapping
        id_map = self.get_champion_mapping()
        
        # 2. Get Ranking Data
        ranking_key = next((k for k in self.ssr_data.keys() if "champion_ranking" in k), None)
        if not ranking_key:
            raise ValueError("Could not find champion_ranking data in SSR.")
            
        ranking_data = self.ssr_data[ranking_key]
        if "data" not in ranking_data or "win_rates" not in ranking_data["data"]:
             raise ValueError("Unexpected ranking data structure.")
             
        win_rates_by_role = ranking_data["data"]["win_rates"]
        
        all_stats = []
        
        for role, stats_list in win_rates_by_role.items():
            for stat in stats_list:
                c_id = int(stat.get("champion_id", -1))
                name = id_map.get(c_id, f"Unknown ({c_id})")
                
                # Extract metrics
                # Note: u.gg percentages are often stored as 50.0 (for 50%) or 0.5.
                # Based on inspection: "win_rate": 80 -> 80%
                # "pick_rate": 0.0003 -> 0.03% ? Let's check typical values.
                # Usually pick rate is < 50%. 0.0003 is 0.03%. 0.1 is 10%.
                # Ban rate: 0.11 -> 11%.
                
                row = {
                    "Champion": name,
                    "Role": role,
                    "Win Rate (%)": stat.get("win_rate"),
                    "Pick Rate (%)": stat.get("pick_rate", 0),
                    "Ban Rate (%)": stat.get("ban_rate", 0),
                    "Avg Gold": stat.get("avg_gold"),
                    "Avg Damage": stat.get("avg_damage"),
                    "Avg CS": stat.get("avg_cs"),
                    "Matches": int(stat.get("matches", 0)),
                    "Tier Score": stat.get("tier", {}).get("stdevs", 0) 
                }
                all_stats.append(row)
                
        df = pd.DataFrame(all_stats)
        return df

if __name__ == "__main__":
    scraper = UGGScraper()
    try:
        df = scraper.extract_tier_list()
        print(df.head())
        print(f"Total records: {len(df)}")
    except Exception as e:
        print(f"Error: {e}")
