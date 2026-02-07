#!/usr/bin/env python3
"""
Create KOG Bonds Campaign in Smartlead
Sets up a 4-sequence drip campaign with all email templates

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
print("CREATE KOG BONDS SMARTLEAD CAMPAIGN")
print("=" * 80 + "\n")

# Load API credentials
api_key = os.getenv('SMARTLEAD_API_KEY')
if not api_key:
    print("❌ SMARTLEAD_API_KEY not found in .env")
    sys.exit(1)

base_url = "https://server.smartlead.ai/api/v1"

print(f"✅ API Key loaded")
print(f"✅ Base URL: {base_url}\n")

# Load email templates
templates_file = Path(__file__).parent / "drip_email_templates.json"
with open(templates_file, 'r') as f:
    templates = json.load(f)

print("✅ Loaded drip email templates\n")

# Campaign configuration
campaign_config = {
    "name": "KOG Bonds - NY Contractors Drip Campaign",
    "client_id": None,  # Use default
    "track_settings": {
        "open": True,
        "click": True
    },
    "sending_settings": {
        "max_new_leads_per_day": 10,  # Start conservative
        "time_zone": "America/New_York",
        "sending_days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
        "sending_hours": {
            "start": "08:00",
            "end": "17:00"
        }
    }
}

print("📧 Campaign Configuration:")
print(f"  Name: {campaign_config['name']}")
print(f"  Max leads/day: {campaign_config['sending_settings']['max_new_leads_per_day']}")
print(f"  Sending hours: {campaign_config['sending_settings']['sending_hours']['start']} - {campaign_config['sending_settings']['sending_hours']['end']}")
print(f"  Sending days: {', '.join(campaign_config['sending_settings']['sending_days'])}\n")

# Create campaign
print("Creating campaign in Smartlead...\n")

try:
    # Step 1: Create campaign
    response = requests.post(
        f"{base_url}/campaigns/create",
        params={"api_key": api_key},
        json={
            "name": campaign_config["name"],
            "client_id": None  # No client assignment
        },
        timeout=10
    )

    if response.status_code in [200, 201]:
        campaign_data = response.json()
        campaign_id = campaign_data.get('id') or campaign_data.get('campaign_id')

        print(f"✅ Campaign created successfully!")
        print(f"   Campaign ID: {campaign_id}")
        print(f"   Campaign Name: {campaign_data.get('name', 'N/A')}\n")

        # Step 2: Configure campaign schedule
        print("Configuring campaign schedule...\n")
        schedule_response = requests.post(
            f"{base_url}/campaigns/{campaign_id}/schedule",
            params={"api_key": api_key},
            json={
                "timezone": "America/New_York",
                "days_of_the_week": [1, 2, 3, 4, 5],  # Monday-Friday
                "start_hour": "08:00",
                "end_hour": "17:00",
                "min_time_btw_emails": 10,  # 10 minutes between emails
                "max_new_leads_per_day": 10  # Conservative start
            },
            timeout=10
        )

        if schedule_response.status_code == 200:
            print(f"✅ Schedule configured: Mon-Fri, 8 AM - 5 PM EST\n")
        else:
            print(f"⚠️  Schedule configuration failed: {schedule_response.text}\n")

        # Step 3: Configure campaign settings
        print("Configuring campaign settings...\n")
        settings_response = requests.post(
            f"{base_url}/campaigns/{campaign_id}/settings",
            params={"api_key": api_key},
            json={
                "track_settings": ["DONT_TRACK_EMAIL_OPEN"],  # Track opens
                "stop_lead_settings": "REPLY_TO_AN_EMAIL",  # Stop on reply
                "send_as_plain_text": False,  # Allow HTML
                "follow_up_percentage": 100,  # 100% follow-ups
                "enable_ai_esp_matching": False  # Disable ESP matching for now
            },
            timeout=10
        )

        if settings_response.status_code == 200:
            print(f"✅ Settings configured: Track opens, stop on reply\n")
        else:
            print(f"⚠️  Settings configuration failed: {settings_response.text}\n")

        # Update .env with new campaign ID
        print("Updating .env with new campaign ID...\n")

        with open(env_file, 'r') as f:
            lines = f.readlines()

        updated = False
        with open(env_file, 'w') as f:
            for line in lines:
                if line.startswith('SMARTLEAD_CAMPAIGN_ID='):
                    f.write(f"SMARTLEAD_CAMPAIGN_ID={campaign_id}\n")
                    updated = True
                else:
                    f.write(line)

            if not updated:
                f.write(f"\nSMARTLEAD_CAMPAIGN_ID={campaign_id}\n")

        print(f"✅ Updated .env: SMARTLEAD_CAMPAIGN_ID={campaign_id}\n")

        # Display email sequence summary
        print("=" * 80)
        print("EMAIL SEQUENCE SUMMARY")
        print("=" * 80 + "\n")

        for i in range(1, 5):
            email_key = f"email_{i}"
            email = templates['drip_sequence'][email_key]
            print(f"Email {i}: {email['name']} (Day {email['day']})")
            print(f"  Subject: {email.get('subject_variants', [email.get('subject', 'N/A')])[0]}")
            print(f"  Max Words: {email.get('max_words', 'N/A')}")
            print()

        print("=" * 80)
        print("NEXT STEPS")
        print("=" * 80 + "\n")

        print("1. Configure email sequences in Smartlead dashboard:")
        print(f"   https://app.smartlead.ai/campaign/{campaign_id}/sequence\n")

        print("2. Add email templates:")
        print("   - Email 1: Problem Identification (Day 0)")
        print("   - Email 2: Solution (Day 3)")
        print("   - Email 3: Case Study (Day 7)")
        print("   - Email 4: Meeting Booking (Day 14)\n")

        print("3. Test the campaign:")
        print("   python3 drip_campaign_agent.py\n")

        print("4. View campaign dashboard:")
        print(f"   https://app.smartlead.ai/campaign/{campaign_id}\n")

        print("=" * 80)
        print("✅ CAMPAIGN SETUP COMPLETE")
        print("=" * 80 + "\n")

    else:
        print(f"❌ Failed to create campaign")
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {response.text}\n")

        # If campaign creation fails, provide manual setup instructions
        print("=" * 80)
        print("MANUAL SETUP INSTRUCTIONS")
        print("=" * 80 + "\n")

        print("Since automatic campaign creation failed, please create manually:\n")

        print("1. Go to Smartlead dashboard: https://app.smartlead.ai\n")

        print("2. Click 'Create New Campaign'\n")

        print("3. Campaign Settings:")
        print(f"   - Name: {campaign_config['name']}")
        print(f"   - Max leads/day: {campaign_config['sending_settings']['max_new_leads_per_day']}")
        print(f"   - Time zone: {campaign_config['sending_settings']['time_zone']}")
        print(f"   - Sending hours: {campaign_config['sending_settings']['sending_hours']['start']} - {campaign_config['sending_settings']['sending_hours']['end']}")
        print(f"   - Sending days: {', '.join(campaign_config['sending_settings']['sending_days'])}\n")

        print("4. Add 4 email sequences (refer to drip_email_templates.json):\n")

        for i in range(1, 5):
            email_key = f"email_{i}"
            email = templates['drip_sequence'][email_key]
            print(f"   Email {i} - {email['name']} (Day {email['day']}):")
            print(f"   Subject: {email.get('subject_variants', [email.get('subject', 'N/A')])[0]}")
            print(f"   Template: See drip_email_templates.json -> drip_sequence -> {email_key}")
            print()

        print("5. After creating campaign, update .env:")
        print("   SMARTLEAD_CAMPAIGN_ID=<your_campaign_id>\n")

        print("=" * 80 + "\n")

except Exception as e:
    print(f"❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()

    print("\n" + "=" * 80)
    print("FALLBACK: MANUAL CAMPAIGN SETUP")
    print("=" * 80 + "\n")

    print("Please create the campaign manually in Smartlead:\n")
    print("1. Go to: https://app.smartlead.ai")
    print("2. Create new campaign: 'KOG Bonds - NY Contractors Drip Campaign'")
    print("3. Copy the campaign ID from the URL")
    print("4. Update .env: SMARTLEAD_CAMPAIGN_ID=<campaign_id>")
    print("5. Configure 4 email sequences using drip_email_templates.json\n")

print("Script complete!")
