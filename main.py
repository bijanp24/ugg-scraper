import sys
import os
import argparse
from src.scraper import UGGScraper

def print_dashboard_preview(df):
    """Prints simple aggregations to simulate dashboard widgets."""
    print("\n=== Dashboard Preview ===\n")
    
    # 1. Aggregate Win % by Role
    print("--- Aggregate Win % by Role (Weighted by Matches) ---")
    # Weighted average: sum(win_rate * matches) / sum(matches)
    # But wait, win_rate is per champion. 
    # Aggregate Win % usually means global win rate for that role, which should be 50% logically in a mirror match, 
    # but across specific champs it varies.
    
    role_stats = df.groupby('Role').apply(
        lambda x: (x['Win Rate (%)'] * x['Matches']).sum() / x['Matches'].sum()
    ).reset_index(name='Weighted Win Rate')
    
    print(role_stats.to_string(index=False))
    print("\n")

    # 2. Top 5 Highest Gold Income Champions
    print("--- Top 5 Highest Avg Gold ---")
    top_gold = df.sort_values(by='Avg Gold', ascending=False).head(5)
    print(top_gold[['Champion', 'Role', 'Avg Gold']].to_string(index=False))
    print("\n")

    # 3. High Pick Rate (>10%) Low Win Rate (<48%) (The "Bait" Picks)
    print("--- High Pick (>10%), Low Win (<49%) ---")
    bait = df[(df['Pick Rate (%)'] > 10) & (df['Win Rate (%)'] < 49)]
    if not bait.empty:
        print(bait[['Champion', 'Role', 'Win Rate (%)', 'Pick Rate (%)']].to_string(index=False))
    else:
        print("No bait picks found.")
    print("\n")

def main():
    parser = argparse.ArgumentParser(description="Scrape U.GG Champion Data")
    parser.add_argument("--output", "-o", default="champion_stats.csv", help="Output CSV file path")
    parser.add_argument("--preview", "-p", action="store_true", help="Show dashboard preview in console")
    args = parser.parse_args()

    scraper = UGGScraper()
    try:
        df = scraper.extract_tier_list()
        
        # Save to CSV
        df.to_csv(args.output, index=False)
        print(f"Successfully saved {len(df)} records to {args.output}")
        
        if args.preview:
            print_dashboard_preview(df)
            
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
