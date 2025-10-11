"""
News fetcher module using multiple free news APIs
Supports NewsAPI, Guardian API, and NewsData.io
"""

import requests
import os
from typing import Dict, List, Optional
from dotenv import load_dotenv

# Environment variables are loaded in app.py

class NewsFetcher:
    def __init__(self):
        self.guardian_key = os.getenv('GUARDIAN_API_KEY')
        
        # Guardian API configuration
        self.guardian_url = "https://content.guardianapis.com/search"
        self.guardian_params = {'api-key': self.guardian_key} if self.guardian_key else {}
    
    def get_guardian_news(self, topic: Optional[str] = None, page_size: int = 10) -> Dict:
        """Fetch news from Guardian API"""
        if not self.guardian_key:
            return {'success': False, 'error': 'Guardian API key not configured', 'articles': []}
        
        try:
            # Guardian API parameters according to latest documentation
            params = {
                'api-key': self.guardian_key,
                'page-size': min(page_size, 50),  # Guardian API max is 50
                'show-fields': 'headline,trailText,thumbnail,byline,publication,starRating,short-url',
                'show-tags': 'contributor',
                'order-by': 'newest',
                'format': 'json'
            }
            
            if topic:
                params['q'] = topic
            
            response = requests.get(self.guardian_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            # Check for API errors in response
            if 'response' not in data:
                return {'success': False, 'error': 'Invalid response format from Guardian API', 'articles': []}
            
            response_data = data['response']
            if response_data.get('status') != 'ok':
                error_msg = response_data.get('message', 'Unknown error from Guardian API')
                return {'success': False, 'error': f"Guardian API error: {error_msg}", 'articles': []}
            
            articles = []
            for item in response_data.get('results', []):
                fields = item.get('fields', {})
                
                # Extract author information from tags if not in fields
                author = fields.get('byline', 'Unknown author')
                if author == 'Unknown author':
                    # Try to get author from tags
                    tags = item.get('tags', [])
                    for tag in tags:
                        if tag.get('type') == 'contributor':
                            author = tag.get('webTitle', 'Unknown author')
                            break
                
                articles.append({
                    'title': fields.get('headline', item.get('webTitle', 'No title')),
                    'description': fields.get('trailText', 'No description'),
                    'source': 'The Guardian',
                    'url': item.get('webUrl', ''),
                    'published_at': item.get('webPublicationDate', ''),
                    'author': author,
                    'api_source': 'Guardian',
                    'thumbnail': fields.get('thumbnail', ''),
                    'rating': fields.get('starRating', ''),
                    'short_url': fields.get('short-url', '')
                })
            
            return {
                'success': True, 
                'total_results': response_data.get('total', len(articles)), 
                'articles': articles,
                'current_page': response_data.get('currentPage', 1),
                'pages': response_data.get('pages', 1)
            }
            
        except requests.exceptions.Timeout:
            return {'success': False, 'error': 'Guardian API request timed out', 'articles': []}
        except requests.exceptions.RequestException as e:
            return {'success': False, 'error': f"Network error accessing Guardian API: {str(e)}", 'articles': []}
        except Exception as e:
            return {'success': False, 'error': f"Guardian API error: {str(e)}", 'articles': []}
    
    def get_news_headlines(self, 
                          topic: Optional[str] = None,
                          country: Optional[str] = None, 
                          category: Optional[str] = None,
                          page_size: int = 10) -> Dict:
        """
        Fetch news headlines from Guardian API
        
        Args:
            topic: Search term for news articles
            country: Country code (e.g., 'us', 'gb', 'in') - not used by Guardian API
            category: News category - not used by Guardian API
            page_size: Number of articles to return (max 50 for Guardian)
        
        Returns:
            Dictionary containing articles and metadata
        """
        if not self.guardian_key:
            return {
                'success': False,
                'error': 'Guardian API key not configured. Please add GUARDIAN_API_KEY to your .env file.',
                'articles': []
            }
        
        # Use Guardian API
        result = self.get_guardian_news(topic, page_size)
        
        if result['success']:
            return {
                'success': True,
                'total_results': len(result['articles']),
                'articles': result['articles'],
                'apis_used': ['Guardian'],
                'errors': None
            }
        else:
            return {
                'success': False,
                'error': f"Guardian API error: {result['error']}",
                'articles': []
            }
    
    def format_news_output(self, result: Dict) -> str:
        """
        Format news results into a readable string
        """
        if not result['success']:
            return f"Error: {result['error']}"
        
        if not result['articles']:
            return "No news articles found for your query."
        
        total_results = result.get('total_results', len(result['articles']))
        output = f"Found {len(result['articles'])} news articles (Total available: {total_results}):\n\n"
        
        for i, article in enumerate(result['articles'], 1):
            output += f"{i}. **{article['title']}**\n"
            output += f"   Source: {article['source']}\n"
            
            if article['description'] and article['description'] != 'No description':
                output += f"   Description: {article['description']}\n"
            
            if article['author'] and article['author'] != 'Unknown author':
                output += f"   Author: {article['author']}\n"
            
            if article['published_at']:
                # Format date for better readability
                try:
                    from datetime import datetime
                    pub_date = datetime.fromisoformat(article['published_at'].replace('Z', '+00:00'))
                    formatted_date = pub_date.strftime('%B %d, %Y at %I:%M %p')
                    output += f"   Published: {formatted_date}\n"
                except:
                    output += f"   Published: {article['published_at'][:10]}\n"
            
            # Add rating if available
            if article.get('rating'):
                output += f"   Rating: {article['rating']}\n"
            
            # Add thumbnail info if available
            if article.get('thumbnail'):
                output += f"   Has thumbnail image: Yes\n"
            
            # Use short URL if available, otherwise full URL
            url_to_show = article.get('short_url') or article.get('url', '')
            if url_to_show:
                output += f"   URL: {url_to_show}\n"
            
            output += "\n"
        
        return output


# Convenience function for direct use
def get_news_headlines(topic: Optional[str] = None,
                      country: Optional[str] = None,
                      category: Optional[str] = None,
                      page_size: int = 10) -> str:
    """
    Convenience function to get formatted news headlines
    """
    fetcher = NewsFetcher()
    result = fetcher.get_news_headlines(topic, country, category, page_size)
    return fetcher.format_news_output(result)
