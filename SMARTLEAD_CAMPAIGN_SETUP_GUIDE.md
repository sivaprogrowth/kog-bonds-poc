# Smartlead Campaign Setup Guide - KOG Bonds

**Campaign Name:** KOG Bonds - NY Contractors Drip Campaign
**Purpose:** 4-sequence drip email automation for construction contractor outreach
**Date:** February 2026

---

## 📋 Quick Setup (15 minutes)

### Step 1: Create Campaign in Smartlead

1. **Go to Smartlead:** https://app.smartlead.ai

2. **Create New Campaign:**
   - Click "Create Campaign" or "New Campaign"
   - Campaign Name: `KOG Bonds - NY Contractors Drip Campaign`

3. **Campaign Settings:**
   - **Max New Leads Per Day:** 10 (start conservative, can increase later)
   - **Time Zone:** America/New_York (EST)
   - **Sending Hours:** 8:00 AM - 5:00 PM
   - **Sending Days:** Monday - Friday (weekdays only)
   - **Track Opens:** ✅ Enabled
   - **Track Clicks:** ✅ Enabled

4. **Save Campaign** and note the Campaign ID from the URL
   - URL will look like: `https://app.smartlead.ai/campaign/XXXXX`
   - Campaign ID is the number at the end (e.g., `XXXXX`)

---

### Step 2: Configure Email Sequences

Add 4 email sequences to your campaign. Each email has personalization variables that will be filled when sending.

---

#### **Email 1: Problem Identification (Day 0)**

**Delay:** 0 days (send immediately)

**Subject Line Options** (choose one or add all as variants):
```
{{certification_type}} contractor missing $2M+ projects?
```
OR
```
Bonding deadline killed your last big bid?
```
OR
```
{{Company_Name}} - bonding bottleneck?
```

**Email Body:**
```
Hi {{decision_maker_name}},

Random question - have you had to pass on larger government contracts because you couldn't get bonded in time?

I work with {{certification_type}} contractors in {{location}} who run into the same wall: they're qualified for {{project_value_range}} projects, but their current surety either moves too slow or won't increase their capacity.

Here's what usually happens:

A $2.3M VA facility contract comes up. You're the perfect fit - {{certification_description}}, local presence, proven track record in {{specialties}}. But you can't get the performance bond approved before the deadline. Contract goes to a larger, non-{{certification_type}} firm.

It's not a capability problem. It's a bonding bottleneck.

If this sounds familiar, I'll send you something useful tomorrow.

{{sender_name}}
KOG Bonds
```

**Personalization Variables:**
- `{{decision_maker_name}}` - Contractor's first name or "there"
- `{{certification_type}}` - SDVOB, MBE, WBE, etc.
- `{{location}}` - City, State
- `{{project_value_range}}` - Based on tier ($500K-$2M, etc.)
- `{{certification_description}}` - Full certification explanation
- `{{specialties}}` - Contractor's specialty (highway, electrical, etc.)
- `{{Company_Name}}` - Company name
- `{{sender_name}}` - Your name

---

#### **Email 2: Solution (Day 3)**

**Delay:** 3 days after Email 1

**Subject Line:**
```
Re: {{Company_Name}} - bonding bottleneck?
```

**Email Body:**
```
Hi {{decision_maker_name}},

Yesterday I mentioned the bonding bottleneck many {{certification_type}} contractors face.

Here's how KOG Bonds is different:

**1. We understand {{certification_type}} value**
Most sureties see {{certification_description}} as a checkbox. We see it as proof of discipline, reliability, and execution - exactly what bonding is about. Your {{certification_asset}} works FOR you, not against you.

**2. We move fast**
Standard bonding: 6-8 weeks, maybe longer. Our process: 7-14 days for most {{certification_type}} contractors. Because we've done this 40+ times, we know what underwriters need upfront.

**3. Lower collateral requirements**
Typical surety wants 15-20% collateral. We've gotten {{certification_type}} contractors approved at 5-10% because we make the case based on your track record, not just your balance sheet.

Result: {{Company_Name}} could bid on projects you're currently passing on.

Want to see if this applies to your situation? I'll send a real example tomorrow.

{{sender_name}}
KOG Bonds
{{phone_number}}
```

**Additional Variables:**
- `{{certification_asset}}` - What their certification proves
- `{{phone_number}}` - Your contact number

---

#### **Email 3: Case Study (Day 7)**

**Delay:** 7 days after Email 1 (4 days after Email 2)

**Subject Line Options:**
```
{{certification_type}} contractor: $300K → $2.1M in 18 months
```
OR
```
Real example (bonding)
```
OR
```
Case study: {{similar_specialty}}
```

**Email Body:**
```
Hi {{decision_maker_name}},

Promised example:

**{{case_study_location}} {{certification_type}} {{case_study_specialty}} Contractor (similar to {{Company_Name}})**

**Before KOG Bonds:**
- Revenue: ~{{case_study_before_revenue}}/year
- Bonding capacity: {{case_study_before_capacity}} max
- Collateral required: 15% ({{case_study_before_collateral}} tied up)
- Typical bond approval: 45-60 days
- Projects lost to timing: 2-3 per year

**After KOG Bonds ({{case_study_timeframe}}):**
- Revenue: {{case_study_after_revenue}}/year
- Bonding capacity: {{case_study_after_capacity}} aggregate
- Collateral required: 8% ({{case_study_after_collateral}} vs {{case_study_old_collateral}} at old rate)
- Bond approval: 10-14 days average
- Projects won: {{case_study_projects}}

**The difference:** They could finally bid on the projects they were qualified for. And because bonds came through faster, they didn't miss deadlines.

Not saying {{Company_Name}} will see identical results - every contractor is different. But if you're qualified for larger {{specialties}} projects and bonding is the constraint, we should talk.

15-minute call this week?

{{sender_name}}
KOG Bonds
{{calendly_link}}
{{phone_number}}
```

**Case Study Variables:**
- `{{similar_specialty}}` - Matched specialty
- `{{case_study_location}}` - Phoenix, Dallas, Atlanta, etc.
- `{{case_study_specialty}}` - Electrical, Structural, General, etc.
- `{{case_study_before_revenue}}` - Starting revenue
- `{{case_study_after_revenue}}` - Ending revenue
- `{{case_study_timeframe}}` - 18 months, 24 months, etc.
- `{{case_study_projects}}` - Specific projects won
- `{{calendly_link}}` - Your scheduling link

**Case Study Examples** (use one that matches contractor specialty):

- **Electrical:** Phoenix contractor, $300K → $2.1M in 18 months
- **Structural Steel:** Dallas contractor, $450K → $2.8M in 24 months
- **General Contracting:** Atlanta contractor, $600K → $3.5M in 18 months
- **Highway Construction:** Orlando contractor, $800K → $4.2M in 20 months
- **Construction Services:** Boston contractor, $500K → $2.5M in 22 months

---

#### **Email 4: Meeting Booking (Day 14)**

**Delay:** 14 days after Email 1 (7 days after Email 3)

**Subject Line Options:**
```
Last note (bonding capacity)
```
OR
```
Quick question about {{Company_Name}}
```
OR
```
Still interested?
```

**Email Body:**
```
Hi {{decision_maker_name}},

Last few emails I covered:
1. The bonding bottleneck {{certification_type}} contractors face
2. How KOG Bonds handles it differently (faster, lower collateral, {{certification_type}}-focused)
3. Real example: {{case_study_summary}}

If {{Company_Name}} is:
- Qualified for larger government contracts but bonding is the limiting factor
- Frustrated with slow approval timelines
- Tired of excessive collateral requirements

...then a 15-minute call makes sense.

I'll show you:
- What bonding capacity you could likely qualify for (based on your current financials)
- Timeline to get approved
- Collateral requirements

No pressure - if bonding isn't a constraint for you right now, no worries. But if it is, this call could be worth {{potential_value}} in new project opportunities this year.

{{calendly_link}}

Or reply with a good time and I'll send an invite.

{{sender_name}}
KOG Bonds
{{phone_number}}
{{email}}
```

**Additional Variables:**
- `{{case_study_summary}}` - One-line summary of case study
- `{{potential_value}}` - $200K-$500K (based on tier)
- `{{email}}` - Your email address

---

### Step 3: Update .env File

After creating the campaign, update your `.env` file with the new campaign ID:

```bash
cd /Users/sivam1mac/Projects/kog-bonds-poc

# Edit .env file
nano .env

# Update this line:
SMARTLEAD_CAMPAIGN_ID=YOUR_NEW_CAMPAIGN_ID

# Save and exit (Ctrl+X, Y, Enter)
```

---

### Step 4: Test the Integration

```bash
# Test Smartlead API with new campaign ID
python3 << 'EOF'
import os
import requests

# Load .env
with open('.env') as f:
    for line in f:
        if '=' in line and not line.startswith('#'):
            key, value = line.strip().split('=', 1)
            os.environ[key] = value

api_key = os.getenv('SMARTLEAD_API_KEY')
campaign_id = os.getenv('SMARTLEAD_CAMPAIGN_ID')

print(f"Testing Campaign ID: {campaign_id}")

response = requests.get(
    f"https://server.smartlead.ai/api/v1/campaigns/{campaign_id}",
    params={"api_key": api_key},
    timeout=5
)

if response.status_code == 200:
    print(f"✅ Campaign found: {response.json().get('name', 'N/A')}")
else:
    print(f"❌ Campaign not found (Status: {response.status_code})")
EOF
```

---

### Step 5: Send Test Email

```bash
# Send test email to yourself
python3 << 'EOF'
from drip_campaign_agent import DripCampaignAgent

agent = DripCampaignAgent()

test_contractor = {
    'Company_Name': 'Demo Construction LLC',
    'Primary_Email': 'siva@progrowth.services',
    'Qualification_Score': 85,
    'Specialties': 'Bridge Construction',
    'Tier_Classification': 'Tier 1',
    'row_number': 999,
    'State': 'NY',
    'City': 'New York',
    'Contact_First_Name': 'Test',
    'Contact_Last_Name': 'User',
    'Certification_Type': 'SDVOB',
    'Decision_Maker_Names': 'Test User'
}

result = agent.send_sequence_email(test_contractor, sequence_num=1)

print(f"\n{'='*60}")
print(f"Email Sent: {result['email_sent']}")
print(f"Company: {result['contractor']}")
print(f"Next Email Due: {result['next_email_due']}")
print(f"{'='*60}")
EOF
```

---

## 📊 Personalization Variable Reference

These variables are automatically filled by the `drip_campaign_agent.py` script:

| Variable | Example | Source |
|----------|---------|--------|
| `{{Company_Name}}` | "ABC Construction LLC" | Google Sheet |
| `{{decision_maker_name}}` | "John" or "there" | Google Sheet or fallback |
| `{{certification_type}}` | "SDVOB" | Google Sheet |
| `{{certification_description}}` | "Service-Disabled Veteran-Owned Business" | Templates |
| `{{certification_asset}}` | "veteran-owned status" | Templates |
| `{{location}}` | "New York, NY" | Google Sheet |
| `{{specialties}}` | "Bridge Construction" | Google Sheet |
| `{{project_value_range}}` | "$500K-$2M" | Calculated from tier |
| `{{potential_value}}` | "$200K-$500K" | Calculated from tier |
| `{{sender_name}}` | Your name | Templates |
| `{{phone_number}}` | Your phone | Templates |
| `{{email}}` | Your email | Templates |
| `{{calendly_link}}` | Your Calendly URL | Templates |

---

## 🎯 Campaign Performance Targets

**Week 1-2 (Testing Phase):**
- Send to 10 contractors
- Monitor deliverability (target: >95%)
- Track open rates (target: 15-25%)
- Adjust subject lines based on performance

**Week 3-4 (Scaling Phase):**
- Increase to 20 contractors/day
- Monitor response rate (target: 3-5%)
- A/B test email variations
- Track which tiers respond best

**Month 2+:**
- Scale to 50 contractors/day
- Optimize based on data
- Add more case studies
- Refine personalization

---

## 🔧 Troubleshooting

### Issue: Campaign ID not working

**Fix:**
1. Verify campaign ID in Smartlead URL
2. Check .env file has correct ID
3. Restart terminal/reload .env

### Issue: Emails not sending

**Check:**
1. Campaign status is "Active" in Smartlead
2. Sending hours are correct
3. Max leads/day limit not reached
4. Email sequences are configured

### Issue: Low open rates (<10%)

**Optimize:**
1. Test different subject lines
2. Verify sender email reputation
3. Check spam folder placement
4. Adjust sending times

---

## 📞 Support

- **Smartlead Support:** https://smartlead.ai/support
- **Smartlead API Docs:** https://server.smartlead.ai/docs
- **Campaign Dashboard:** https://app.smartlead.ai/campaign/YOUR_CAMPAIGN_ID

---

**Setup Complete! ✅**

Next steps:
1. Create campaign in Smartlead ✅
2. Configure 4 email sequences ✅
3. Update .env with campaign ID ✅
4. Test integration ✅
5. Send first emails ✅
