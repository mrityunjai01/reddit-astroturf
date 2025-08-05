# Reddit Username Scraper

A Python package to scrape usernames from Reddit posts in a specific subreddit from the last week using direct HTTP requests (no API credentials required).

## Features

- Scrapes usernames from posts in any public subreddit
- Filters posts from the last 7 days only
- No Reddit API credentials required
- Uses a two-step approach:
  1. Gets post URLs from subreddit listings
  2. Fetches individual post data via JSON endpoints
- Saves results to timestamped text files
- Command-line interface for easy usage
- Built-in rate limiting to be respectful to Reddit

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

That's it! No API credentials needed.

## Usage

### Method 1: Simple Script
```bash
python scrape_reddit.py python
python scrape_reddit.py python 50  # Limit to 50 posts
```

### Method 2: CLI Tool (after installation)
```bash
# Install the package
pip install -e .

# Use the CLI
reddit-scraper python
reddit-scraper MachineLearning --limit 50 --output-dir ./results
```

### CLI Options
- `--limit, -l`: Maximum number of posts to check (default: 100)
- `--output-dir, -o`: Output directory (default: output)
- `--verbose, -v`: Enable verbose output

## How It Works

The scraper uses a two-step approach:

1. **Step 1 - Get Post URLs**: Fetches weekly top posts from Reddit's JSON endpoint:
   - `https://reddit.com/r/{subreddit}/top.json?t=week`
   - Handles pagination using Reddit's `after` parameter to get all posts

2. **Step 2 - Extract Usernames**: For each post URL, appends `.json` and fetches the post data to extract the author username.

## Output

The script creates text files in the format:
```
output/subreddit_usernames_YYYYMMDD_HHMMSS.txt
```

Each file contains:
- Header with metadata (subreddit, scrape date, post count)
- List of unique usernames, one per line, sorted alphabetically

## Example Output File
```
# Usernames from r/python
# Scraped on: 2024-01-15 14:30:22
# Posts from last 7 days
# Total usernames: 89

alice_codes
bob_developer
charlie_pythonista
...
```

## Rate Limiting

The scraper includes built-in rate limiting:
- 1 second delay between subreddit listing requests
- 0.5 second delay between individual post requests
- Respectful User-Agent header

## Limitations

- Only scrapes from public subreddits
- Only captures post authors (not comment authors)
- Limited to last 7 days of posts
- Deleted/suspended accounts appear as [deleted] and are excluded
- AutoModerator posts are excluded
- Depends on Reddit's public JSON endpoints (could change)

## Legal and Ethical Use

This tool is intended for legitimate research, analysis, and educational purposes. Please:
- Respect Reddit's Terms of Service
- Use reasonable rate limiting (built-in)
- Don't use for spam or harassment
- Consider privacy implications of username collection
- Don't overload Reddit's servers with excessive requests