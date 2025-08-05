import os
import time
import requests
from datetime import datetime, timedelta
from typing import Set, List, Dict
from urllib.parse import urljoin
import json

class RedditUsernameScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'reddit_scraper/1.0.0 (Educational Purpose)'
        })
        self.base_url = 'https://www.reddit.com'
        
    def get_post_urls_from_last_week(self, subreddit_name: str, limit: int = 1000) -> List[str]:
        """Get post URLs from the specified subreddit from the last week using top posts with time filter"""
        post_urls = []
        
        # Use the top posts for the week with proper time parameter
        url = f"{self.base_url}/r/{subreddit_name}/top.json"
        params = {
            't': 'week',  # Time filter for week
            'limit': min(limit, 100)  # Reddit limits to 100 per request
        }
        after = None
        
        print(f"Fetching top weekly posts from r/{subreddit_name}...")
        
        while len(post_urls) < limit:
            if after:
                params['after'] = after
            
            try:
                response = self.session.get(url, params=params, timeout=10)
                response.raise_for_status()
                data = response.json()
                
                if not data.get('data', {}).get('children'):
                    print("No more posts found")
                    break
                
                posts = data['data']['children']
                batch_count = 0
                
                for post in posts:
                    post_data = post['data']
                    post_url = f"{self.base_url}{post_data['permalink']}"
                    post_urls.append(post_url)
                    batch_count += 1
                
                print(f"Found {batch_count} posts in this batch (total: {len(post_urls)})")
                
                # Check if there are more pages
                after = data['data'].get('after')
                if not after:
                    print("Reached end of posts")
                    break
                    
                time.sleep(1)  # Rate limiting between pagination requests
                
            except requests.RequestException as e:
                print(f"Error fetching posts: {e}")
                break
            except (KeyError, ValueError) as e:
                print(f"Error parsing response: {e}")
                break
        
        return post_urls[:limit]
    
    def get_post_and_comments_data(self, post_url: str) -> Dict:
        """Get full post and comments data by appending .json to the URL"""
        json_url = post_url.rstrip('/') + '.json'
        
        try:
            response = self.session.get(json_url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Reddit returns an array: [post_data, comments_data]
            if isinstance(data, list) and len(data) >= 2:
                return {
                    'post': data[0]['data']['children'][0]['data'] if data[0]['data']['children'] else {},
                    'comments': data[1]['data']['children'] if len(data) > 1 else []
                }
            
        except requests.RequestException as e:
            print(f"Error fetching post data from {json_url}: {e}")
        except (KeyError, ValueError, IndexError) as e:
            print(f"Error parsing post JSON from {json_url}: {e}")
        
        return {'post': {}, 'comments': []}
    
    def extract_comment_usernames(self, comments: List[Dict], usernames: Set[str]):
        """Recursively extract usernames from comment threads"""
        for comment in comments:
            if comment.get('kind') == 't1':  # Comment type
                comment_data = comment.get('data', {})
                author = comment_data.get('author')
                
                if author and author != '[deleted]' and author != 'AutoModerator':
                    usernames.add(author)
                
                # Process nested replies recursively
                replies = comment_data.get('replies')
                if replies and isinstance(replies, dict):
                    nested_comments = replies.get('data', {}).get('children', [])
                    self.extract_comment_usernames(nested_comments, usernames)
    
    def extract_usernames_from_posts(self, post_urls: List[str]) -> Dict[str, list]:
        """Extract unique usernames from post URLs and their comments"""
        
        print(f"Extracting usernames from {len(post_urls)} posts and comments...")
        post_to_usernames = {}
        
        for i, post_url in enumerate(post_urls, 1):
            if i % 10 == 0:
                print(f"Processing post {i}/{len(post_urls)}")
            
            # Get both post and comments data
            data = self.get_post_and_comments_data(post_url)
            post_data = data['post']
            comments = data['comments']
            usernames = set()
            
            
            # Extract comment usernames recursively
            self.extract_comment_usernames(comments, usernames)
            
            # Rate limiting - be respectful
            time.sleep(0.5)
            post_to_usernames[post_url] = list(usernames)
        
        return post_to_usernames
    
    def save_usernames_to_file(self, usernames: Set[str], subreddit_name: str, output_dir: str = "output"):
        """Save usernames to a text file"""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{subreddit_name}_usernames_{timestamp}.txt"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"# Usernames from r/{subreddit_name}\n")
            f.write(f"# Scraped on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"# Posts and comments from last 7 days\n")
            f.write(f"# Total usernames: {len(usernames)}\n\n")
            
            json.dump(usernames, f, indent=2)
        
        return filepath
    
    def scrape_subreddit(self, subreddit_name: str, limit: int = 1000, output_dir: str = "output") -> tuple:
        """Main method to scrape usernames from a subreddit"""
        print(f"Scraping usernames from r/{subreddit_name}...")
        
        # Step 1: Get post URLs from last week
        post_urls = self.get_post_urls_from_last_week(subreddit_name, limit)
        print(f"Found {len(post_urls)} posts from the last week")
        
        if not post_urls:
            print("No posts found. The subreddit might not exist or be private.")
            return set(), None
        
        # Step 2: Extract usernames from posts
        usernames = self.extract_usernames_from_posts(post_urls)
        print(f"Extracted {len(usernames)} unique usernames")
        
        # Save to file
        output_file = self.save_usernames_to_file(usernames, subreddit_name, output_dir)
        print(f"Usernames saved to: {output_file}")
        
        return usernames, output_file
