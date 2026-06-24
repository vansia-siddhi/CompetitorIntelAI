import os
import json
import logging
from datetime import datetime
from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__, static_folder='static', template_folder='templates')
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
CORS(app)

# Create necessary directories
os.makedirs('reports', exist_ok=True)
os.makedirs('data', exist_ok=True)
os.makedirs('logs', exist_ok=True)

# Import core modules
from core.competitor_engine import CompetitorEngine
from core.website_analyzer import WebsiteAnalyzer
from core.social_analyzer import SocialAnalyzer
from core.seo_analyzer import SEOAnalyzer
from core.swot_analyzer import SWOTAnalyzer
from core.report_generator import ReportGenerator

# Initialize engines
competitor_engine = CompetitorEngine()
website_analyzer = WebsiteAnalyzer()
social_analyzer = SocialAnalyzer()
seo_analyzer = SEOAnalyzer()
swot_analyzer = SWOTAnalyzer()
report_generator = ReportGenerator()

# ============================================
# Routes
# ============================================

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """Dashboard page"""
    return render_template('dashboard.html')

@app.route('/competitor')
def competitor():
    """Competitor analysis page"""
    return render_template('competitor.html')

@app.route('/compare')
def compare():
    """Compare competitors page"""
    return render_template('compare.html')

@app.route('/report/<report_id>')
def view_report(report_id):
    """View a specific report"""
    return render_template('report.html', report_id=report_id)

# ============================================
# API Endpoints
# ============================================

@app.route('/api/analyze', methods=['POST'])
def analyze_competitor():
    """Analyze a single competitor"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        competitor_name = data.get('name', '').strip()

        if not url:
            return jsonify({'error': 'URL is required'}), 400

        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url

        logger.info(f"Analyzing competitor: {competitor_name or url}")

        # Run competitor analysis
        results = competitor_engine.analyze(url, competitor_name)

        # Generate report
        report_id = datetime.now().strftime('%Y%m%d_%H%M%S')
        report = report_generator.generate_competitor_report(results, report_id)

        # Save report
        report_path = f'reports/competitor_{report_id}.json'
        with open(report_path, 'w') as f:
            json.dump(results, f, indent=2)

        return jsonify({
            'success': True,
            'report_id': report_id,
            'results': results,
            'report': report
        })

    except Exception as e:
        logger.error(f"Analysis error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/compare', methods=['POST'])
def compare_competitors():
    """Compare multiple competitors"""
    try:
        data = request.get_json()
        competitors = data.get('competitors', [])

        if not competitors or len(competitors) < 2:
            return jsonify({'error': 'At least 2 competitors required'}), 400

        logger.info(f"Comparing {len(competitors)} competitors")

        results = competitor_engine.compare(competitors)

        return jsonify({
            'success': True,
            'results': results
        })

    except Exception as e:
        logger.error(f"Comparison error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/swot', methods=['POST'])
def analyze_swot():
    """Perform SWOT analysis"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        name = data.get('name', '').strip()

        if not url:
            return jsonify({'error': 'URL is required'}), 400

        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url

        logger.info(f"Performing SWOT analysis for: {name or url}")

        results = swot_analyzer.analyze(url, name)

        return jsonify({
            'success': True,
            'results': results
        })

    except Exception as e:
        logger.error(f"SWOT analysis error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/seo', methods=['POST'])
def analyze_seo():
    """Analyze SEO metrics"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()

        if not url:
            return jsonify({'error': 'URL is required'}), 400

        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url

        logger.info(f"Analyzing SEO for: {url}")

        results = seo_analyzer.analyze(url)

        return jsonify({
            'success': True,
            'results': results
        })

    except Exception as e:
        logger.error(f"SEO analysis error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/social', methods=['POST'])
def analyze_social():
    """Analyze social media presence"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        name = data.get('name', '').strip()

        if not url:
            return jsonify({'error': 'URL is required'}), 400

        logger.info(f"Analyzing social media for: {name or url}")

        results = social_analyzer.analyze(url, name)

        return jsonify({
            'success': True,
            'results': results
        })

    except Exception as e:
        logger.error(f"Social analysis error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/report/<report_id>', methods=['GET'])
def get_report(report_id):
    """Get a saved report"""
    try:
        report_path = f'reports/competitor_{report_id}.json'
        if not os.path.exists(report_path):
            return jsonify({'error': 'Report not found'}), 404

        with open(report_path, 'r') as f:
            report_data = json.load(f)

        return jsonify(report_data)

    except Exception as e:
        logger.error(f"Report fetch error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/reports', methods=['GET'])
def list_reports():
    """List all reports"""
    try:
        reports = []
        for filename in os.listdir('reports'):
            if filename.startswith('competitor_') and filename.endswith('.json'):
                filepath = os.path.join('reports', filename)
                try:
                    with open(filepath, 'r') as f:
                        data = json.load(f)
                        report_id = filename.replace('competitor_', '').replace('.json', '')
                        reports.append({
                            'id': report_id,
                            'name': data.get('name', ''),
                            'url': data.get('url', ''),
                            'timestamp': data.get('timestamp', ''),
                            'score': data.get('overall_score', 0),
                            'strengths': len(data.get('swot', {}).get('strengths', [])),
                            'weaknesses': len(data.get('swot', {}).get('weaknesses', []))
                        })
                except:
                    continue

        reports.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        return jsonify({'reports': reports})

    except Exception as e:
        logger.error(f"Reports list error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/export-pdf/<report_id>', methods=['GET'])
def export_pdf(report_id):
    """Export report as PDF"""
    try:
        report_path = f'reports/competitor_{report_id}.json'
        if not os.path.exists(report_path):
            return jsonify({'error': 'Report not found'}), 404

        with open(report_path, 'r') as f:
            report_data = json.load(f)

        pdf_path = f'reports/competitor_{report_id}.pdf'
        report_generator.export_pdf(report_data, pdf_path)

        if os.path.exists(pdf_path):
            return send_file(pdf_path, as_attachment=True, download_name=f'competitor_report_{report_id}.pdf')
        else:
            return jsonify({'error': 'PDF generation failed'}), 500

    except Exception as e:
        logger.error(f"PDF export error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

# ============================================
# Main
# ============================================

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'True').lower() == 'true'

    print(f"""
    ========================================
    CompetitorIntel AI
    ========================================
    Running on: http://localhost:{port}
    Version: 1.0.0
    Status: Ready
    ========================================
    """)

    app.run(debug=debug, host='0.0.0.0', port=port)
