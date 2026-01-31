import sys
import os

# Add src to path
sys.path.append(os.path.join(os.getcwd(), 'ugg_scraper'))
from src.scraper import UGGScraper

s = UGGScraper()
df = s.extract_tier_list()
print(df.iloc[0]['Tier'])
