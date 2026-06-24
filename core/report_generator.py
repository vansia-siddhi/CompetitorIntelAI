import json
import logging
from datetime import datetime
import os

logger = logging.getLogger(__name__)

class ReportGenerator:
    """Generate competitor reports"""

    def generate_competitor_report(self, results, report_id):
        """Generate competitor report"""
        report = {
            'id': report_id,
            'url': results.get('url', ''),
            'name': results.get('name', 'Unknown'),
            'timestamp': results.get('timestamp', datetime.now().isoformat()),
            'overall_score': results.get('overall_score', 0),
            'website': results.get('website', {}),
            'seo': results.get('seo', {}),
            'social': results.get('social', {}),
            'swot': results.get('swot', {}),
            'recommendations': results.get('recommendations', []),
            'summary': self._generate_summary(results)
        }
        return report

    def _generate_summary(self, results):
        """Generate summary"""
        summary = {
            'strengths_count': len(results.get('swot', {}).get('strengths', [])),
            'weaknesses_count': len(results.get('swot', {}).get('weaknesses', [])),
            'opportunities_count': len(results.get('swot', {}).get('opportunities', [])),
            'threats_count': len(results.get('swot', {}).get('threats', [])),
            'recommendations_count': len(results.get('recommendations', [])),
            'overall_score': results.get('overall_score', 0)
        }
        return summary

    def export_pdf(self, report_data, filepath):
        """Export report as PDF"""
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors
            from reportlab.lib.units import inch
            from reportlab.lib.enums import TA_CENTER, TA_LEFT

            doc = SimpleDocTemplate(
                filepath,
                pagesize=letter,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=72
            )

            styles = getSampleStyleSheet()
            story = []

            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#2c3e50'),
                alignment=TA_CENTER,
                spaceAfter=30,
                fontName='Helvetica-Bold'
            )
            story.append(Paragraph('CompetitorIntel AI Report', title_style))
            story.append(Spacer(1, 10))

            # Metadata
            meta_style = ParagraphStyle(
                'MetaStyle',
                parent=styles['Normal'],
                fontSize=10,
                textColor=colors.HexColor('#7f8c8d'),
                alignment=TA_CENTER,
                spaceAfter=20
            )

            name = report_data.get('name', 'Unknown')
            url = report_data.get('url', '')
            timestamp = report_data.get('timestamp', datetime.now().isoformat())

            story.append(Paragraph(f'<b>Competitor:</b> {name}', meta_style))
            story.append(Paragraph(f'<b>URL:</b> {url}', meta_style))
            story.append(Paragraph(f'<b>Generated:</b> {timestamp}', meta_style))
            story.append(Spacer(1, 20))

            # Overall Score
            score = report_data.get('overall_score', 0)
            score_color = '#27ae60' if score >= 80 else '#f39c12' if score >= 60 else '#e74c3c'

            score_style = ParagraphStyle(
                'ScoreStyle',
                parent=styles['Heading1'],
                fontSize=48,
                textColor=colors.HexColor(score_color),
                alignment=TA_CENTER,
                spaceAfter=5,
                fontName='Helvetica-Bold'
            )
            story.append(Paragraph(f'{score}%', score_style))

            score_label_style = ParagraphStyle(
                'ScoreLabelStyle',
                parent=styles['Normal'],
                fontSize=14,
                textColor=colors.HexColor('#34495e'),
                alignment=TA_CENTER,
                spaceAfter=20
            )
            story.append(Paragraph('Overall Score', score_label_style))
            story.append(Spacer(1, 20))

            # SWOT Analysis
            swot = report_data.get('swot', {})

            if swot.get('strengths') or swot.get('weaknesses') or swot.get('opportunities') or swot.get('threats'):
                story.append(Paragraph('SWOT Analysis', styles['Heading2']))
                story.append(Spacer(1, 10))

                swot_data = [
                    ['Strengths', 'Weaknesses'],
                    ['\n'.join(['• ' + s for s in swot.get('strengths', [])[:5]]) or 'None identified',
                     '\n'.join(['• ' + w for w in swot.get('weaknesses', [])[:5]]) or 'None identified'],
                    ['Opportunities', 'Threats'],
                    ['\n'.join(['• ' + o for o in swot.get('opportunities', [])[:5]]) or 'None identified',
                     '\n'.join(['• ' + t for t in swot.get('threats', [])[:5]]) or 'None identified']
                ]

                swot_table = Table(swot_data, colWidths=[3.5*inch, 3.5*inch])
                swot_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (0, 0), colors.HexColor('#27ae60')),
                    ('BACKGROUND', (1, 0), (1, 0), colors.HexColor('#e74c3c')),
                    ('BACKGROUND', (0, 2), (0, 2), colors.HexColor('#3498db')),
                    ('BACKGROUND', (1, 2), (1, 2), colors.HexColor('#f39c12')),
                    ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                    ('BACKGROUND', (0, 1), (1, 1), colors.beige),
                    ('BACKGROUND', (0, 3), (1, 3), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ]))
                story.append(swot_table)
                story.append(Spacer(1, 20))

            # Recommendations
            recommendations = report_data.get('recommendations', [])
            if recommendations:
                story.append(Paragraph('Recommendations', styles['Heading2']))
                story.append(Spacer(1, 10))

                rec_style = ParagraphStyle(
                    'RecStyle',
                    parent=styles['Normal'],
                    fontSize=10,
                    textColor=colors.HexColor('#2c3e50'),
                    leftIndent=10,
                    spaceAfter=6
                )

                for rec in recommendations:
                    if isinstance(rec, dict):
                        priority = rec.get('priority', 'low')
                        icon = '🔴' if priority == 'high' else '🟡' if priority == 'medium' else '🟢'
                        message = rec.get('message', str(rec))
                        category = rec.get('category', 'General')
                        rec_text = f'{icon} <b>[{category}]</b> {message}'
                        story.append(Paragraph(rec_text, rec_style))
                        story.append(Spacer(1, 3))

            # Build PDF
            doc.build(story)
            logger.info(f"PDF report generated: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"PDF generation error: {str(e)}")
            raise
