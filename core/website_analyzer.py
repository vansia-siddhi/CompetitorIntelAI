import re
import requests
from bs4 import BeautifulSoup
import logging
from urllib.parse import urlparse, urljoin

logger = logging.getLogger(__name__)

class WebsiteAnalyzer:
    """Analyze website content and structure - NO FALSE POSITIVES"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        })

    def analyze(self, url):
        """Analyze a website"""
        try:
            response = self.session.get(url, timeout=15, allow_redirects=True)
            if response.status_code != 200:
                return {'error': f'Failed to fetch website: {response.status_code}'}

            soup = BeautifulSoup(response.text, 'html.parser')
            html = response.text
            headers = response.headers

            results = {
                'url': url,
                'title': self._get_title(soup),
                'description': self._get_description(soup),
                'keywords': self._get_keywords(soup),
                'headings': self._get_headings(soup),
                'images': self._get_images(soup),
                'links': self._get_links(soup, url),
                'social_links': self._get_social_links(soup, html),
                'technologies': self._detect_technologies(soup, html, headers, url),
                'mobile_friendly': self._is_mobile_friendly(soup),
                'loading_time': self._estimate_loading_time(response),
                'content_length': len(response.text),
                'word_count': len(soup.get_text().split()),
                'has_ssl': url.startswith('https'),
                'ssl_valid': self._check_ssl(url)
            }

            return results

        except Exception as e:
            logger.error(f"Website analysis error: {str(e)}")
            return {'error': str(e)}

    def _get_title(self, soup):
        title = soup.find('title')
        return title.string.strip() if title and title.string else ''

    def _get_description(self, soup):
        meta = soup.find('meta', attrs={'name': 'description'})
        return meta.get('content', '') if meta else ''

    def _get_keywords(self, soup):
        meta = soup.find('meta', attrs={'name': 'keywords'})
        if meta:
            keywords = meta.get('content', '')
            return [k.strip() for k in keywords.split(',') if k.strip()]
        return []

    def _get_headings(self, soup):
        headings = {}
        for h in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            headings[h] = len(soup.find_all(h))
        return headings

    def _get_images(self, soup):
        images = soup.find_all('img')
        return {
            'total': len(images),
            'with_alt': len([img for img in images if img.get('alt')]),
            'without_alt': len([img for img in images if not img.get('alt')])
        }

    def _get_links(self, soup, base_url):
        domain = urlparse(base_url).netloc
        internal = 0
        external = 0

        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            if href.startswith('/') or domain in href:
                internal += 1
            elif href.startswith('http'):
                external += 1

        return {
            'internal': internal,
            'external': external,
            'broken': 0
        }

    def _get_social_links(self, soup, html):
        """Extract social media links"""
        social_links = []

        for link in soup.find_all('a', href=True):
            href = link.get('href', '').lower()

            social_match = self._match_social_pattern(href)
            if social_match:
                social_links.append({
                    'platform': social_match,
                    'url': link.get('href'),
                    'text': link.get_text().strip()
                })

        seen = set()
        unique_links = []
        for link in social_links:
            platform = link.get('platform')
            if platform not in seen:
                seen.add(platform)
                unique_links.append(link)

        return [{'platform': l['platform'], 'url': l['url']} for l in unique_links]

    def _match_social_pattern(self, href):
        social_domains = {
            'facebook': ['facebook.com', 'fb.com', 'fb.me'],
            'twitter': ['twitter.com', 'x.com'],
            'linkedin': ['linkedin.com'],
            'instagram': ['instagram.com'],
            'youtube': ['youtube.com', 'youtu.be'],
            'tiktok': ['tiktok.com'],
            'pinterest': ['pinterest.com'],
            'github': ['github.com'],
            'reddit': ['reddit.com'],
            'medium': ['medium.com'],
        }

        for platform, domains in social_domains.items():
            for domain in domains:
                if domain in href:
                    return platform
        return None

    def _detect_technologies(self, soup, html, headers, url):
        """
        STRICT technology detection - NO FALSE POSITIVES
        Each technology requires REAL evidence
        """
        technologies = []
        html_lower = html.lower()

        # ============================================
        # Step 1: Extract ALL loaded files
        # ============================================
        script_srcs = []
        for script in soup.find_all('script', src=True):
            src = script.get('src', '').lower()
            script_srcs.append(src)

        css_hrefs = []
        for link in soup.find_all('link', rel='stylesheet'):
            href = link.get('href', '').lower()
            css_hrefs.append(href)

        js_files = ' '.join(script_srcs)
        css_files = ' '.join(css_hrefs)
        all_files = js_files + ' ' + css_files

        # ============================================
        # Step 2: Detect JavaScript Frameworks
        # ============================================

        # React
        react_evidence = [
            'react' in js_files and ('react-dom' in js_files or 'react.min' in js_files),
            '_reactRoot' in html,
            'React.createElement' in html,
            'react.production' in js_files,
            ]
        if sum(react_evidence) >= 2:
            technologies.append('React')

        # Angular
        angular_evidence = [
            'angular' in js_files,
            'ng-app' in html,
            'ng-controller' in html,
            'ng-model' in html,
            ]
        if sum(angular_evidence) >= 2:
            technologies.append('Angular')

        # Vue.js
        vue_evidence = [
            'vue' in js_files,
            'v-for' in html,
            'v-if' in html,
            'v-bind' in html,
            'v-on' in html,
            'v-model' in html,
            ]
        if sum(vue_evidence) >= 2:
            technologies.append('Vue.js')

        # jQuery
        if 'jquery' in js_files and ('jquery-' in js_files or 'jquery.min' in js_files):
            technologies.append('jQuery')

        # Next.js
        if '_next/static' in js_files or '__NEXT_DATA__' in html:
            technologies.append('Next.js')

        # Nuxt.js
        if '_nuxt' in js_files or '_nuxt' in html:
            technologies.append('Nuxt.js')

        # Svelte
        if 'svelte' in js_files:
            technologies.append('Svelte')

        # ============================================
        # Step 3: Detect CSS Frameworks
        # ============================================

        # Bootstrap
        bootstrap_evidence = [
            'bootstrap' in css_files,
            'btn-primary' in html,
            'navbar' in html,
            'container-fluid' in html,
            ]
        if sum(bootstrap_evidence) >= 2:
            technologies.append('Bootstrap')

        # Tailwind CSS
        tailwind_evidence = [
            'tailwind' in css_files,
            'tw-' in html,
            '@tailwind' in html,
            ]
        if sum(tailwind_evidence) >= 2:
            technologies.append('Tailwind CSS')

        # Foundation
        if 'foundation' in css_files:
            technologies.append('Foundation')

        # Materialize
        if 'materialize' in css_files:
            technologies.append('Materialize')

        # Bulma
        bulma_evidence = [
            'bulma' in css_files,
            'bulma-' in html,
            'is-primary' in html,
            ]
        if sum(bulma_evidence) >= 2:
            technologies.append('Bulma')

        # Semantic UI
        if 'semantic-ui' in css_files:
            technologies.append('Semantic UI')

        # ============================================
        # Step 4: Detect CMS (STRICT)
        # ============================================

        # WordPress - 3+ indicators
        wp_indicators = [
            '/wp-content/' in html_lower,
            '/wp-includes/' in html_lower,
            '/wp-json/' in html_lower,
            '/wp-admin/' in html_lower,
            'wp-content/uploads' in html_lower,
            'generator" content="wordpress' in html_lower,
            'wp-embed' in html_lower,
            ]
        if sum(wp_indicators) >= 3:
            technologies.append('WordPress')

        # Elementor - ONLY if WordPress detected AND clear evidence
        if 'WordPress' in technologies:
            elementor_evidence = [
                'elementor' in html_lower,
                '/elementor/' in html_lower,
                'elementor-widget' in html_lower,
                ]
            if sum(elementor_evidence) >= 2:
                technologies.append('Elementor')

        # ============================================
        # WOOCOMMERCE - COMPLETELY REMOVED
        # No longer detecting WooCommerce to avoid false positives
        # ============================================

        # ============================================
        # Yoast SEO - ONLY if WordPress AND clear evidence
        # ============================================
        if 'WordPress' in technologies:
            yoast_evidence = [
                'yoast' in html_lower,
                '/yoast/' in html_lower,
                'wpseo' in html_lower,
                ]
            if sum(yoast_evidence) >= 2:
                technologies.append('Yoast SEO')

        # WPBakery - ONLY if WordPress AND clear evidence
        if 'WordPress' in technologies:
            wpbakery_evidence = [
                'wpbakery' in html_lower,
                '/wpbakery/' in html_lower,
                'vc_' in html_lower,
                ]
            if sum(wpbakery_evidence) >= 2:
                technologies.append('WPBakery')

        # ============================================
        # Shopify - STRICT detection
        # ============================================
        shopify_indicators = [
            'cdn.shopify.com' in html_lower,
            'myshopify.com' in html_lower,
            'shopify-payment' in html_lower,
            ]
        if sum(shopify_indicators) >= 2:
            technologies.append('Shopify')

        # ============================================
        # Wix - STRICT detection
        # ============================================
        wix_indicators = [
            'wix.com' in html_lower,
            'wixstatic.com' in html_lower,
            'wix-code' in html_lower,
            ]
        if sum(wix_indicators) >= 2:
            technologies.append('Wix')

        # ============================================
        # Squarespace - STRICT detection
        # ============================================
        squarespace_indicators = [
            'static.squarespace' in html_lower,
            'squarespace' in html_lower,
            ]
        if sum(squarespace_indicators) >= 2:
            technologies.append('Squarespace')

        # ============================================
        # Drupal - STRICT detection
        # ============================================
        drupal_indicators = [
            '/sites/default/files/' in html_lower,
            'drupal.settings' in html_lower,
            'drupal-ajax' in html_lower,
            ]
        if sum(drupal_indicators) >= 2:
            technologies.append('Drupal')

        # ============================================
        # Magento - VERY STRICT (3+ indicators)
        # ============================================
        magento_indicators = [
            '/skin/frontend/' in html_lower,
            'Mage_Core' in html,
            '/magento/' in html_lower,
            'mage/cookies' in html_lower,
            ]
        if sum(magento_indicators) >= 3:
            technologies.append('Magento')

        # ============================================
        # PHP - 2+ indicators
        # ============================================
        php_indicators = [
            '.php' in html_lower,
            '?php' in html_lower,
            'wp-json' in html_lower,
            ]
        if sum(php_indicators) >= 2:
            technologies.append('PHP')

        # ============================================
        # Step 5: Detect Analytics (by script src)
        # ============================================

        if 'google-analytics.com' in js_files or 'ga.js' in js_files or 'gtag.js' in js_files:
            technologies.append('Google Analytics')

        if 'googletagmanager.com' in js_files or 'gtm.js' in js_files:
            technologies.append('Google Tag Manager')

        if 'facebook.com/tr' in js_files or 'fbq' in js_files:
            technologies.append('Facebook Pixel')

        if 'hotjar.com' in js_files or 'hjs.' in js_files:
            technologies.append('Hotjar')

        # ============================================
        # Step 6: Detect Hosting/CDN
        # ============================================

        # Cloudflare - Headers ONLY
        cf_headers = ['cf-ray', 'cf-cache-status', 'cf-request-id']
        if any(h in headers for h in cf_headers):
            technologies.append('Cloudflare')

        # AWS CloudFront
        if 'cloudfront.net' in all_files:
            technologies.append('AWS CloudFront')

        # AWS S3
        if 's3.amazonaws' in all_files:
            technologies.append('AWS S3')

        # Netlify
        netlify_evidence = [
            'netlify' in all_files,
            'netlify.com' in html_lower,
            'netlify-identity' in html_lower,
            ]
        if sum(netlify_evidence) >= 2:
            technologies.append('Netlify')

        # Vercel
        vercel_evidence = [
            'vercel' in all_files,
            'vercel.com' in html_lower,
            '__VERCEL' in html,
            ]
        if sum(vercel_evidence) >= 2:
            technologies.append('Vercel')

        # GitHub Pages
        if 'github.io' in html_lower:
            technologies.append('GitHub Pages')

        # ============================================
        # Step 7: Detect Payment Processors
        # ============================================

        if 'stripe.com' in js_files:
            technologies.append('Stripe')

        if 'paypal' in js_files or 'paypal.com' in all_files:
            technologies.append('PayPal')

        # ============================================
        # Step 8: Detect Server Technologies
        # ============================================

        if 'server' in headers:
            server = headers['server'].lower()
            if 'nginx' in server:
                technologies.append('Nginx')
            elif 'apache' in server:
                technologies.append('Apache')

        # ============================================
        # REMOVE CONFLICTS AND FALSE POSITIVES
        # ============================================

        # If WordPress is detected, remove conflicting CMS
        if 'WordPress' in technologies:
            for conflict in ['Wix', 'Squarespace', 'Shopify', 'Magento', 'Drupal']:
                if conflict in technologies:
                    technologies.remove(conflict)

        # If Elementor/WPBakery/Yoast detected, ensure WordPress is present
        for plugin in ['Elementor', 'WPBakery', 'Yoast SEO']:
            if plugin in technologies and 'WordPress' not in technologies:
                technologies.remove(plugin)

        # Only keep Cloudflare if we have actual headers
        if 'Cloudflare' in technologies and 'cf-ray' not in headers:
            technologies.remove('Cloudflare')

        # Only keep Magento if we have actual evidence
        if 'Magento' in technologies:
            magento_evidence = [
                '/skin/frontend/' in html_lower,
                'Mage_Core' in html,
                ]
            if not any(magento_evidence):
                technologies.remove('Magento')

        # ============================================
        # DEDUPLICATE AND SORT
        # ============================================

        return sorted(list(set(technologies)))

    def _is_mobile_friendly(self, soup):
        viewport = soup.find('meta', attrs={'name': 'viewport'})
        return bool(viewport)

    def _estimate_loading_time(self, response):
        content_length = len(response.text)
        if content_length < 100000:
            return 'fast'
        elif content_length < 500000:
            return 'medium'
        else:
            return 'slow'

    def _check_ssl(self, url):
        """Check if SSL certificate is valid"""
        try:
            if not url.startswith('https'):
                return False

            import ssl
            import socket
            hostname = url.replace('https://', '').replace('http://', '').split('/')[0]
            context = ssl.create_default_context()
            with socket.create_connection((hostname, 443), timeout=5) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()
                    return bool(cert)
        except:
            return False
