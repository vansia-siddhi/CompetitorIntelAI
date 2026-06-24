import re
import requests
from bs4 import BeautifulSoup
import logging
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

class SEOAnalyzer:
    """Analyze SEO metrics"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })

    def analyze(self, url):
        """Analyze SEO metrics"""
        results = {
            'url': url,
            'has_ssl': url.startswith('https'),
            'meta_title': '',
            'meta_description': '',
            'meta_keywords': [],
            'headings': {},
            'images': {},
            'links': {},
            'keywords_density': {},
            'performance': {},
            'mobile_friendly': False,
            'sitemap': False,
            'robots_txt': False
        }

        try:
            response = self.session.get(url, timeout=15, allow_redirects=True)
            if response.status_code != 200:
                results['error'] = f'Failed to fetch: {response.status_code}'
                return results

            soup = BeautifulSoup(response.text, 'html.parser')

            # Meta title
            title = soup.find('title')
            results['meta_title'] = title.string.strip() if title and title.string else ''

            # Meta description
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            results['meta_description'] = meta_desc.get('content', '') if meta_desc else ''

            # Meta keywords
            meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
            if meta_keywords:
                keywords = meta_keywords.get('content', '')
                results['meta_keywords'] = [k.strip() for k in keywords.split(',') if k.strip()]

            # Headings
            for h in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                results['headings'][h] = len(soup.find_all(h))

            # Images
            images = soup.find_all('img')
            results['images']['total'] = len(images)
            results['images']['with_alt'] = len([img for img in images if img.get('alt')])
            results['images']['without_alt'] = len([img for img in images if not img.get('alt')])

            # Links
            domain = urlparse(url).netloc
            internal = 0
            external = 0
            for link in soup.find_all('a', href=True):
                href = link.get('href', '')
                if href.startswith('/') or domain in href:
                    internal += 1
                elif href.startswith('http'):
                    external += 1
            results['links']['internal'] = internal
            results['links']['external'] = external

            # Mobile friendly
            viewport = soup.find('meta', attrs={'name': 'viewport'})
            results['mobile_friendly'] = bool(viewport)

            # Check sitemap
            results['sitemap'] = bool(soup.find('a', href=re.compile(r'sitemap', re.I)))

            # Check robots.txt
            try:
                robots_url = f"{url.rstrip('/')}/robots.txt"
                robots_response = self.session.get(robots_url, timeout=5)
                results['robots_txt'] = robots_response.status_code == 200
            except:
                pass

            # Performance (simplified)
            results['performance']['content_length'] = len(response.text)
            results['performance']['word_count'] = len(soup.get_text().split())

        except Exception as e:
            logger.error(f"SEO analysis error: {str(e)}")
            results['error'] = str(e)

        return results
