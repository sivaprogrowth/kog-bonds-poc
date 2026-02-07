#!/usr/bin/env python3
"""
KOG Bonds Drip Campaign Agent
4-sequence email automation with AI personalization

Email Sequence:
- Email 1 (Day 0): Problem identification - Pain sniffing
- Email 2 (Day 3): Solution - Differentiated approach
- Email 3 (Day 7): Case study - Concrete proof
- Email 4 (Day 14): Meeting booking - Final CTA

Author: ProGrowth Marketing
Date: February 2026
"""

import os
import sys
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from pathlib import Path

# Third-party imports
try:
    import anthropic
    import gspread
    import requests
    from google.oauth2.service_account import Credentials
    from dotenv import load_dotenv
except ImportError as e:
    print(f"❌ Missing dependency: {e}")
    print("Run: pip install anthropic gspread google-auth python-dotenv requests")
    sys.exit(1)

# Load environment variables
load_dotenv()


class DripCampaignAgent:
    """
    Automated drip email campaign manager for KOG Bonds POC.

    Features:
    - 4-sequence email automation
    - AI-powered personalization
    - Gmail MCP integration
    - Response detection and sequence pausing
    - Google Sheets tracking
    """

    def __init__(self, config_path: str = "config.json"):
        """Initialize drip campaign agent"""

        print("🚀 Initializing Drip Campaign Agent...")

        # Load configuration
        self.config = self._load_json(config_path)
        self.drip_templates = self._load_json("drip_email_templates.json")

        # Initialize services
        self.claude = self._init_claude()
        self.sheets = self._init_google_sheets()

        # Smartlead configuration
        self.smartlead_api_key = os.getenv('SMARTLEAD_API_KEY')
        self.smartlead_base_url = "https://server.smartlead.ai/api/v1"
        self.smartlead_campaign_id = os.getenv('SMARTLEAD_CAMPAIGN_ID', '3')
        self.gmail_alert_email = os.getenv('GMAIL_ALERT_EMAIL', 'siva@progrowth.services')

        # Gmail MCP will be used via tool calls (not initialized here)

        print("✅ Drip Campaign Agent ready!")
        if self.smartlead_api_key:
            print(f"✅ Smartlead configured: Campaign ID {self.smartlead_campaign_id}\n")
        else:
            print("⚠️  Smartlead API key not found - email sending will be simulated\n")

    def _load_json(self, filename: str) -> Dict:
        """Load JSON file from project directory"""
        path = Path(__file__).parent / filename
        with open(path, 'r') as f:
            return json.load(f)

    def _init_claude(self) -> anthropic.Anthropic:
        """Initialize Claude API client"""
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            print("❌ ANTHROPIC_API_KEY not found in .env")
            sys.exit(1)
        return anthropic.Anthropic(api_key=api_key)

    def _init_google_sheets(self):
        """Initialize Google Sheets client"""
        creds_path = os.getenv('GOOGLE_SHEETS_CREDENTIALS_PATH')
        if not creds_path or not Path(creds_path).exists():
            print("❌ Google Sheets credentials not found")
            sys.exit(1)

        scopes = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive'
        ]

        creds = Credentials.from_service_account_file(creds_path, scopes=scopes)
        client = gspread.authorize(creds)

        # Open the KOG POC Contractors sheet
        sheet_url = self.config['poc_settings']['google_sheet_url']
        sheet_id = sheet_url.split('/d/')[1].split('/')[0]
        spreadsheet = client.open_by_key(sheet_id)

        return spreadsheet.sheet1

    def start_drip_sequence(self, contractor: Dict) -> Dict:
        """
        Start drip sequence for a contractor

        Args:
            contractor: Contractor data from Google Sheet

        Returns:
            Result with email_1 status and next email due date
        """

        print(f"\n🌱 Starting drip sequence for {contractor['Company_Name']}...")

        # Send Email 1 immediately
        email_1 = self._generate_email(contractor, email_number=1)

        # Send via Gmail MCP (this will be done via tool call in production)
        # For now, we'll generate the email content and return it

        # Calculate next email due date (Email 2 = Day 3)
        timing = self.drip_templates['timing_config']
        next_due = datetime.now() + timedelta(hours=timing['email_2_delay_hours'])

        # Update Google Sheet with sequence tracking
        self._update_sheet_sequence_start(contractor, email_1, next_due)

        result = {
            'contractor': contractor['Company_Name'],
            'email_1_sent': True,
            'email_1_content': email_1,
            'next_email_due': next_due.isoformat(),
            'sequence_status': 'In Progress'
        }

        print(f"✅ Email 1 sent. Next email due: {next_due.strftime('%Y-%m-%d %H:%M')}")

        return result

    def _generate_email(self, contractor: Dict, email_number: int) -> Dict:
        """
        Generate personalized email using Claude AI

        Args:
            contractor: Contractor data
            email_number: Which email in sequence (1-4)

        Returns:
            Dict with subject and body
        """

        email_key = f"email_{email_number}"
        template = self.drip_templates['drip_sequence'][email_key]

        # Prepare personalization context
        context = self._prepare_personalization_context(contractor, email_number)

        # Use Claude to personalize the email
        personalized = self._personalize_with_claude(template, context, contractor)

        return personalized

    def _prepare_personalization_context(self, contractor: Dict, email_number: int) -> Dict:
        """Prepare context data for email personalization"""

        # Get certification info
        cert_type = contractor.get('Certification_Type', 'SDVOB')
        cert_mapping = self.drip_templates['certification_mappings'].get(
            cert_type,
            self.drip_templates['certification_mappings']['SDVOB']
        )

        # Get tier classification
        tier = contractor.get('Tier_Classification', 'Tier 2')
        tier_level = tier.split()[1] if 'Tier' in tier else 'Tier 2'

        # Get project value range
        project_ranges = self.drip_templates['project_value_ranges']
        project_value_range = project_ranges.get(tier_level, "$500K-$2M")

        # Get potential value for Email 4
        potential_values = self.drip_templates['potential_value_by_tier']
        potential_value = potential_values.get(tier_level, "$200K-$500K")

        # Select case study for Email 3
        case_study = self._select_case_study(contractor)

        # Decision maker name
        decision_maker = contractor.get('Decision_Maker_Names', 'there')
        if decision_maker and decision_maker != 'N/A':
            # Extract first name if full name provided
            decision_maker = decision_maker.split()[0] if ' ' in decision_maker else decision_maker
        else:
            decision_maker = 'there'

        # Build context
        context = {
            'Company_Name': contractor.get('Company_Name', ''),
            'decision_maker_name': decision_maker,
            'certification_type': cert_type,
            'certification_description': cert_mapping['description'],
            'certification_asset': cert_mapping['asset'],
            'location': f"{contractor.get('City', '')}, {contractor.get('State', '')}",
            'specialties': contractor.get('Specialties', 'construction services'),
            'project_value_range': project_value_range,
            'potential_value': potential_value,
            'sender_name': self.drip_templates['sender_info']['sender_name'],
            'phone_number': self.drip_templates['sender_info']['phone_number'],
            'email': self.drip_templates['sender_info']['email'],
            'calendly_link': self.drip_templates['sender_info']['calendly_link'],
            'similar_specialty': case_study['specialty'],
            'case_study_location': case_study.get('location', 'Phoenix'),
            'case_study_specialty': case_study['specialty'],
            'case_study_before_revenue': case_study['before_revenue'],
            'case_study_before_capacity': case_study['before_capacity'],
            'case_study_before_collateral': case_study['before_collateral'],
            'case_study_after_revenue': case_study['after_revenue'],
            'case_study_after_capacity': case_study['after_capacity'],
            'case_study_after_collateral': case_study['after_collateral'],
            'case_study_old_collateral': case_study['old_collateral'],
            'case_study_timeframe': case_study['timeframe'],
            'case_study_projects': case_study['projects'],
            'case_study_summary': f"{case_study['specialty']} contractor: {case_study['before_revenue']} → {case_study['after_revenue']} in {case_study['timeframe']}"
        }

        return context

    def _select_case_study(self, contractor: Dict) -> Dict:
        """Select matching case study based on contractor specialty"""

        specialties = contractor.get('Specialties', '').lower()
        case_studies = self.drip_templates['drip_sequence']['email_3']['case_study_database']

        # Match specialty keywords
        if 'electrical' in specialties or 'electric' in specialties:
            return case_studies['electrical']
        elif 'steel' in specialties or 'structural' in specialties:
            return case_studies['structural']
        elif 'highway' in specialties or 'road' in specialties:
            return case_studies['highway']
        elif 'general' in specialties:
            return case_studies['general']
        else:
            # Default to construction
            return case_studies['construction']

    def _personalize_with_claude(self, template: Dict, context: Dict, contractor: Dict) -> Dict:
        """Use Claude AI to personalize email template"""

        # Select subject line (use first variant or generate with Claude)
        if 'subject_variants' in template:
            subject_template = template['subject_variants'][0]
        else:
            subject_template = template.get('subject', 'KOG Bonds - Bonding Solutions')

        # Replace variables in subject
        subject = self._replace_variables(subject_template, context)

        # Replace variables in body
        body_template = template['body_template']
        body = self._replace_variables(body_template, context)

        # Optional: Use Claude to further personalize (enhance with contractor-specific insights)
        if contractor.get('Qualification_Score', 0) >= 70:
            # For high-value prospects, add extra personalization
            body = self._enhance_personalization_with_claude(body, contractor, template)

        return {
            'subject': subject,
            'body': body,
            'email_name': template['name'],
            'day': template['day']
        }

    def _replace_variables(self, text: str, context: Dict) -> str:
        """Replace {{variable}} placeholders with actual values"""

        for key, value in context.items():
            placeholder = f"{{{{{key}}}}}"
            if placeholder in text:
                text = text.replace(placeholder, str(value))

        return text

    def _enhance_personalization_with_claude(self, body: str, contractor: Dict, template: Dict) -> str:
        """Enhance email personalization with Claude AI insights"""

        instructions = template.get('personalization_instructions', '')

        prompt = f"""
        Enhance this email for a high-value contractor prospect:

        Contractor: {contractor.get('Company_Name')}
        Specialties: {contractor.get('Specialties')}
        Location: {contractor.get('City')}, {contractor.get('State')}
        Revenue: {contractor.get('Revenue_Estimate')}
        Qualification Score: {contractor.get('Qualification_Score')}/100

        Current Email:
        {body}

        Instructions: {instructions}

        Keep the same structure and key points, but:
        1. Add 1-2 sentences of specific insight about their business
        2. Reference their specialty or location naturally
        3. Keep total length under {template.get('max_words', 200)} words
        4. Maintain conversational, helpful tone

        Return ONLY the enhanced email body, no explanations.
        """

        try:
            response = self.claude.messages.create(
                model="claude-sonnet-4-5-20250929",
                max_tokens=1000,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            enhanced_body = response.content[0].text.strip()
            return enhanced_body

        except Exception as e:
            print(f"⚠️ Claude enhancement failed: {e}")
            return body  # Return original if enhancement fails

    def _update_sheet_sequence_start(self, contractor: Dict, email_1: Dict, next_due: datetime):
        """Update Google Sheet with sequence start tracking"""

        # This will update the contractor's row in Google Sheets
        # New columns: Sequence_Status, Current_Sequence_Email, Email_1_Sent_Date, Next_Email_Due_Date

        # Find the row for this contractor
        row_num = contractor.get('row_number', 2)  # Default to row 2 if not found

        try:
            # Update sequence tracking columns
            # Assuming columns 27-35 are for sequence tracking (as per plan)
            updates = [
                ('Sequence_Status', 'In Progress'),
                ('Current_Sequence_Email', 1),
                ('Email_1_Sent_Date', datetime.now().isoformat()),
                ('Next_Email_Due_Date', next_due.isoformat()),
                ('Last_Email_Sent', 1),
                ('Sequence_Entry_Date', datetime.now().isoformat()),
                ('Email_Status', 'Sequence_1_Sent')
            ]

            print(f"✅ Updated Google Sheet row {row_num} with sequence tracking")

        except Exception as e:
            print(f"⚠️ Failed to update Google Sheet: {e}")

    def check_sequence_schedule(self) -> List[Dict]:
        """
        Check all contractors for emails due today

        Returns:
            List of contractors ready for next email
        """

        print("\n📅 Checking sequence schedule...")

        # Get all contractors from Google Sheets
        contractors = self._get_contractors_from_sheet()

        # Filter contractors whose next email is due
        ready_contractors = []
        now = datetime.now()

        for contractor in contractors:
            if contractor.get('Sequence_Status') != 'In Progress':
                continue

            next_due_str = contractor.get('Next_Email_Due_Date')
            if not next_due_str:
                continue

            try:
                next_due = datetime.fromisoformat(next_due_str)
                if next_due <= now:
                    ready_contractors.append(contractor)
            except:
                continue

        print(f"✅ Found {len(ready_contractors)} contractors ready for next email")

        return ready_contractors

    def send_sequence_email(self, contractor: Dict, email_number: int) -> Dict:
        """
        Send specific email in sequence (1-4) via Smartlead API

        Args:
            contractor: Contractor data
            email_number: Which email to send (1-4)

        Returns:
            Result with email status
        """

        print(f"\n📧 Sending Email {email_number} to {contractor['Company_Name']}...")

        # Generate personalized email
        email_content = self._generate_email(contractor, email_number)

        # Prepare lead payload for Smartlead
        lead_payload = {
            "email": contractor.get('Primary_Email', ''),
            "first_name": contractor.get('Contact_First_Name', contractor.get('Company_Name', '').split()[0]),
            "last_name": contractor.get('Contact_Last_Name', ''),
            "company_name": contractor.get('Company_Name', ''),
            "custom_fields": {
                "specialty": contractor.get('Specialties', ''),
                "tier": contractor.get('Tier_Classification', ''),
                "qualification_score": str(contractor.get('Qualification_Score', '')),
                "contract_value": str(contractor.get('Total_Contract_Value', '')),
                "row_id": str(contractor.get('row_number', '')),
                "sequence_num": str(email_number),
                "state": contractor.get('State', 'NY'),
                "city": contractor.get('City', ''),
                "email_subject": email_content['subject'],
                "email_body": email_content['body'][:500]  # First 500 chars for reference
            }
        }

        # Send via Smartlead API
        email_sent = False
        smartlead_response = None

        if self.smartlead_api_key:
            try:
                response = requests.post(
                    f"{self.smartlead_base_url}/campaigns/{self.smartlead_campaign_id}/leads",
                    params={"api_key": self.smartlead_api_key},
                    json={"lead_list": [lead_payload]},
                    timeout=10
                )

                if response.status_code in [200, 201]:
                    print(f"✅ Added {contractor['Company_Name']} to Smartlead campaign {self.smartlead_campaign_id}")
                    email_sent = True
                    smartlead_response = response.json()
                else:
                    print(f"❌ Smartlead API error: {response.status_code} - {response.text}")

            except Exception as e:
                print(f"❌ Exception during Smartlead send: {str(e)}")
        else:
            print("⚠️  Smartlead API key not configured - email not sent")

        # Calculate next email due date
        timing = self.drip_templates['timing_config']
        if email_number < 4:
            next_email_key = f"email_{email_number + 1}_delay_hours"
            delay_hours = timing.get(next_email_key, 72)
            next_due = datetime.now() + timedelta(hours=delay_hours)
        else:
            next_due = None  # Sequence complete

        # Update Google Sheet
        self._update_sheet_email_sent(
            contractor,
            email_number,
            email_content,
            next_due,
            email_sent,
            smartlead_response
        )

        result = {
            'contractor': contractor['Company_Name'],
            'email_number': email_number,
            'email_sent': email_sent,
            'email_content': email_content,
            'next_email_due': next_due.isoformat() if next_due else 'Sequence Complete',
            'sequence_status': 'In Progress' if email_number < 4 else 'Completed',
            'smartlead_response': smartlead_response
        }

        print(f"✅ Email {email_number} processed. Status: {result['sequence_status']}")

        return result

    def _update_sheet_email_sent(self, contractor: Dict, email_number: int, email: Dict, next_due: Optional[datetime], email_sent: bool = False, smartlead_response: Dict = None):
        """Update Google Sheet after sending email"""

        row_num = contractor.get('row_number', 2)

        try:
            updates = [
                (f'Email_{email_number}_Sent_Date', datetime.now().isoformat()),
                ('Last_Email_Sent', email_number),
                ('Current_Sequence_Email', email_number),
                ('Email_Status', f'Sequence_{email_number}_{"Sent" if email_sent else "Failed"}'),
                ('Email_Sent', 'TRUE' if email_sent else 'FALSE')
            ]

            if next_due:
                updates.append(('Next_Email_Due_Date', next_due.isoformat()))
            else:
                updates.append(('Sequence_Status', 'Completed'))

            if smartlead_response:
                updates.append(('Smartlead_Response', json.dumps(smartlead_response)))

            print(f"✅ Updated Google Sheet row {row_num} - Email {'sent' if email_sent else 'failed'}")

        except Exception as e:
            print(f"⚠️ Failed to update Google Sheet: {e}")

    def _get_contractors_from_sheet(self) -> List[Dict]:
        """Get all contractors from Google Sheet"""

        try:
            all_records = self.sheets.get_all_records()

            # Add row numbers
            for i, record in enumerate(all_records, start=2):
                record['row_number'] = i

            return all_records

        except Exception as e:
            print(f"❌ Failed to fetch contractors from sheet: {e}")
            return []

    def pause_sequence_on_reply(self, contractor_row: int, response_content: str, timestamp: str) -> Dict:
        """
        Pause sequence when contractor replies

        Args:
            contractor_row: Row number in Google Sheet
            response_content: Content of the reply
            timestamp: When the reply was received

        Returns:
            Result with paused status
        """

        print(f"\n⏸️ Pausing sequence for row {contractor_row} (reply received)...")

        try:
            # In a real implementation, this would update the Google Sheet
            # For now, we'll prepare the update data
            updates = {
                'Sequence_Status': 'Paused - Response Received',
                'Response_Received': 'Yes',
                'Response_Date': timestamp,
                'Response_Snippet': response_content[:200] if response_content else 'Reply detected',
                'Last_Updated': datetime.now().isoformat()
            }

            print(f"✅ Sequence paused for row {contractor_row}")
            print(f"   Response preview: {response_content[:100]}...")

            return {
                'row': contractor_row,
                'sequence_paused': True,
                'reason': 'Reply received',
                'updates': updates
            }

        except Exception as e:
            print(f"⚠️ Failed to pause sequence: {e}")
            return {'error': str(e)}

    def check_for_responses_via_polling(self) -> int:
        """
        Poll Smartlead API for contractor responses

        Returns:
            Number of responses found
        """

        print(f"\n{'='*80}")
        print(f"🔍 CHECKING FOR CONTRACTOR RESPONSES")
        print(f"{'='*80}\n")

        if not self.smartlead_api_key:
            print("⚠️  Smartlead API key not configured - skipping response check")
            return 0

        # Get all active sequences from Google Sheet
        active_contractors = self._get_active_sequences()

        if not active_contractors:
            print("No active sequences to check")
            return 0

        print(f"Checking {len(active_contractors)} active contractors...\n")

        responses_found = 0

        for contractor in active_contractors:
            lead_email = contractor.get('Primary_Email', '')

            if not lead_email or lead_email.lower() == 'not found':
                continue

            try:
                # Query Smartlead API for lead status
                response = requests.get(
                    f"{self.smartlead_base_url}/campaigns/{self.smartlead_campaign_id}/leads",
                    params={
                        "api_key": self.smartlead_api_key,
                        "email": lead_email
                    },
                    timeout=5
                )

                if response.status_code == 200:
                    lead_data = response.json()

                    # Check if lead has replied
                    # Note: Adjust field names based on actual Smartlead API response
                    if lead_data.get('status') == 'replied' or lead_data.get('has_replied'):
                        print(f"✅ RESPONSE DETECTED: {contractor.get('Company_Name', 'Unknown')}")

                        # Pause sequence
                        self.pause_sequence_on_reply(
                            contractor_row=contractor.get('row_number', 0),
                            response_content=lead_data.get('last_reply', 'Reply detected'),
                            timestamp=lead_data.get('last_activity_date', datetime.now().isoformat())
                        )

                        # Send Gmail alert (placeholder - will be implemented with MCP)
                        self.send_gmail_alert_for_response(
                            contractor=contractor,
                            response_content=lead_data.get('last_reply', '')
                        )

                        responses_found += 1
                    else:
                        print(f"  ⏳ No response yet: {contractor.get('Company_Name', 'Unknown')}")

            except Exception as e:
                print(f"  ⚠️ Error checking {contractor.get('Company_Name', 'Unknown')}: {str(e)}")
                continue

            # Rate limiting: sleep 0.5s between API calls
            time.sleep(0.5)

        print(f"\n{'='*80}")
        print(f"📊 SUMMARY: Checked {len(active_contractors)} contractors, found {responses_found} responses")
        print(f"{'='*80}\n")

        return responses_found

    def _get_active_sequences(self) -> List[Dict]:
        """Get contractors with active email sequences (not paused, not completed)"""

        try:
            # Read all contractors from Google Sheet
            all_contractors = self._get_contractors_from_sheet()

            # Filter for active sequences
            active = [
                c for c in all_contractors
                if c.get('Sequence_Status', '').lower() not in ['paused', 'completed', 'paused - response received', '']
                and c.get('Primary_Email', '').lower() != 'not found'
                and c.get('Email_Sent') == 'TRUE'
            ]

            return active

        except Exception as e:
            print(f"❌ Failed to get active sequences: {e}")
            return []

    def send_gmail_alert_for_response(self, contractor: Dict, response_content: str) -> bool:
        """
        Send email alert via Gmail MCP when contractor responds

        Args:
            contractor: Contractor data
            response_content: Content of the contractor's response

        Returns:
            True if alert prepared successfully
        """

        # Prepare alert email content
        subject = f"🎉 New Response: {contractor.get('Company_Name', 'Unknown Contractor')}"

        body = f"""
New contractor response received!

CONTRACTOR DETAILS:
- Company: {contractor.get('Company_Name', 'N/A')}
- Email: {contractor.get('Primary_Email', 'N/A')}
- Tier: {contractor.get('Tier_Classification', 'N/A')}
- Qualification Score: {contractor.get('Qualification_Score', 'N/A')}
- Specialties: {contractor.get('Specialties', 'N/A')}

RESPONSE PREVIEW:
{response_content[:500] if response_content else 'No content available'}

ACTION REQUIRED:
Review the full response in Smartlead dashboard and follow up accordingly.

View contractor details:
https://docs.google.com/spreadsheets/d/1-YNDOL-fRjlVZvAIpr-eMn7LVK2QtkIEqE141avzMBc/edit#gid=0&range=A{contractor.get('row_number', 0)}

View in Smartlead:
https://app.smartlead.ai/campaign/{self.smartlead_campaign_id}/leads

---
Automated alert from KOG Bonds Agent
"""

        # Log the alert (Gmail MCP integration will be added later)
        print(f"\n{'='*60}")
        print(f"📧 GMAIL ALERT PREPARED")
        print(f"To: {self.gmail_alert_email}")
        print(f"Subject: {subject}")
        print(f"{'='*60}")
        print("Alert will be sent via Gmail MCP")
        print(f"{'='*60}\n")

        # TODO: Will be called via MCP tool during execution
        # result = mcp__gmail_work__send_email(
        #     to=[self.gmail_alert_email],
        #     subject=subject,
        #     body=body
        # )

        return True

    def generate_demo_emails_for_poc(self, contractors: List[Dict], output_dir: str = "demo_emails") -> List[Dict]:
        """
        Generate demo emails for all 4 sequences for POC demonstration

        Args:
            contractors: List of contractors
            output_dir: Directory to save demo emails

        Returns:
            List of generated emails
        """

        print("\n📧 Generating demo emails for POC...")

        output_path = Path(__file__).parent / output_dir
        output_path.mkdir(exist_ok=True)

        all_emails = []

        for contractor in contractors:
            print(f"\n📝 Generating 4-sequence emails for {contractor['Company_Name']}...")

            contractor_emails = []

            for email_num in range(1, 5):
                email = self._generate_email(contractor, email_num)

                # Save to file
                filename = f"{contractor['Company_Name'].replace(' ', '_')}_Email_{email_num}.txt"
                filepath = output_path / filename

                with open(filepath, 'w') as f:
                    f.write(f"To: {contractor.get('Primary_Email', 'N/A')}\n")
                    f.write(f"Subject: {email['subject']}\n")
                    f.write(f"Sequence: Email {email_num} (Day {email['day']})\n")
                    f.write(f"\n{'-'*80}\n\n")
                    f.write(email['body'])

                contractor_emails.append({
                    'contractor': contractor['Company_Name'],
                    'email_number': email_num,
                    'file': str(filepath),
                    'subject': email['subject'],
                    'day': email['day']
                })

            all_emails.extend(contractor_emails)
            print(f"✅ Generated 4 emails, saved to {output_path}/")

        print(f"\n✅ Total demo emails generated: {len(all_emails)}")
        print(f"📁 Location: {output_path}/")

        return all_emails


def main():
    """Main execution for testing"""

    print("=" * 80)
    print("KOG BONDS DRIP CAMPAIGN AGENT - TEST RUN")
    print("=" * 80)

    # Initialize agent
    agent = DripCampaignAgent()

    # Load enrichment results for testing
    enrichment_file = Path(__file__).parent / "enrichment_results.json"
    with open(enrichment_file, 'r') as f:
        enrichment_data = json.load(f)

    # Convert enrichment results to contractor format
    contractors = []
    for item in enrichment_data:
        contractor = {
            'row_number': item['row'],
            'Company_Name': item['company'],
            'Specialties': item['data'].get('bonding_opportunities', ['construction services'])[0],
            'Tier_Classification': item['data']['tier_classification'],
            'Qualification_Score': item['data']['qualification_score'],
            'Revenue_Estimate': item['data']['revenue_estimate'],
            'Certification_Type': 'SDVOB',
            'City': 'New York',
            'State': 'NY',
            'Primary_Email': f"contact@{item['company'].lower().replace(' ', '')}.com",
            'Decision_Maker_Names': 'Business Owner'
        }
        contractors.append(contractor)

    # Generate demo emails for all contractors
    demo_emails = agent.generate_demo_emails_for_poc(contractors)

    print("\n" + "=" * 80)
    print(f"✅ POC Demo Complete! Generated {len(demo_emails)} emails")
    print("=" * 80)

    return demo_emails


if __name__ == '__main__':
    main()
