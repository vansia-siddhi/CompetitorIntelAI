import re
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import logging
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

class CompetitorEngine:
    """Core competitor analysis engine - FIXED"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        })

    def analyze(self, url, name=None):
        """Analyze a competitor"""
        logger.info(f"Analyzing competitor: {name or url}")

        if not name:
            parsed = urlparse(url)
            domain = parsed.netloc.replace('www.', '')
            name = domain.split('.')[0].title()

        soup = self._scrape_website(url)

        results = {
            'url': url,
            'name': name,
            'timestamp': datetime.now().isoformat(),
            'website': {},
            'seo': {},
            'social': {},
            'swot': {},
            'overall_score': 0,
            'recommendations': [],
            'technologies': [],
            'has_ssl': False,
            'social_platforms': [],
            'social_engagement': 0
        }

        if soup:
            # Analyze website
            website_data = self._analyze_website(soup, url)
            results['website'] = website_data

            # Extract technologies
            results['technologies'] = website_data.get('technologies', [])

            # Extract SSL status
            results['has_ssl'] = website_data.get('has_ssl', False)

            # Analyze SEO
            results['seo'] = self._analyze_seo(soup, url)

            # Analyze social presence
            social_data = self._analyze_social(soup, url)
            results['social'] = social_data
            results['social_platforms'] = social_data.get('platforms', [])
            results['social_engagement'] = social_data.get('engagement_score', 0)

            # Perform SWOT analysis
            results['swot'] = self._analyze_swot(results)

            # Calculate overall score
            results['overall_score'] = self._calculate_score(results)

            # Generate recommendations
            results['recommendations'] = self._generate_recommendations(results)

        return results

    def _scrape_website(self, url):
        """Scrape website"""
        try:
            response = self.session.get(url, timeout=15, allow_redirects=True)
            if response.status_code == 200:
                return BeautifulSoup(response.text, 'html.parser')
            return None
        except Exception as e:
            logger.error(f"Scrape error: {str(e)}")
            return None

    def _analyze_website(self, soup, url):
        """Analyze website content"""
        from core.website_analyzer import WebsiteAnalyzer
        analyzer = WebsiteAnalyzer()
        return analyzer.analyze(url)

    def _analyze_seo(self, soup, url):
        """Analyze SEO metrics"""
        results = {
            'has_ssl': url.startswith('https'),
            'meta_title': '',
            'meta_description': '',
            'headings': {},
            'images_with_alt': 0,
            'images_without_alt': 0,
            'internal_links': 0,
            'external_links': 0,
            'broken_links': 0,
        }

        # Meta title
        title_tag = soup.find('title')
        if title_tag:
            results['meta_title'] = title_tag.string.strip() if title_tag.string else ''

        # Meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            results['meta_description'] = meta_desc.get('content', '')

        # Headings
        for h in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            headings = soup.find_all(h)
            results['headings'][h] = len(headings)

        # Images
        images = soup.find_all('img')
        for img in images:
            if img.get('alt'):
                results['images_with_alt'] += 1
            else:
                results['images_without_alt'] += 1

        # Links
        domain = urlparse(url).netloc
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            if href.startswith('/') or domain in href:
                results['internal_links'] += 1
            elif href.startswith('http'):
                results['external_links'] += 1

        return results

    def _analyze_social(self, soup, url):
        """Analyze social media presence - UPDATED"""
        results = {
            'platforms': [],
            'total_followers': 0,
            'engagement_score': 0,
            'social_links': []
        }

        # Use the improved social link detection from website_analyzer
        try:
            from core.website_analyzer import WebsiteAnalyzer
            analyzer = WebsiteAnalyzer()
            social_links = analyzer._get_social_links_improved(soup, str(soup))

            for link in social_links:
                platform = link.get('platform')
                if platform and platform not in results['platforms']:
                    results['platforms'].append(platform)
                    results['social_links'].append(link)
        except Exception as e:
            logger.warning(f"Social detection error: {str(e)}")
            # Fallback to simple detection
            social_links = self._get_social_links_fallback(soup)
            results['social_links'] = social_links
            results['platforms'] = list(set([l['platform'] for l in social_links]))

        # Calculate engagement score
        platform_count = len(results['platforms'])
        if platform_count >= 4:
            results['engagement_score'] = 90
        elif platform_count >= 3:
            results['engagement_score'] = 70
        elif platform_count >= 2:
            results['engagement_score'] = 50
        elif platform_count >= 1:
            results['engagement_score'] = 30
        else:
            results['engagement_score'] = 0

        results['total_followers'] = platform_count * 100

        return results

    def _get_social_links_fallback(self, soup):
        """Fallback social link detection"""
        social_links = []
        social_patterns = {
            'facebook': r'(?:https?://)?(?:www\.)?(?:facebook|fb)\.com/[^\s"\']+',
            'twitter': r'(?:https?://)?(?:www\.)?(?:twitter|x)\.com/[^\s"\']+',
            'linkedin': r'(?:https?://)?(?:www\.)?linkedin\.com/(?:company|in)/[^\s"\']+',
            'instagram': r'(?:https?://)?(?:www\.)?instagram\.com/[^\s"\']+',
            'youtube': r'(?:https?://)?(?:www\.)?youtube\.com/(?:c|channel|user|@)[^\s"\']+',
            'tiktok': r'(?:https?://)?(?:www\.)?tiktok\.com/@[^\s"\']+',
            'pinterest': r'(?:https?://)?(?:www\.)?pinterest\.com/[^\s"\']+',
            'github': r'(?:https?://)?(?:www\.)?github\.com/[^\s"\']+',
            'reddit': r'(?:https?://)?(?:www\.)?reddit\.com/(?:r|user)/[^\s"\']+',
            'medium': r'(?:https?://)?(?:www\.)?medium\.com/@[^\s"\']+',
        }

        html = str(soup)
        for platform, pattern in social_patterns.items():
            matches = re.findall(pattern, html, re.IGNORECASE)
            if matches:
                for match in matches:
                    clean_url = match.split('"')[0].split("'")[0]
                    if clean_url and len(clean_url) > 10:
                        social_links.append({
                            'platform': platform,
                            'url': clean_url
                        })
                        break

        return social_links

    def _analyze_swot(self, results):
        """Perform SWOT analysis"""
        swot = {
            'strengths': [],
            'weaknesses': [],
            'opportunities': [],
            'threats': []
        }

        website = results.get('website', {})
        seo = results.get('seo', {})
        social = results.get('social', {})

        # STRENGTHS
        if website.get('mobile_friendly'):
            swot['strengths'].append('Mobile-friendly website')

        if results.get('has_ssl'):
            swot['strengths'].append('Secure HTTPS connection')

        if website.get('social_links') and len(website['social_links']) > 0:
            swot['strengths'].append(f'Active on {len(website["social_links"])} social platforms')

        if website.get('technologies') and len(website['technologies']) > 0:
            swot['strengths'].append(f'Uses {len(website["technologies"])} modern technologies')

        if seo.get('images_with_alt', 0) > 10:
            swot['strengths'].append('Good image optimization')

        # WEAKNESSES
        if seo.get('images_without_alt', 0) > 5:
            swot['weaknesses'].append(f"{seo['images_without_alt']} images missing alt text")

        if not results.get('has_ssl'):
            swot['weaknesses'].append('No SSL certificate (insecure)')

        if not website.get('keywords'):
            swot['weaknesses'].append('Limited keyword optimization')

        if not seo.get('meta_description'):
            swot['weaknesses'].append('No meta description for SEO')

        if not social.get('platforms'):
            swot['weaknesses'].append('No social media presence')

        # OPPORTUNITIES
        if not social.get('platforms'):
            swot['opportunities'].append('Untapped social media presence')

        if seo.get('external_links', 0) < 10:
            swot['opportunities'].append('Build more backlinks')

        if not website.get('keywords'):
            swot['opportunities'].append('Implement keyword strategy')

        if seo.get('headings', {}).get('h1', 0) == 0:
            swot['opportunities'].append('Add proper H1 heading for SEO')

        # THREATS
        if not results.get('has_ssl'):
            swot['threats'].append('Security vulnerabilities (no SSL)')

        if seo.get('images_without_alt', 0) > 10:
            swot['threats'].append('Accessibility issues')

        if not social.get('platforms'):
            swot['threats'].append('Losing social media visibility')

        return swot

    def _calculate_score(self, results):
        """Calculate overall score"""
        score = 0

        # Website score (30%)
        website_score = 0
        if results.get('website', {}).get('mobile_friendly'):
            website_score += 10
        if results.get('social_platforms'):
            website_score += 10
        if results.get('technologies'):
            website_score += 10
        website_score = min(30, website_score)

        # SEO score (35%)
        seo_score = 0
        if results.get('has_ssl'):
            seo_score += 10
        if results.get('seo', {}).get('meta_title'):
            seo_score += 10
        if results.get('seo', {}).get('meta_description'):
            seo_score += 10
        if results.get('seo', {}).get('images_with_alt', 0) > 5:
            seo_score += 5
        seo_score = min(35, seo_score)

        # Social score (35%)
        social_score = 0
        social_platforms = len(results.get('social_platforms', []))
        if social_platforms >= 4:
            social_score = 35
        elif social_platforms >= 3:
            social_score = 30
        elif social_platforms >= 2:
            social_score = 20
        elif social_platforms >= 1:
            social_score = 10

        score = website_score + seo_score + social_score
        return min(100, score)

    def _generate_recommendations(self, results):
        """Generate recommendations"""
        recommendations = []

        website = results.get('website', {})
        seo = results.get('seo', {})
        social = results.get('social', {})

        # Website recommendations
        if not website.get('mobile_friendly'):
            recommendations.append({
                'category': 'Website',
                'priority': 'high',
                'message': 'Implement responsive design for mobile users'
            })

        if not website.get('social_links'):
            recommendations.append({
                'category': 'Website',
                'priority': 'medium',
                'message': 'Add social media links to your website'
            })

        # SEO recommendations
        if not results.get('has_ssl'):
            recommendations.append({
                'category': 'SEO',
                'priority': 'high',
                'message': 'Implement SSL certificate for secure browsing'
            })

        if not seo.get('meta_description'):
            recommendations.append({
                'category': 'SEO',
                'priority': 'medium',
                'message': 'Add meta description for better search visibility'
            })

        if seo.get('images_without_alt', 0) > 5:
            recommendations.append({
                'category': 'SEO',
                'priority': 'medium',
                'message': f'Add alt text to {seo["images_without_alt"]} images'
            })

        if not website.get('keywords'):
            recommendations.append({
                'category': 'SEO',
                'priority': 'medium',
                'message': 'Add meta keywords for better targeting'
            })

        # Social recommendations
        if len(social.get('platforms', [])) < 3:
            recommendations.append({
                'category': 'Social',
                'priority': 'medium',
                'message': 'Expand social media presence to more platforms'
            })

        # Technology recommendations
        if not results.get('technologies'):
            recommendations.append({
                'category': 'Technology',
                'priority': 'low',
                'message': 'Consider using modern frameworks for better performance'
            })

        return recommendations

    def compare(self, competitors):
        """Compare multiple competitors"""
        results = {
            'competitors': [],
            'comparison': {},
            'summary': {}
        }

        for comp in competitors:
            url = comp.get('url', '')
            name = comp.get('name', '')
            if url:
                analysis = self.analyze(url, name)
                results['competitors'].append(analysis)

        if results['competitors']:
            comp_names = [c['name'] for c in results['competitors']]
            results['summary'] = {
                'total_competitors': len(results['competitors']),
                'average_score': sum(c['overall_score'] for c in results['competitors']) / len(results['competitors']),
                'top_performer': max(results['competitors'], key=lambda x: x['overall_score'])['name'],
                'weakest': min(results['competitors'], key=lambda x: x['overall_score'])['name']
            }

        return results
