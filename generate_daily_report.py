#!/usr/bin/env python3
"""
KOG Bonds Daily Report Generator
Generates and emails daily campaign performance report

Runs every morning at 8:00 AM EST

Author: ProGrowth Marketing
Date: February 2026
"""

import os
import sys
import json
from datetime import datetime, timedelta
from typing import Dict, List
from pathlib import Path

# Import drip campaign agent for shared utilities
from drip_campaign_agent import DripCampaignAgent


class DailyReportGenerator:
    """Generate and email daily performance report to KOG team"""

    def __init__(self):
        """Initialize report generator"""
        self.agent = DripCampaignAgent()
        self.report_date = datetime.now()
        self.yesterday = datetime.now() - timedelta(days=1)

    def generate_report(self) -> str:
        """Generate comprehensive daily report"""

        print(f"\n📊 Generating daily report for {self.report_date.strftime('%B %d, %Y')}...")

        # 1. Get all contractors from Google Sheets
        contractors = self.agent._get_contractors_from_sheet()

        # 2. Calculate metrics
        metrics = self._calculate_metrics(contractors)

        # 3. Categorize contractors
        categorized = self._categorize_contractors(contractors)

        # 4. Get upcoming actions
        upcoming = self._get_upcoming_actions(contractors)

        # 5. Generate HTML report
        report_html = self._format_report_html(metrics, categorized, upcoming)

        print(f"✅ Report generated successfully")

        return report_html

    def _calculate_metrics(self, contractors: List[Dict]) -> Dict:
        """Calculate campaign performance metrics"""

        total = len(contractors)
        in_sequence = len([c for c in contractors if c.get('Sequence_Status') == 'In Progress'])
        completed = len([c for c in contractors if c.get('Sequence_Status') == 'Completed'])
        paused = len([c for c in contractors if c.get('Sequence_Status') == 'Paused'])

        # Email sending metrics
        emails_sent_today = self._count_emails_sent_today(contractors)

        # Response metrics
        responses_received = len([c for c in contractors if c.get('Response_Received') == 'Yes'])

        # Tier distribution
        tier_1 = len([c for c in contractors if 'Tier 1' in str(c.get('Tier_Classification', ''))])
        tier_2 = len([c for c in contractors if 'Tier 2' in str(c.get('Tier_Classification', ''))])
        tier_3 = len([c for c in contractors if 'Tier 3' in str(c.get('Tier_Classification', ''))])

        return {
            'total_contractors': total,
            'in_sequence': in_sequence,
            'completed_sequences': completed,
            'paused_sequences': paused,
            'emails_sent_today': emails_sent_today,
            'responses_received': responses_received,
            'response_rate': f"{(responses_received / max(total, 1) * 100):.1f}%",
            'tier_1_count': tier_1,
            'tier_2_count': tier_2,
            'tier_3_count': tier_3
        }

    def _count_emails_sent_today(self, contractors: List[Dict]) -> int:
        """Count emails sent in last 24 hours"""

        count = 0
        cutoff = self.yesterday

        for contractor in contractors:
            for i in range(1, 5):
                sent_date_str = contractor.get(f'Email_{i}_Sent_Date')
                if sent_date_str:
                    try:
                        sent_date = datetime.fromisoformat(sent_date_str)
                        if sent_date >= cutoff:
                            count += 1
                    except:
                        pass

        return count

    def _categorize_contractors(self, contractors: List[Dict]) -> Dict:
        """Categorize contractors by status and response"""

        hot_leads = []
        warm_leads = []
        questions = []
        not_interested = []

        for contractor in contractors:
            if contractor.get('Response_Received') != 'Yes':
                continue

            sentiment = contractor.get('Response_Sentiment', '')
            buying_stage = contractor.get('Response_Buying_Stage', '')

            if buying_stage == 'Hot Lead' or sentiment == 'Highly Interested':
                hot_leads.append(contractor)
            elif buying_stage == 'Warm Lead' or sentiment == 'Interested':
                warm_leads.append(contractor)
            elif sentiment == 'Question':
                questions.append(contractor)
            elif sentiment == 'Not Interested' or buying_stage == 'Disqualified':
                not_interested.append(contractor)

        return {
            'hot_leads': hot_leads,
            'warm_leads': warm_leads,
            'questions': questions,
            'not_interested': not_interested
        }

    def _get_upcoming_actions(self, contractors: List[Dict]) -> Dict:
        """Get upcoming scheduled actions"""

        tomorrow = datetime.now() + timedelta(days=1)
        tomorrow_end = tomorrow + timedelta(days=1)

        emails_due_tomorrow = []

        for contractor in contractors:
            if contractor.get('Sequence_Status') != 'In Progress':
                continue

            next_due_str = contractor.get('Next_Email_Due_Date')
            if not next_due_str:
                continue

            try:
                next_due = datetime.fromisoformat(next_due_str)
                if tomorrow <= next_due < tomorrow_end:
                    next_email = contractor.get('Last_Email_Sent', 0) + 1
                    emails_due_tomorrow.append({
                        'contractor': contractor['Company_Name'],
                        'email_number': next_email,
                        'due_time': next_due.strftime('%H:%M')
                    })
            except:
                pass

        return {
            'emails_due_tomorrow': emails_due_tomorrow
        }

    def _format_report_html(self, metrics: Dict, categorized: Dict, upcoming: Dict) -> str:
        """Format report as HTML email"""

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
        }}
        .header {{
            background-color: #003366;
            color: white;
            padding: 20px;
            text-align: center;
        }}
        .summary {{
            background-color: #f0f0f0;
            padding: 20px;
            margin: 20px 0;
            border-radius: 5px;
        }}
        .summary ul {{
            list-style: none;
            padding: 0;
        }}
        .summary li {{
            padding: 5px 0;
        }}
        .section {{
            margin: 30px 0;
        }}
        .hot-lead {{
            border-left: 4px solid #ff4444;
            padding: 15px;
            margin: 10px 0;
            background-color: #fff5f5;
        }}
        .warm-lead {{
            border-left: 4px solid #ffaa00;
            padding: 15px;
            margin: 10px 0;
            background-color: #fff9e6;
        }}
        .question {{
            border-left: 4px solid #4444ff;
            padding: 15px;
            margin: 10px 0;
            background-color: #f0f0ff;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 20px 0;
        }}
        th, td {{
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }}
        th {{
            background-color: #003366;
            color: white;
        }}
        .metric-value {{
            font-size: 24px;
            font-weight: bold;
            color: #003366;
        }}
        .footer {{
            margin-top: 40px;
            padding: 20px;
            background-color: #f0f0f0;
            text-align: center;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>KOG BONDS - Daily Drip Campaign Report</h1>
        <p><strong>Date:</strong> {self.report_date.strftime('%B %d, %Y')}</p>
        <p>Report Period: {self.yesterday.strftime('%b %d, %Y 8:00 AM')} - {self.report_date.strftime('%b %d, %Y 8:00 AM')}</p>
    </div>

    <div class="summary">
        <h2>📊 Executive Summary</h2>
        <ul>
            <li><strong>Total Contractors in Database:</strong> <span class="metric-value">{metrics['total_contractors']}</span></li>
            <li><strong>Active Sequences:</strong> <span class="metric-value">{metrics['in_sequence']}</span></li>
            <li><strong>Completed Sequences:</strong> <span class="metric-value">{metrics['completed_sequences']}</span></li>
            <li><strong>Emails Sent (Last 24h):</strong> <span class="metric-value">{metrics['emails_sent_today']}</span></li>
            <li><strong>Total Responses:</strong> <span class="metric-value">{metrics['responses_received']}</span> ({metrics['response_rate']})</li>
            <li><strong>Hot Leads:</strong> <span class="metric-value" style="color: #ff4444;">{len(categorized['hot_leads'])}</span></li>
        </ul>
    </div>

    {self._format_hot_leads_section(categorized['hot_leads'])}
    {self._format_warm_leads_section(categorized['warm_leads'])}
    {self._format_questions_section(categorized['questions'])}
    {self._format_tier_distribution(metrics)}
    {self._format_upcoming_actions(upcoming)}

    <div class="footer">
        <p><strong>Full Campaign Data:</strong></p>
        <p><a href="{self.agent.config['poc_settings']['google_sheet_url']}">View Google Sheets Dashboard</a></p>
        <p style="margin-top: 20px; font-size: 12px; color: #666;">
            Generated by KOG Bonds Drip Campaign System<br>
            ProGrowth Marketing
        </p>
    </div>
</body>
</html>
        """

        return html

    def _format_hot_leads_section(self, hot_leads: List[Dict]) -> str:
        """Format hot leads section"""

        if not hot_leads:
            return ""

        html = '<div class="section"><h2>🔥 HOT LEADS (Immediate Action Required)</h2>'

        for i, lead in enumerate(hot_leads, 1):
            html += f"""
            <div class="hot-lead">
                <h3>HOT LEAD #{i}: {lead.get('Company_Name', 'N/A')}</h3>
                <p><strong>Location:</strong> {lead.get('City', 'N/A')}, {lead.get('State', 'N/A')}</p>
                <p><strong>Specialties:</strong> {lead.get('Specialties', 'N/A')}</p>
                <p><strong>Qualification Score:</strong> {lead.get('Qualification_Score', 'N/A')}/100</p>
                <p><strong>Certification:</strong> {lead.get('Certification_Type', 'N/A')}</p>
                <p><strong>Revenue Estimate:</strong> {lead.get('Revenue_Estimate', 'N/A')}</p>
                <p><strong>Response Sentiment:</strong> {lead.get('Response_Sentiment', 'N/A')}</p>
                <p><strong>Next Action:</strong> {lead.get('Next_Action_Required', 'Contact immediately')}</p>
                <p><strong>Contact:</strong> {lead.get('Primary_Email', 'N/A')} | {lead.get('Phone', 'N/A')}</p>
            </div>
            """

        html += '</div>'
        return html

    def _format_warm_leads_section(self, warm_leads: List[Dict]) -> str:
        """Format warm leads section"""

        if not warm_leads:
            return ""

        html = '<div class="section"><h2>📋 WARM LEADS (Schedule Follow-Up)</h2>'

        for i, lead in enumerate(warm_leads, 1):
            html += f"""
            <div class="warm-lead">
                <h3>WARM LEAD #{i}: {lead.get('Company_Name', 'N/A')}</h3>
                <p><strong>Location:</strong> {lead.get('City', 'N/A')}, {lead.get('State', 'N/A')}</p>
                <p><strong>Specialties:</strong> {lead.get('Specialties', 'N/A')}</p>
                <p><strong>Response Sentiment:</strong> {lead.get('Response_Sentiment', 'N/A')}</p>
                <p><strong>Next Action:</strong> {lead.get('Next_Action_Required', 'Follow up in 1 week')}</p>
                <p><strong>Contact:</strong> {lead.get('Primary_Email', 'N/A')}</p>
            </div>
            """

        html += '</div>'
        return html

    def _format_questions_section(self, questions: List[Dict]) -> str:
        """Format questions section"""

        if not questions:
            return ""

        html = '<div class="section"><h2>❓ QUESTIONS (Need Response)</h2>'

        for i, lead in enumerate(questions, 1):
            html += f"""
            <div class="question">
                <h3>{lead.get('Company_Name', 'N/A')}</h3>
                <p><strong>Response:</strong> {lead.get('Response_Sentiment', 'Question received')}</p>
                <p><strong>Next Action:</strong> Respond within 24 hours</p>
                <p><strong>Contact:</strong> {lead.get('Primary_Email', 'N/A')}</p>
            </div>
            """

        html += '</div>'
        return html

    def _format_tier_distribution(self, metrics: Dict) -> str:
        """Format tier distribution section"""

        html = f"""
        <div class="section">
            <h2>📈 Contractor Tier Distribution</h2>
            <table>
                <tr>
                    <th>Tier</th>
                    <th>Count</th>
                    <th>Description</th>
                </tr>
                <tr>
                    <td><strong>Tier 1</strong></td>
                    <td>{metrics['tier_1_count']}</td>
                    <td>Hot prospects (70-100 score)</td>
                </tr>
                <tr>
                    <td><strong>Tier 2</strong></td>
                    <td>{metrics['tier_2_count']}</td>
                    <td>Warm prospects (50-69 score)</td>
                </tr>
                <tr>
                    <td><strong>Tier 3</strong></td>
                    <td>{metrics['tier_3_count']}</td>
                    <td>Nurture prospects (30-49 score)</td>
                </tr>
            </table>
        </div>
        """

        return html

    def _format_upcoming_actions(self, upcoming: Dict) -> str:
        """Format upcoming actions section"""

        emails_tomorrow = upcoming['emails_due_tomorrow']

        html = f"""
        <div class="section">
            <h2>📅 Upcoming Actions (Next 24 Hours)</h2>
            <p><strong>Scheduled Emails Tomorrow:</strong> {len(emails_tomorrow)}</p>
        """

        if emails_tomorrow:
            html += '<ul>'
            for email in emails_tomorrow:
                html += f"<li>{email['contractor']} - Email {email['email_number']} at {email['due_time']}</li>"
            html += '</ul>'
        else:
            html += '<p><em>No emails scheduled for tomorrow</em></p>'

        html += '</div>'

        return html

    def send_report_to_team(self, report_html: str):
        """Email report to KOG team"""

        # For POC, we'll save to file instead of sending
        # In production, this would use Gmail MCP to send email

        report_filename = f"KOG_Daily_Report_{self.report_date.strftime('%Y-%m-%d')}.html"
        report_path = Path(__file__).parent / "reports" / report_filename

        with open(report_path, 'w') as f:
            f.write(report_html)

        print(f"✅ Report saved to: {report_path}")
        print(f"📧 In production, this would be emailed to KOG team")


def main():
    """Main execution"""

    print("=" * 80)
    print(f"KOG BONDS DAILY REPORT GENERATOR - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    generator = DailyReportGenerator()

    # Generate report
    report_html = generator.generate_report()

    # Save/send report
    generator.send_report_to_team(report_html)

    print("\n" + "=" * 80)
    print("✅ Daily report generation complete!")
    print("=" * 80)


if __name__ == '__main__':
    main()
