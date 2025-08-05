#!/usr/bin/env python3
"""
Simple script to scrape Reddit usernames
Usage: python scrape_reddit.py <subreddit_name> [limit]
"""

import sys
from reddit_scraper.scraper import RedditUsernameScraper

def main():
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        print("Usage: python scrape_reddit.py <subreddit_name> [limit]")
        print("Example: python scrape_reddit.py python")
        print("Example: python scrape_reddit.py python 50")
        sys.exit(1)
    
    subreddit_name = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) == 3 else 100
    
    try:
        scraper = RedditUsernameScraper()
        usernames, output_file = scraper.scrape_subreddit(subreddit_name, limit)
        
        if output_file:
            print(f"\n✅ Successfully scraped {len(usernames)} usernames!")
            print(f"📁 Results saved to: {output_file}")
        else:
            print(f"❌ No posts found in r/{subreddit_name}. The subreddit might not exist or be private.")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()