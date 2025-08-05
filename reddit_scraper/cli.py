import click
import sys
from scraper import RedditUsernameScraper

@click.command()
@click.argument('subreddit', required=True)
@click.option('--limit', '-l', default=100, help='Maximum number of posts to check (default: 100)')
@click.option('--output-dir', '-o', default='output', help='Output directory for the text file (default: output)')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose output')
def scrape(subreddit, limit, output_dir, verbose):
    """Scrape usernames from posts in a Reddit subreddit from the last week.
    
    SUBREDDIT: The name of the subreddit to scrape (without r/ prefix)
    
    Example:
        reddit-scraper python
        reddit-scraper MachineLearning --limit 50 --output-dir ./results
    """
    try:
        scraper = RedditUsernameScraper()
        
        if verbose:
            click.echo(f"Starting scrape of r/{subreddit}")
            click.echo(f"Post limit: {limit}")
            click.echo(f"Output directory: {output_dir}")
        
        usernames, output_file = scraper.scrape_subreddit(subreddit, limit, output_dir)
        
        if output_file:
            click.echo(f"✅ Successfully scraped {len(usernames)} usernames from r/{subreddit}")
            click.echo(f"📁 Results saved to: {output_file}")
        else:
            click.echo(f"❌ No posts found in r/{subreddit}. The subreddit might not exist or be private.")
        
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)

@click.group()
def main():
    """Reddit Username Scraper - Extract usernames from Reddit posts"""
    pass

main.add_command(scrape)

if __name__ == '__main__':
    main()
