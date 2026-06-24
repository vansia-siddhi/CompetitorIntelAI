import re
import requests
from bs4 import BeautifulSoup
import logging
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

class SWOTAnalyzer:
    """Perform SWOT analysis"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })

    def analyze(self, url, name=None):
        """Perform SWOT analysis"""
        results = {
            'url': url,
            'name': name or 'Unknown',
            'strengths': [],
            'weaknesses': [],
            'opportunities': [],
            'threats': [],
            'summary': ''
        }

        try:
            # Scrape website
            response = self.session.get(url, timeout=15, allow_redirects=True)
            if response.status_code != 200:
                results['error'] = f'Failed to fetch: {response.status_code}'
                return results

            soup = BeautifulSoup(response.text, 'html.parser')
            text = soup.get_text().lower()
            html = str(soup)

            # ============================================
            # STRENGTHS
            # ============================================
            strengths = []

            # Mobile friendly
            if soup.find('meta', attrs={'name': 'viewport'}):
                strengths.append('Mobile-friendly website')

            # SSL
            if url.startswith('https'):
                strengths.append('Secure HTTPS connection')

            # Social media presence
            social_patterns = ['facebook', 'twitter', 'linkedin', 'instagram', 'youtube']
            found_social = []
            for platform in social_patterns:
                if re.search(rf'(?:https?://)?(?:www\.)?{platform}\.com/[^\s"\']+', html, re.I):
                    found_social.append(platform)
            if found_social:
                strengths.append(f'Active on {", ".join(found_social)}')

            # Multiple headings (good structure)
            headings = soup.find_all(['h1', 'h2', 'h3'])
            if len(headings) > 5:
                strengths.append('Good content structure with multiple headings')

            # Keywords in title
            title = soup.find('title')
            if title and title.string and len(title.string.strip()) > 10:
                strengths.append('Clear and descriptive page title')

            results['strengths'] = strengths[:5]

            # ============================================
            # WEAKNESSES
            # ============================================
            weaknesses = []

            # Missing alt text
            images = soup.find_all('img')
            images_without_alt = [img for img in images if not img.get('alt')]
            if images_without_alt:
                weaknesses.append(f'{len(images_without_alt)} images missing alt text')

            # No meta description
            if not soup.find('meta', attrs={'name': 'description'}):
                weaknesses.append('No meta description')

            # No SSL
            if not url.startswith('https'):
                weaknesses.append('No SSL certificate')

            # Low word count
            word_count = len(soup.get_text().split())
            if word_count < 200:
                weaknesses.append(f'Low word count ({word_count} words)')

            results['weaknesses'] = weaknesses[:5]

            # ============================================
            # OPPORTUNITIES
            # ============================================
            opportunities = []

            # No social media
            if not found_social:
                opportunities.append('Untapped social media presence')

            # No blog
            if not re.search(r'blog|articles|posts', html, re.I):
                opportunities.append('Content marketing opportunity (blog)')

            # Few external links
            external_links = len([l for l in soup.find_all('a', href=True) if l.get('href', '').startswith('http')])
            if external_links < 10:
                opportunities.append('Build more backlinks')

            results['opportunities'] = opportunities[:5]

            # ============================================
            # THREATS
            # ============================================
            threats = []

            # No SSL
            if not url.startswith('https'):
                threats.append('Security vulnerabilities')

            # Too many images without alt
            if len(images_without_alt) > 10:
                threats.append('Accessibility issues')

            # No robots.txt
            try:
                robots_url = f"{url.rstrip('/')}/robots.txt"
                robots_response = self.session.get(robots_url, timeout=5)
                if robots_response.status_code != 200:
                    threats.append('No robots.txt file')
            except:
                threats.append('Robots.txt check failed')

            results['threats'] = threats[:5]

            # ============================================
            # SUMMARY
            # ============================================
            summary = f"{name or 'The website'} shows "
            if len(results['strengths']) > 2:
                summary += "strong performance in multiple areas"
            else:
                summary += "good potential but needs improvements"

            if len(results['weaknesses']) > 2:
                summary += f", with {len(results['weaknesses'])} areas needing attention"

            if len(results['opportunities']) > 2:
                summary += ". Multiple opportunities identified for growth"

            results['summary'] = summary

        except Exception as e:
            logger.error(f"SWOT analysis error: {str(e)}")
            results['error'] = str(e)

        return results
