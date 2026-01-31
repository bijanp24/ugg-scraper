import requests
from fake_useragent import UserAgent

def save_html():
    ua = UserAgent()
    headers = {'User-Agent': ua.random}
    url = "https://u.gg/lol/tier-list"
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        with open("ugg_scraper/temp_tierlist.html", "w", encoding="utf-8") as f:
            f.write(response.text)
        print("HTML saved to ugg_scraper/temp_tierlist.html")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    save_html()
