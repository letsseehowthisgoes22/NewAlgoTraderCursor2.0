"""
Sentiment Analyst Agent
Synthesizes Reddit, Twitter/X, Finnhub news, Benzinga Pro for sentiment analysis.
"""
import asyncio
import aiohttp
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json

from utils.base_agent import BaseAgent
from utils.message_bus import Message


class SentimentAnalystAgent(BaseAgent):
    """Analyzes sentiment from social media and news sources."""
    
    def __init__(self, message_bus, config: Dict[str, Any]):
        super().__init__("sentiment_analyst", message_bus, config)
        self.api_keys = config.get('api_keys', {})
        self.llm_config = config.get('llm', {})
        self.reddit_client = None
        self.twitter_client = None
        
    async def initialize(self):
        """Initialize the agent."""
        await super().initialize()
        await self.message_bus.subscribe('sentiment_analysis_request', self._handle_analysis_request)
        # Initialize Reddit PRAW if configured
        if self.api_keys.get('reddit'):
            try:
                import praw
                self.reddit_client = praw.Reddit(
                    client_id=self.api_keys['reddit'].get('client_id'),
                    client_secret=self.api_keys['reddit'].get('client_secret'),
                    user_agent=self.api_keys['reddit'].get('user_agent', 'TradingBot/1.0')
                )
            except Exception as e:
                self.logger.warning(f"Reddit client not initialized: {e}")
    
    async def _handle_analysis_request(self, message: Message):
        """Handle requests for sentiment analysis."""
        symbol = message.payload.get('symbol')
        if symbol:
            result = await self.analyze({'symbol': symbol})
            await self.publish(
                'sentiment_analysis_result',
                {'symbol': symbol, 'analysis': result},
                receiver=message.sender,
                correlation_id=message.correlation_id
            )
    
    async def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Perform sentiment analysis."""
        symbol = context.get('symbol')
        if not symbol:
            return {'error': 'Symbol required'}
        
        self.logger.info(f"Analyzing sentiment for {symbol}")
        
        # Gather data from multiple sources concurrently
        reddit_data = await self._fetch_reddit_sentiment(symbol)
        twitter_data = await self._fetch_twitter_sentiment(symbol)
        news_data = await self._fetch_news_sentiment(symbol)
        benzinga_data = await self._fetch_benzinga_data(symbol)
        
        # Synthesize with chain-of-thought reasoning
        synthesis = await self._synthesize_sentiment(
            symbol, reddit_data, twitter_data, news_data, benzinga_data
        )
        
        return {
            'symbol': symbol,
            'timestamp': datetime.now().isoformat(),
            'reddit_sentiment': reddit_data,
            'twitter_sentiment': twitter_data,
            'news_sentiment': news_data,
            'benzinga_sentiment': benzinga_data,
            'overall_sentiment': synthesis.get('sentiment', 'neutral'),
            'confidence_interval': synthesis.get('confidence_interval', [0.4, 0.6]),
            'sentiment_score': synthesis.get('score', 0.5),
            'bullish_probability': synthesis.get('bullish_prob', 0.5),
            'bearish_probability': synthesis.get('bearish_prob', 0.5),
            'rationale': synthesis.get('rationale', '')
        }
    
    async def _fetch_reddit_sentiment(self, symbol: str) -> Dict[str, Any]:
        """Fetch Reddit sentiment using PRAW."""
        if not self.reddit_client:
            return {'sentiment': 'neutral', 'score': 0.5, 'posts': []}
        
        try:
            # Search relevant subreddits
            subreddits = ['stocks', 'investing', 'options', 'wallstreetbets']
            posts = []
            
            for subreddit_name in subreddits:
                try:
                    subreddit = self.reddit_client.subreddit(subreddit_name)
                    for post in subreddit.search(symbol, limit=10, time_filter='day'):
                        posts.append({
                            'title': post.title,
                            'score': post.score,
                            'comments': post.num_comments,
                            'created': datetime.fromtimestamp(post.created_utc).isoformat()
                        })
                except Exception as e:
                    self.logger.warning(f"Error fetching from {subreddit_name}: {e}")
            
            return {
                'sentiment': 'neutral',  # Would analyze with LLM
                'score': 0.5,
                'posts': posts[:20]  # Limit to 20 posts
            }
        except Exception as e:
            self.logger.error(f"Error fetching Reddit sentiment: {e}")
            return {'sentiment': 'neutral', 'score': 0.5, 'posts': []}
    
    async def _fetch_twitter_sentiment(self, symbol: str) -> Dict[str, Any]:
        """Fetch Twitter/X sentiment."""
        # Twitter API v2 integration
        # For now, return placeholder
        return {
            'sentiment': 'neutral',
            'score': 0.5,
            'tweets': [],
            'volume': 0
        }
    
    async def _fetch_news_sentiment(self, symbol: str) -> Dict[str, Any]:
        """Fetch news sentiment from Finnhub."""
        api_key = self.api_keys.get('finnhub')
        if not api_key:
            return {'sentiment': 'neutral', 'score': 0.5, 'articles': []}
        
        try:
            url = f"https://finnhub.io/api/v1/news?category=general&token={api_key}"
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        # Filter for symbol-related news
                        symbol_news = [n for n in data if symbol.lower() in n.get('headline', '').lower()]
                        return {
                            'sentiment': 'neutral',  # Would analyze with LLM
                            'score': 0.5,
                            'articles': symbol_news[:10]
                        }
        except Exception as e:
            self.logger.error(f"Error fetching Finnhub news: {e}")
        
        return {'sentiment': 'neutral', 'score': 0.5, 'articles': []}
    
    async def _fetch_benzinga_data(self, symbol: str) -> Dict[str, Any]:
        """Fetch data from Benzinga Pro API."""
        api_key = self.api_keys.get('benzinga')
        if not api_key:
            return {'sentiment': 'neutral', 'score': 0.5, 'news': []}
        
        # Benzinga API integration
        return {'sentiment': 'neutral', 'score': 0.5, 'news': []}
    
    async def _synthesize_sentiment(self, symbol: str, reddit: Dict, twitter: Dict, 
                                   news: Dict, benzinga: Dict) -> Dict[str, Any]:
        """Synthesize sentiment with chain-of-thought reasoning."""
        prompt = f"""
        Analyze sentiment for {symbol} from multiple sources:
        
        Reddit: {json.dumps(reddit, indent=2)}
        Twitter: {json.dumps(twitter, indent=2)}
        News: {json.dumps(news, indent=2)}
        Benzinga: {json.dumps(benzinga, indent=2)}
        
        Use chain-of-thought reasoning:
        1. Analyze each source independently
        2. Identify bullish and bearish signals
        3. Weight sources by reliability and recency
        4. Synthesize into overall sentiment
        
        Return JSON:
        {{
            "sentiment": "bullish|bearish|neutral",
            "score": 0.0-1.0,
            "confidence_interval": [lower, upper],
            "bullish_prob": 0.0-1.0,
            "bearish_prob": 0.0-1.0,
            "rationale": "detailed reasoning",
            "key_signals": ["signal1", "signal2"]
        }}
        """
        
        try:
            synthesis = await self._call_llm(prompt)
            return json.loads(synthesis) if isinstance(synthesis, str) else synthesis
        except Exception as e:
            self.logger.error(f"Error synthesizing sentiment: {e}")
            return {
                'sentiment': 'neutral',
                'score': 0.5,
                'confidence_interval': [0.4, 0.6],
                'bullish_prob': 0.5,
                'bearish_prob': 0.5,
                'rationale': 'Analysis unavailable'
            }
    
    async def _call_llm(self, prompt: str) -> str:
        """Call LLM for sentiment synthesis."""
        try:
            from utils.llm_provider import LLMProvider
            llm = LLMProvider({
                'api_keys': self.api_keys,
                'llm': self.llm_config
            })
            
            # If using Grok, can include Twitter queries in prompt
            # If using Claude with Connections, can access Reddit/Twitter
            enhanced_prompt = prompt
            
            # For Grok: Add Twitter search capability
            if self.llm_config.get('provider') == 'grok':
                enhanced_prompt = f"""{prompt}
                
                Note: You have access to Twitter/X data. If relevant, search for recent tweets about the symbol
                and incorporate that sentiment into your analysis."""
            
            system_prompt = """You are a sentiment analyst. Synthesize sentiment from multiple sources
            and return structured JSON with sentiment, score, confidence intervals, and rationale."""
            
            response = await llm.call(
                enhanced_prompt,
                system_prompt=system_prompt,
                temperature=0.3
            )
            return response
        except Exception as e:
            self.logger.error(f"Error calling LLM: {e}")
            return '{"sentiment": "neutral", "score": 0.5, "confidence_interval": [0.4, 0.6]}'

