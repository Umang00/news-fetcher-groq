"""
Flask web application for News Fetcher with Groq Function Calling
Provides both web interface and REST API endpoints
"""

import os
import json
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from news_fetcher import NewsFetcher
from groq import Groq

# Load environment variables
load_dotenv(override=True)

app = Flask(__name__)
CORS(app)

class WebNewsAssistant:
    def __init__(self):
        # Initialize Groq client (optional)
        self.groq_api_key = os.getenv('GROQ_API_KEY')
        self.client = None
        
        if self.groq_api_key:
            try:
                self.client = Groq(api_key=self.groq_api_key)
                print("Groq client initialized successfully")
            except Exception as e:
                print(f"Warning: Groq client initialization failed: {e}")
                print("Application will run without Groq function calling")
        else:
            print("No GROQ_API_KEY found. Application will run without Groq function calling")
            print("You can still use the direct news API with filters")
        
        # Check available news APIs (focus on Guardian)
        guardian_key = os.getenv('GUARDIAN_API_KEY')
        
        if guardian_key:
            print(f"Guardian API key found: {guardian_key[:10]}...")
            print("Available news APIs: Guardian")
            print("Guardian API features: Articles, thumbnails, ratings, author info, pagination")
        else:
            print("No Guardian API key found. Please add GUARDIAN_API_KEY to your .env file")
            print("Get your free API key at: https://open-platform.theguardian.com/")
        
        # Initialize news fetcher (always required)
        self.news_fetcher = NewsFetcher()
        
        # Define the function schema for Groq
        self.function_schema = {
            "name": "get_news_headlines",
            "description": "Fetch latest news headlines by topic, country, or category",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "Search term for news articles (e.g., 'technology', 'AI', 'climate change')"
                    },
                    "country": {
                        "type": "string",
                        "description": "Country code for news (e.g., 'us', 'gb', 'in', 'ca')"
                    },
                    "category": {
                        "type": "string",
                        "description": "News category",
                        "enum": ["business", "entertainment", "health", "science", "sports", "technology"]
                    },
                    "page_size": {
                        "type": "integer",
                        "description": "Number of articles to return (1-100)",
                        "minimum": 1,
                        "maximum": 100,
                        "default": 10
                    }
                }
            }
        }
    
    def get_news_headlines(self, topic: str = None, country: str = None, 
                          category: str = None, page_size: int = 10) -> dict:
        """
        Function that Groq can call to fetch news headlines
        """
        result = self.news_fetcher.get_news_headlines(
            topic=topic,
            country=country,
            category=category,
            page_size=page_size
        )
        return result
    
    def process_query(self, user_message: str) -> dict:
        """
        Process user message using Groq function calling
        """
        # If Groq client is not available, provide a simple response
        if self.client is None:
            return {
                'success': False,
                'error': 'Groq client not available. Please check your API key and try again.'
            }
        
        try:
            # Create the chat completion with function calling
            response = self.client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=[
                    {
                        "role": "system",
                        "content": """You are a helpful news assistant. You can fetch news headlines by topic, country, or category. 
                        When users ask for news, use the get_news_headlines function to fetch the latest headlines.
                        Always provide relevant and up-to-date information."""
                    },
                    {
                        "role": "user",
                        "content": user_message
                    }
                ],
                tools=[{
                    "type": "function",
                    "function": self.function_schema
                }],
                tool_choice="auto"
            )
            
            message = response.choices[0].message
            
            # Check if the model wants to call a function
            if message.tool_calls:
                # Get the function call details
                tool_call = message.tool_calls[0]
                function_name = tool_call.function.name
                
                try:
                    function_args = json.loads(tool_call.function.arguments)
                except json.JSONDecodeError as e:
                    return {
                        'success': False,
                        'error': f'Invalid JSON from Groq: {str(e)}. Raw arguments: {tool_call.function.arguments}'
                    }
                
                # Call the function
                if function_name == "get_news_headlines":
                    result = self.get_news_headlines(**function_args)
                    return {
                        'success': True,
                        'data': result,
                        'query': user_message
                    }
                else:
                    return {
                        'success': False,
                        'error': 'Unknown function requested'
                    }
            else:
                # Return the model's response if no function call
                return {
                    'success': True,
                    'data': {
                        'success': True,
                        'articles': [],
                        'message': message.content
                    },
                    'query': user_message
                }
                
        except Exception as e:
            # If Groq fails, try to parse the query manually for common patterns
            error_msg = str(e)
            if "tool_use_failed" in error_msg or "Failed to parse tool call" in error_msg:
                # Try to extract basic parameters from the query
                query_lower = user_message.lower()
                params = {}
                
                # Simple keyword extraction
                if any(word in query_lower for word in ['tech', 'technology', 'ai', 'artificial intelligence']):
                    params['topic'] = 'technology'
                elif any(word in query_lower for word in ['sport', 'sports', 'football', 'basketball']):
                    params['topic'] = 'sports'
                elif any(word in query_lower for word in ['business', 'economy', 'finance']):
                    params['topic'] = 'business'
                
                # Country extraction
                if 'us' in query_lower or 'usa' in query_lower or 'united states' in query_lower:
                    params['country'] = 'us'
                elif 'india' in query_lower or 'in' in query_lower:
                    params['country'] = 'in'
                elif 'uk' in query_lower or 'britain' in query_lower:
                    params['country'] = 'gb'
                
                if params:
                    result = self.get_news_headlines(**params)
                    return {
                        'success': True,
                        'data': result,
                        'query': user_message,
                        'note': 'Used fallback parsing due to Groq error'
                    }
            
            return {
                'success': False,
                'error': f"Error processing request: {str(e)}"
            }

# Initialize the assistant
try:
    assistant = WebNewsAssistant()
except Exception as e:
    print(f"Configuration Error: {e}")
    assistant = None

@app.route('/')
def index():
    """Serve the main web interface"""
    return render_template('index.html')

@app.route('/api/news', methods=['POST'])
def get_news():
    """API endpoint to fetch news using natural language queries"""
    if not assistant:
        return jsonify({
            'success': False,
            'error': 'News assistant not initialized. Check your API keys.'
        }), 500
    
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        
        if not query:
            return jsonify({
                'success': False,
                'error': 'Query is required'
            }), 400
        
        result = assistant.process_query(query)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/api/news/direct', methods=['POST'])
def get_news_direct():
    """API endpoint for direct news fetching without Groq processing"""
    if not assistant:
        return jsonify({
            'success': False,
            'error': 'News assistant not initialized. Check your API keys.'
        }), 500
    
    try:
        data = request.get_json()
        topic = data.get('topic')
        country = data.get('country')
        category = data.get('category')
        page_size = data.get('page_size', 10)
        
        result = assistant.get_news_headlines(
            topic=topic,
            country=country,
            category=category,
            page_size=page_size
        )
        
        return jsonify({
            'success': True,
            'data': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    guardian_available = bool(os.getenv('GUARDIAN_API_KEY'))
    
    return jsonify({
        'status': 'healthy',
        'assistant_initialized': assistant is not None,
        'groq_available': assistant.client is not None if assistant else False,
        'guardian_available': guardian_available,
        'groq_configured': bool(os.getenv('GROQ_API_KEY'))
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
