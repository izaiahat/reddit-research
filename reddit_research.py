#!/usr/bin/env python3
"""
Reddit Research Tool
Personal market research and sentiment analysis tool.
Read-only access to public Reddit data.
"""

import os
import sys
import requests
from datetime import datetime

# Reddit API credentials (set via environment variables)
CLIENT_ID = os.environ.get('REDDIT_CLIENT_ID')
CLIENT_SECRET = os.environ.get('REDDIT_CLIENT_SECRET')
USER_AGENT = 'RedditResearch/1.0 (personal market research tool)'

class RedditResearcher:
    def __init__(self):
        self.access_token = None
        self.token_expiry = None
        
    def authenticate(self):
        """Authenticate with Reddit API using OAuth2."""
        if not CLIENT_ID or not CLIENT_SECRET:
            raise ValueError("REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET must be set")
        
        auth = requests.auth.HTTPBasicAuth(CLIENT_ID, CLIENT_SECRET)
        data = {'grant_type': 'client_credentials'}
        headers = {'User-Agent': USER_AGENT}
        
        response = requests.post(
            'https://www.reddit.com/api/v1/access_token',
            auth=auth,
            data=data,
            headers=headers
        )
        response.raise_for_status()
        
        token_data = response.json()
        self.access_token = token_data['access_token']
        return True
    
    def _get_headers(self):
        """Get headers for authenticated requests."""
        return {
            'Authorization': f'Bearer {self.access_token}',
            'User-Agent': USER_AGENT
        }
    
    def search_subreddit(self, subreddit: str, query: str, limit: int = 25, sort: str = 'relevance'):
        """Search within a specific subreddit."""
        if not self.access_token:
            self.authenticate()
            
        url = f'https://oauth.reddit.com/r/{subreddit}/search'
        params = {
            'q': query,
            'restrict_sr': True,
            'limit': limit,
            'sort': sort
        }
        
        response = requests.get(url, headers=self._get_headers(), params=params)
        response.raise_for_status()
        
        return self._parse_posts(response.json())
    
    def get_hot_posts(self, subreddit: str, limit: int = 25):
        """Get hot posts from a subreddit."""
        if not self.access_token:
            self.authenticate()
            
        url = f'https://oauth.reddit.com/r/{subreddit}/hot'
        params = {'limit': limit}
        
        response = requests.get(url, headers=self._get_headers(), params=params)
        response.raise_for_status()
        
        return self._parse_posts(response.json())
    
    def search_all(self, query: str, limit: int = 25, sort: str = 'relevance'):
        """Search across all of Reddit."""
        if not self.access_token:
            self.authenticate()
            
        url = 'https://oauth.reddit.com/search'
        params = {
            'q': query,
            'limit': limit,
            'sort': sort
        }
        
        response = requests.get(url, headers=self._get_headers(), params=params)
        response.raise_for_status()
        
        return self._parse_posts(response.json())
    
    def _parse_posts(self, data: dict) -> list:
        """Parse Reddit API response into clean post objects."""
        posts = []
        for child in data.get('data', {}).get('children', []):
            post = child.get('data', {})
            posts.append({
                'title': post.get('title'),
                'subreddit': post.get('subreddit'),
                'author': post.get('author'),
                'score': post.get('score'),
                'num_comments': post.get('num_comments'),
                'url': f"https://reddit.com{post.get('permalink')}",
                'selftext': post.get('selftext', '')[:500],  # First 500 chars
                'created_utc': datetime.fromtimestamp(post.get('created_utc', 0)).isoformat()
            })
        return posts


def main():
    """CLI interface for Reddit research."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Reddit Research Tool')
    parser.add_argument('command', choices=['search', 'hot'], help='Command to run')
    parser.add_argument('--subreddit', '-s', help='Subreddit to search/browse')
    parser.add_argument('--query', '-q', help='Search query')
    parser.add_argument('--limit', '-l', type=int, default=10, help='Number of results')
    
    args = parser.parse_args()
    
    researcher = RedditResearcher()
    
    try:
        if args.command == 'search':
            if not args.query:
                print("Error: --query required for search")
                sys.exit(1)
            
            if args.subreddit:
                results = researcher.search_subreddit(args.subreddit, args.query, args.limit)
            else:
                results = researcher.search_all(args.query, args.limit)
                
        elif args.command == 'hot':
            if not args.subreddit:
                print("Error: --subreddit required for hot")
                sys.exit(1)
            results = researcher.get_hot_posts(args.subreddit, args.limit)
        
        # Output results
        for i, post in enumerate(results, 1):
            print(f"\n{'='*60}")
            print(f"[{i}] {post['title']}")
            print(f"    r/{post['subreddit']} | {post['score']} pts | {post['num_comments']} comments")
            print(f"    {post['url']}")
            if post['selftext']:
                print(f"    {post['selftext'][:200]}...")
                
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
