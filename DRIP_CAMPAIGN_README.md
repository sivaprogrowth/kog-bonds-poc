# KOG Bonds Drip Campaign System

**4-Sequence Email Automation with AI Personalization**

---

## 🎯 Overview

Transform the single-email POC into a sophisticated nurture sequence that follows proven cold email frameworks:

- **Email 1 (Day 0):** Problem identification - Pain sniffing
- **Email 2 (Day 3):** Solution - Differentiated approach
- **Email 3 (Day 7):** Case study - Concrete proof
- **Email 4 (Day 14):** Meeting booking - Final CTA

---

## 📁 New Files Created

### Core System Files

1. **`drip_email_templates.json`** (8.5KB)
   - 4-email sequence templates
   - AI personalization instructions
   - Case study database (5 specialties)
   - Certification type mappings
   - Timing configuration

2. **`drip_campaign_agent.py`** (17KB, ~500 lines)
   - Main drip campaign orchestrator
   - Email generation with Claude AI
   - Google Sheets integration
   - Sequence tracking and management
   - Response detection and pausing

3. **`run_drip_sequence_daily.py`** (2KB)
   - Daily automation script
   - Checks for scheduled emails
   - Sends next email in sequence
   - Logs all activity

4. **`generate_daily_report.py`** (12KB)
   - Daily performance report generator
   - HTML email formatting
   - Metrics calculation
   - Hot lead identification
   - Gmail sending (via MCP in production)

---

## 🚀 Quick Start

### 1. Generate Demo Emails for POC

```bash
cd /Users/sivam1mac/Projects/kog-bonds-poc
python3 drip_campaign_agent.py
```

This will:
- Load enrichment results (5 contractors)
- Generate 20 emails total (4 emails × 5 contractors)
- Save to `demo_emails/` directory
- Show full sequence preview

**Output:**
```
demo_emails/
├── PowerOne_Electrical_Contracting_Inc_Email_1.txt
├── PowerOne_Electrical_Contracting_Inc_Email_2.txt
├── PowerOne_Electrical_Contracting_Inc_Email_3.txt
├── PowerOne_Electrical_Contracting_Inc_Email_4.txt
├── Crossett_Construction_Email_1.txt
... (20 files total)
```

### 2. Test Daily Report Generation

```bash
python3 generate_daily_report.py
```

This will:
- Calculate campaign metrics
- Categorize responses (hot/warm/questions)
- Generate HTML report
- Save to `reports/KOG_Daily_Report_YYYY-MM-DD.html`

### 3. Set Up Daily Automation (Production)

```bash
# Make scripts executable
chmod +x run_drip_sequence_daily.py
chmod +x generate_daily_report.py

# Add to crontab
crontab -e

# Add these lines:
0 8 * * * cd /Users/sivam1mac/Projects/kog-bonds-poc && /usr/bin/python3 generate_daily_report.py >> logs/daily_report.log 2>&1
0 9 * * * cd /Users/sivam1mac/Projects/kog-bonds-poc && /usr/bin/python3 run_drip_sequence_daily.py >> logs/drip_sequence.log 2>&1
```

**Schedule:**
- 8:00 AM: Generate and email daily report
- 9:00 AM: Send scheduled drip sequence emails

---

## 📧 Email Sequence Details

### Email 1: Problem Identification (Day 0)

**Purpose:** Pain sniffing - identify contractors currently feeling the bonding constraint

**Key Elements:**
- Conversational opening question
- Specific scenario they'll recognize
- No pitch, just problem identification
- Promise of value tomorrow
- Under 150 words

**Subject Line Examples:**
- "SDVOB contractor missing $2M+ projects?"
- "Bonding deadline killed your last big bid?"
- "{{Company_Name}} - bonding bottleneck?"

**Personalization:**
- Location (City, State)
- Specialty (electrical, structural steel, etc.)
- Certification type (SDVOB, MWBE)
- Project value range based on tier

---

### Email 2: Solution (Day 3)

**Purpose:** Show how KOG Bonds is different from typical sureties

**Key Elements:**
- 3 clear differentiators (value, speed, collateral)
- Evidence with specific numbers
- Still no hard ask, just building case
- Promise of proof tomorrow
- Under 175 words

**Differentiation:**
1. **Understand certification value** - Not just a checkbox
2. **Move fast** - 7-14 days vs 6-8 weeks
3. **Lower collateral** - 5-10% vs 15-20%

---

### Email 3: Case Study (Day 7)

**Purpose:** Provide concrete proof with before/after numbers

**Key Elements:**
- Before/After structure
- Specific metrics (revenue, capacity, collateral, timeline)
- Actual project wins listed
- Soft CTA: "Should we talk?"
- Under 200 words

**Case Study Database:**
- Electrical Contracting: $300K → $2.1M (18 months)
- Structural Steel: $450K → $2.8M (24 months)
- General Contracting: $600K → $3.5M (18 months)
- Highway Construction: $800K → $4.2M (20 months)
- Construction Services: $500K → $2.5M (22 months)

**AI Matching:**
- Automatically selects case study based on contractor specialty
- Personalizes location and project types
- Maintains credibility with "every contractor is different" disclaimer

---

### Email 4: Meeting Booking (Day 14)

**Purpose:** Clear CTA with value proposition and permission to opt out

**Key Elements:**
- Recap of previous 3 emails
- Qualifying criteria ("If you are...")
- Specific deliverables from call
- Value quantification ("$500K+ in new projects")
- Two CTAs: Calendly link + reply option
- Permission to opt out
- Under 175 words

**Potential Value by Tier:**
- Tier 1 (70-100 score): "$500K-$2M in new project opportunities"
- Tier 2 (50-69 score): "$200K-$500K in new project opportunities"
- Tier 3 (30-49 score): "$100K-$300K in new project opportunities"

---

## 🧠 AI Personalization

### Context Engineering

Each email uses enrichment data to personalize:

**From Enrichment:**
- Company name
- Location (City, State)
- Specialties (electrical, structural steel, general contracting, etc.)
- Revenue estimate
- Qualification score
- Tier classification
- Certification type (SDVOB, MWBE, MBE, WBE)

**AI Enhancement (Claude):**
- For Tier 1 contractors (score 70-100), Claude adds 1-2 sentences of specific insight
- References specialty or location naturally
- Maintains conversational tone
- Keeps total under word limit

**Example Enhancement:**

**Original:**
```
Hi there,

Random question - have you had to pass on larger government contracts
because you couldn't get bonded in time?
```

**Enhanced (Tier 1):**
```
Hi John,

Quick question about PowerOne Electrical - given your focus on commercial
and industrial projects in the NYC metro area, have you had to pass on
larger government contracts because you couldn't get bonded in time?
```

### Variable Substitution

Templates use `{{variable}}` syntax for dynamic content:

```
{{Company_Name}} → PowerOne Electrical Contracting Inc.
{{decision_maker_name}} → John (extracted from enrichment)
{{certification_type}} → SDVOB
{{location}} → New York, NY
{{specialties}} → Commercial, industrial electrical contracting
{{project_value_range}} → $1M-$5M (based on tier)
```

### Case Study Matching

AI automatically selects relevant case study:

```python
if 'electrical' in specialties:
    case_study = electrical_case_study
elif 'steel' in specialties:
    case_study = structural_steel_case_study
elif 'highway' in specialties:
    case_study = highway_case_study
else:
    case_study = general_construction_case_study
```

---

## 📊 Google Sheets Schema Updates

### New Columns (27-35)

| Column | Name | Type | Description |
|--------|------|------|-------------|
| 27 | Sequence_Status | Text | "Not Started", "In Progress", "Completed", "Paused", "Opted Out" |
| 28 | Current_Sequence_Email | Number | 1, 2, 3, 4, or NULL |
| 29 | Email_1_Sent_Date | DateTime | Timestamp |
| 30 | Email_2_Sent_Date | DateTime | Timestamp |
| 31 | Email_3_Sent_Date | DateTime | Timestamp |
| 32 | Email_4_Sent_Date | DateTime | Timestamp |
| 33 | Last_Email_Sent | Number | Most recent email (1-4) |
| 34 | Next_Email_Due_Date | DateTime | When to send next email |
| 35 | Sequence_Entry_Date | DateTime | When sequence started |

### Additional Columns for Response Tracking (36-43)

| Column | Name | Type | Description |
|--------|------|------|-------------|
| 36 | Response_Received_Date | DateTime | When reply received |
| 37 | Response_Email_ID | Text | Gmail message ID |
| 38 | Response_Sentiment | Text | "Highly Interested", "Interested", "Question", etc. |
| 39 | Response_Urgency | Text | "Immediate", "High", "Medium", "Low" |
| 40 | Response_Buying_Stage | Text | "Hot Lead", "Warm Lead", "Future Pipeline", "Disqualified" |
| 41 | Next_Action_Required | Text | What sales team should do |
| 42 | Response_Analysis_JSON | Text | Full AI analysis |
| 43 | Report_Sent_Date | DateTime | When included in daily report |

---

## 📈 Daily Report Format

### Report Sections

**1. Executive Summary**
- Total contractors in database
- Active sequences count
- Emails sent (last 24h)
- Response rate
- Hot leads count

**2. Hot Leads (🔥)**
- Contractors with "Highly Interested" sentiment
- Buying stage: "Hot Lead"
- Immediate action required
- Full contact details
- Next action recommendations

**3. Warm Leads (📋)**
- Interested but not immediate
- Schedule follow-up in 1-2 weeks
- Nurture track

**4. Questions (❓)**
- Contractors who asked questions
- Need response within 24 hours
- Draft reply suggestions

**5. Tier Distribution (📈)**
- Breakdown by Tier 1/2/3
- Score ranges
- Campaign performance by tier

**6. Upcoming Actions (📅)**
- Emails scheduled for tomorrow
- Contractors and email numbers
- Send times

**7. Google Sheet Link**
- Direct link to full data

### Report Delivery

**POC Mode:**
- Saved to `reports/KOG_Daily_Report_YYYY-MM-DD.html`
- Can be opened in browser
- Can be forwarded to stakeholders

**Production Mode:**
- Automatically emailed via Gmail MCP
- Recipients: `siva@progrowth.services` (POC)
- Production: KOG management team emails
- Sent daily at 8:00 AM EST

---

## 🔄 Sequence Flow Diagram

```
Contractor enters database
         ↓
    Enriched with AI
         ↓
  Start Drip Sequence
         ↓
┌────────────────────┐
│   Email 1 (Day 0)  │ → Problem identification
│   Pain sniffing    │
└────────────────────┘
         ↓
    Wait 3 days
         ↓
┌────────────────────┐
│   Email 2 (Day 3)  │ → Solution presentation
│   Differentiation  │
└────────────────────┘
         ↓
    Wait 4 days
         ↓
┌────────────────────┐
│   Email 3 (Day 7)  │ → Case study proof
│   Before/After     │
└────────────────────┘
         ↓
    Wait 7 days
         ↓
┌────────────────────┐
│  Email 4 (Day 14)  │ → Meeting booking
│   Final CTA        │
└────────────────────┘
         ↓
  Sequence Complete
         ↓
    90-day wait
         ↓
  Re-engagement
```

### Sequence Exit Conditions

**Pause Sequence:**
- Contractor replies → Move to response analysis
- Meeting booked → Mark as "Qualified Lead"

**Stop Sequence:**
- Unsubscribe request → Mark as "Opted Out"
- Complaint received → Remove immediately
- Email 4 sent, no response → Mark as "Sequence Complete"

**Re-engagement:**
- Completed sequence, no response: 90-day wait → New sequence
- "Not Now" response: 180-day wait → Nurture track

---

## 🧪 Testing Plan

### Phase 1: Template Testing (Day 1)

```bash
# Generate demo emails
python3 drip_campaign_agent.py
```

**Verify:**
- ✅ Variable substitution works correctly
- ✅ Word counts under limits (150/175/200/175)
- ✅ Case study matching works
- ✅ Certification mappings correct
- ✅ Tone is conversational and helpful

### Phase 2: Single Contractor Test (Day 2)

```python
# Test with one contractor
agent = DripCampaignAgent()
contractor = enrichment_data[0]  # PowerOne Electrical

# Start sequence
result = agent.start_drip_sequence(contractor)

# Verify Google Sheet updates
# Check Email_1_Sent_Date, Sequence_Status, Next_Email_Due_Date
```

### Phase 3: Multi-Contractor Test (Day 3)

```bash
# Start all 5 POC contractors
for contractor in enrichment_data:
    agent.start_drip_sequence(contractor)
```

**Verify:**
- ✅ All get Email 1 on Day 0
- ✅ Scheduling calculates correctly
- ✅ Google Sheet updates for all
- ✅ Demo emails generated for review

### Phase 4: Daily Automation Test (Day 4-5)

```bash
# Manually trigger daily check (test mode)
python3 run_drip_sequence_daily.py
```

**Verify:**
- ✅ Identifies contractors with emails due
- ✅ Sends correct email number
- ✅ Updates Google Sheet
- ✅ Logs activity

### Phase 5: Report Generation Test (Day 5)

```bash
# Generate report
python3 generate_daily_report.py
```

**Verify:**
- ✅ Metrics calculate correctly
- ✅ HTML renders properly
- ✅ Links work
- ✅ Report saves to file

---

## 📊 Success Metrics

### Email Performance Targets

| Metric | Target | Industry Benchmark |
|--------|--------|-------------------|
| Email 1 open rate | >30% | 20-25% |
| Email 2 open rate | >25% | 15-20% |
| Email 3 open rate | >20% | 10-15% |
| Email 4 open rate | >15% | 8-12% |
| Overall reply rate | >10% | 1-5% (single email) |
| Meeting booking rate | >5% | 2-3% |

### Business Outcomes

| Metric | POC Target | Production Target |
|--------|-----------|------------------|
| Contractors in sequence | 5-10 | 500-1000 |
| Hot leads per month | 1-2 | 20-30 |
| Meeting bookings per month | 1 | 5-10 |
| Deals closed per month | - | 2-5 |
| Cost per lead | $2-5 | $10-20 |
| ROI | 10:1 | 15:1 |

### Cost Efficiency

**Per Email:**
- Claude AI personalization: ~$0.30
- Firecrawl (enrichment, one-time): ~$0.50
- Total per email: ~$0.35

**Per Sequence (4 emails):**
- Total cost: ~$1.40 per contractor

**Per Reply (at 10% rate):**
- Cost per reply: ~$14

**Per Meeting Booked (at 5% rate):**
- Cost per meeting: ~$28

**Compare to Manual:**
- Manual email writing: 15 min × $50/hr = $12.50 per email
- Manual sequence: $50 per contractor
- **Drip system saves 97% vs manual** ($1.40 vs $50)

---

## 🔧 Configuration

### Email Timing (Customizable)

Edit `drip_email_templates.json`:

```json
{
  "timing_config": {
    "email_1_delay_hours": 0,      // Send immediately
    "email_2_delay_hours": 72,     // 3 days
    "email_3_delay_hours": 96,     // 4 days (Day 7 total)
    "email_4_delay_hours": 168     // 7 days (Day 14 total)
  }
}
```

**Recommended Timing:**
- Email 1 → Email 2: 3 days (builds anticipation)
- Email 2 → Email 3: 4 days (time to digest solution)
- Email 3 → Email 4: 7 days (decision time)

**Aggressive Timing (faster sales cycle):**
```json
{
  "email_1_delay_hours": 0,
  "email_2_delay_hours": 48,    // 2 days
  "email_3_delay_hours": 72,    // 3 days (Day 5 total)
  "email_4_delay_hours": 120    // 5 days (Day 10 total)
}
```

### Sender Information

Edit `drip_email_templates.json`:

```json
{
  "sender_info": {
    "sender_name": "Sarah Chen",
    "phone_number": "(555) 123-4567",
    "email": "sarah@kogbonds.com",
    "calendly_link": "https://calendly.com/kogbonds/15min"
  }
}
```

**For Production:**
- Use real KOG Bonds sales rep name
- Use direct phone line
- Use rep's actual email
- Use rep's Calendly link

---

## 📝 Next Steps for Production

### Week 1-2: POC Validation
- ✅ Generate demo emails for 5 contractors
- ✅ Review with KOG team for approval
- ✅ Test Google Sheets integration
- ✅ Validate AI personalization quality

### Week 3: Expand to 50 Contractors
- Scale to 50 MWBE/SDVOB contractors
- Start all in drip sequence
- Monitor daily for 14 days
- Track open rates, reply rates

### Week 4: Integrate Gmail MCP
- Connect Gmail MCP for actual sending
- Implement response detection
- Set up reply analysis automation
- Enable sequence pausing on reply

### Week 5-8: Full Production
- Scale to 500-1000 contractors
- Implement daily cron automation
- Enable daily report emailing
- A/B test subject lines
- Optimize timing intervals

### Week 9-12: Advanced Features
- Multi-variant testing (different templates)
- Response automation (auto-generated replies)
- CRM integration (HubSpot/Salesforce)
- Advanced analytics dashboard

---

## 🚨 Important Notes

### Email Sending

**POC Mode (Current):**
- Gmail MCP: `siva@progrowth.services`
- Volume: 5-50 contractors
- Risk: Low (small volume)
- Status: **Active for POC**

**Production Options:**

**Option A: Gmail (Free, Low Volume)**
- Limit: 500 emails/day
- Cost: $0
- Deliverability: 60-70% inbox rate
- Best for: POC and small tests

**Option B: Smartlead.ai (Professional, High Volume)**
- Limit: Unlimited (with warmup)
- Cost: $99-299/month
- Deliverability: 85-95% inbox rate
- Best for: Full production (1000+ contractors)
- Features: Email rotation, tracking, warmup, compliance
- Setup time: 2-3 weeks (domain setup + warmup)

### Compliance

**CAN-SPAM Requirements:**
- ✅ Real physical address in footer
- ✅ Clear unsubscribe option
- ✅ No deceptive subject lines
- ✅ Identify as advertisement
- ✅ Honor opt-out within 10 days

**GDPR (if applicable):**
- Business-to-business (B2B) exemption applies
- Legitimate interest: business development
- Contractors can opt out anytime

---

## 📞 Support

**For questions or issues:**

**POC Support:**
- Email: siva@progrowth.services
- Project: `/Users/sivam1mac/Projects/kog-bonds-poc/`

**Production Support:**
- KOG Bonds team
- ProGrowth Marketing

---

**Last Updated:** February 6, 2026

**Version:** 1.0.0 (Drip Campaign System)
