"""
Main application demonstrating Groq function calling for news fetching
Uses Groq's llama-3.3-70b-specdec model with function calling capabilities
"""

import os
import json
from typing import Dict, Any
from groq import Groq
from dotenv import load_dotenv
from news_fetcher import NewsFetcher

# Load environment variables
load_dotenv()

class NewsAssistant:
    def __init__(self):
        # Initialize Groq client
        self.groq_api_key = os.getenv('GROQ_API_KEY')
        if not self.groq_api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        
        self.client = Groq(api_key=self.groq_api_key)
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
                          category: str = None, page_size: int = 10) -> str:
        """
        Function that Groq can call to fetch news headlines
        """
        result = self.news_fetcher.get_news_headlines(
            topic=topic,
            country=country,
            category=category,
            page_size=page_size
        )
        return self.news_fetcher.format_news_output(result)
    
    def chat(self, user_message: str) -> str:
        """
        Process user message using Groq function calling
        """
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
                function_args = json.loads(tool_call.function.arguments)
                
                # Call the function
                if function_name == "get_news_headlines":
                    result = self.get_news_headlines(**function_args)
                    return result
                else:
                    return "❌ Unknown function requested"
            else:
                # Return the model's response if no function call
                return message.content
                
        except Exception as e:
            return f"❌ Error processing request: {str(e)}"
    
    def run_interactive(self):
        """
        Run the interactive news assistant
        """
        print("🤖 News Assistant with Groq Function Calling")
        print("=" * 50)
        print("Ask me about news! Examples:")
        print("• 'Show me tech news from the US'")
        print("• 'What's the latest sports news?'")
        print("• 'Get business news from India'")
        print("• 'Show me AI news'")
        print("• 'Type 'quit' to exit")
        print("=" * 50)
        
        while True:
            try:
                user_input = input("\n🔍 What news would you like to see? ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'bye']:
                    print("👋 Goodbye!")
                    break
                
                if not user_input:
                    continue
                
                print("\n🔄 Fetching news...")
                response = self.chat(user_input)
                print(f"\n{response}")
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {str(e)}")

def main():
    """
    Main function to run the news assistant
    """
    try:
        assistant = NewsAssistant()
        assistant.run_interactive()
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        print("\n📝 Please check your .env file and ensure you have:")
        print("• GROQ_API_KEY (get from https://console.groq.com/keys)")
        print("• NEWS_API_KEY (get from https://newsapi.org/register)")
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")

if __name__ == "__main__":
    main()
