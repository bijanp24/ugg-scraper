import json
import re

def inspect_ssr_data():
    try:
        with open("ugg_scraper/temp_tierlist.html", "r", encoding="utf-8") as f:
            content = f.read()
        
        # Regex to find window.__SSR_DATA__ = {...}
        match = re.search(r'window\.__SSR_DATA__\s*=\s*({.*?})\s*window\.__APOLLO_STATE__', content, re.DOTALL)
        if match:
            json_str = match.group(1)
            # The regex might catch too much or too little if not careful with nested braces, 
            # but usually these are one line or well structured. 
            # Actually, the file content showed it on one line mostly.
            # Let's try to just find the start and parse until valid JSON if possible, or just look for keys.
            
            # Simple approach: Print the first 2000 chars of the json string to see keys
            print("JSON Start:", json_str[:500])
            
            # parsing might fail if the regex isn't perfect
            try:
                data = json.loads(json_str)
                print("\nKeys found in SSR_DATA:")
                for key in data.keys():
                    print(f"- {key}")
            except json.JSONDecodeError as e:
                print(f"\nJSON Decode Error: {e}")
        else:
            print("SSR Data not found.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect_ssr_data()

