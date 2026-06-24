import re
import requests
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

class SocialAnalyzer:
    """Analyze social media presence"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })

    def analyze(self, url, name=None):
        """Analyze social media presence"""
        results = {
            'platforms': [],
            'total_followers': 0,
            'engagement_score': 0,
            'social_links': [],
            'mentions': [],
            'sentiment': 'neutral'
        }

        try:
            # Scrape website for social links
            response = self.session.get(url, timeout=15)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                html = str(soup)

                # Find social media links
                social_patterns = {
                    'facebook': r'(?:https?://)?(?:www\.)?facebook\.com/[^\s"\']+',
                    'twitter': r'(?:https?://)?(?:www\.)?twitter\.com/[^\s"\']+|(?:https?://)?(?:www\.)?x\.com/[^\s"\']+',
                    'linkedin': r'(?:https?://)?(?:www\.)?linkedin\.com/(?:company|in)/[^\s"\']+',
                    'instagram': r'(?:https?://)?(?:www\.)?instagram\.com/[^\s"\']+',
                    'youtube': r'(?:https?://)?(?:www\.)?youtube\.com/[^\s"\']+',
                }

                for platform, pattern in social_patterns.items():
                    matches = re.findall(pattern, html, re.IGNORECASE)
                    if matches:
                        results['platforms'].append(platform)
                        results['social_links'].append({
                            'platform': platform,
                            'url': matches[0]
                        })

                # Estimate followers
                results['total_followers'] = len(results['platforms']) * 100

                # Engagement score
                results['engagement_score'] = min(100, len(results['platforms']) * 25)

                # Sentiment analysis (simplified)
                results['sentiment'] = self._analyze_sentiment(soup)

        except Exception as e:
            logger.error(f"Social analysis error: {str(e)}")

        return results

    def _analyze_sentiment(self, soup):
        """Analyze sentiment (simplified)"""
        text = soup.get_text().lower()

        positive_words = ['great', 'excellent', 'amazing', 'best', 'love', 'innovative', 'leading']
        negative_words = ['poor', 'bad', 'terrible', 'worst', 'hate', 'outdated', 'broken']

        positive_count = sum(1 for word in positive_words if word in text)
        negative_count = sum(1 for word in negative_words if word in text)

        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'
