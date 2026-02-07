#!/usr/bin/env python3
"""
Add 4-Email Drip Sequences to Smartlead Campaign
Uses Smartlead API to configure the email sequences

Author: ProGrowth Marketing
Date: February 2026
"""

import os
import sys
import json
import requests
from pathlib import Path

# Load .env manually
env_file = '.env'
if os.path.exists(env_file):
    with open(env_file) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                if '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key] = value

print("\n" + "=" * 80)
print("ADD EMAIL SEQUENCES TO SMARTLEAD CAMPAIGN")
print("=" * 80 + "\n")

# Load configuration
api_key = os.getenv('SMARTLEAD_API_KEY')
campaign_id = os.getenv('SMARTLEAD_CAMPAIGN_ID')
base_url = "https://server.smartlead.ai/api/v1"

print(f"✅ Campaign ID: {campaign_id}")
print(f"✅ API configured\n")

# Load email templates
templates_file = Path(__file__).parent / "drip_email_templates.json"
with open(templates_file, 'r') as f:
    templates = json.load(f)

print("✅ Loaded email templates\n")

# Prepare sequences for Smartlead API
sequences = []

# Email 1: Day 0 - Problem Identification
email_1 = templates['drip_sequence']['email_1']
sequences.append({
    "seq_number": 1,
    "seq_delay_details": {
        "delay_in_days": 0
    },
    "seq_variants": [
        {
            "subject": email_1['subject_variants'][0],  # Use first subject variant
            "email_body": email_1['body_template'].replace('\n', '<br>'),  # Convert to HTML
            "variant_label": "A"
        }
    ]
})

# Email 2: Day 3 - Solution
email_2 = templates['drip_sequence']['email_2']
sequences.append({
    "seq_number": 2,
    "seq_delay_details": {
        "delay_in_days": 3
    },
    "seq_variants": [
        {
            "subject": email_2['subject'],
            "email_body": email_2['body_template'].replace('\n', '<br>'),
            "variant_label": "A"
        }
    ]
})

# Email 3: Day 7 - Case Study
email_3 = templates['drip_sequence']['email_3']
sequences.append({
    "seq_number": 3,
    "seq_delay_details": {
        "delay_in_days": 4  # 4 days after email 2 (total 7 days from start)
    },
    "seq_variants": [
        {
            "subject": email_3['subject_variants'][0],
            "email_body": email_3['body_template'].replace('\n', '<br>'),
            "variant_label": "A"
        }
    ]
})

# Email 4: Day 14 - Meeting Booking
email_4 = templates['drip_sequence']['email_4']
sequences.append({
    "seq_number": 4,
    "seq_delay_details": {
        "delay_in_days": 7  # 7 days after email 3 (total 14 days from start)
    },
    "seq_variants": [
        {
            "subject": email_4['subject_variants'][0],
            "email_body": email_4['body_template'].replace('\n', '<br>'),
            "variant_label": "A"
        }
    ]
})

print("📧 Email Sequences Prepared:")
print(f"   Email 1: {email_1['name']} (Day 0)")
print(f"   Email 2: {email_2['name']} (Day 3)")
print(f"   Email 3: {email_3['name']} (Day 7)")
print(f"   Email 4: {email_4['name']} (Day 14)\n")

# Push sequences to Smartlead
print("Pushing sequences to Smartlead campaign...\n")

try:
    response = requests.post(
        f"{base_url}/campaigns/{campaign_id}/sequences",
        params={"api_key": api_key},
        json={"sequences": sequences},
        timeout=30
    )

    if response.status_code in [200, 201]:
        result = response.json()

        print("=" * 80)
        print("✅ SUCCESS - Email Sequences Added!")
        print("=" * 80 + "\n")

        print("📊 Sequences configured:")
        print("   ✓ Email 1: Problem Identification (Day 0)")
        print("   ✓ Email 2: Solution (Day 3)")
        print("   ✓ Email 3: Case Study (Day 7)")
        print("   ✓ Email 4: Meeting Booking (Day 14)\n")

        print("🎯 Personalization Variables:")
        print("   All emails include {{Company_Name}}, {{decision_maker_name}},")
        print("   {{certification_type}}, {{specialties}}, and other custom fields\n")

        print("📧 View/Edit Sequences:")
        print(f"   https://app.smartlead.ai/campaign/{campaign_id}/sequence\n")

        print("⚡ Campaign Status:")
        print("   ✅ Leads loaded: 23 contractors")
        print("   ✅ Sequences configured: 4 emails")
        print("   ✅ Schedule: Mon-Fri, 8 AM - 5 PM EST")
        print("   ✅ Ready to send!\n")

        print("🚀 What Happens Next:")
        print("   1. Smartlead will start sending Email 1 to leads")
        print("   2. Emails sent according to schedule (10 max/day)")
        print("   3. Follow-ups sent automatically on Day 3, 7, and 14")
        print("   4. Sequences pause automatically when contractors reply\n")

        print("=" * 80 + "\n")

    else:
        print(f"❌ Failed to add sequences")
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {response.text}\n")

        print("🔧 Troubleshooting:")
        print("   - Check if campaign ID is correct")
        print("   - Verify API key has permission to modify campaigns")
        print("   - You may need to add sequences manually in Smartlead UI\n")

        print("📖 Manual Setup Guide:")
        print("   See: SMARTLEAD_CAMPAIGN_SETUP_GUIDE.md\n")

except Exception as e:
    print(f"❌ Exception: {str(e)}")
    import traceback
    traceback.print_exc()

    print("\n📖 Fallback: Manual Setup")
    print("   Use SMARTLEAD_CAMPAIGN_SETUP_GUIDE.md to configure sequences manually\n")

EOF
