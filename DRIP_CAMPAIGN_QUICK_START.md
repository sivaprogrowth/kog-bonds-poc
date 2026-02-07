# KOG Bonds Drip Campaign - Quick Start Guide

**5-Minute Setup | 14-Day Automated Nurture Sequence**

---

## ⚡ Quick Commands

### Generate Demo Emails (POC)
```bash
cd /Users/sivam1mac/Projects/kog-bonds-poc
python3 drip_campaign_agent.py
```
**Output:** 20 emails in `demo_emails/` directory

### Generate Daily Report
```bash
python3 generate_daily_report.py
```
**Output:** HTML report in `reports/`

### Start Daily Automation (Production)
```bash
# Edit crontab
crontab -e

# Add these lines:
0 8 * * * cd /Users/sivam1mac/Projects/kog-bonds-poc && python3 generate_daily_report.py >> logs/daily_report.log 2>&1
0 9 * * * cd /Users/sivam1mac/Projects/kog-bonds-poc && python3 run_drip_sequence_daily.py >> logs/drip_sequence.log 2>&1
```

---

## 📧 The 4-Email Sequence

| Email | Day | Purpose | Length | Key Element |
|-------|-----|---------|--------|-------------|
| **Email 1** | 0 | Problem identification | <150 words | Pain sniffing question |
| **Email 2** | 3 | Solution differentiation | <175 words | 3 ways KOG is different |
| **Email 3** | 7 | Case study proof | <200 words | Before/After with numbers |
| **Email 4** | 14 | Meeting booking | <175 words | Clear CTA + opt-out |

---

## 🎯 Expected Results

### POC (5-10 contractors, 14 days)
- 20-40 emails generated
- Demo quality validation
- Template refinement

### Production (500 contractors, 3 months)
- 10-15% reply rate (vs 2-3% single email)
- 20-30 hot leads/month
- 10-15 meetings/month
- 3-5 deals/month

---

## 📊 Cost Per Contractor

| Item | Cost |
|------|------|
| Enrichment (one-time) | $0.50 |
| 4 emails (AI personalization) | $1.25 |
| **Total** | **$1.75** |

**Compare to manual:** $50/contractor (96% savings)

---

## 🔧 Configuration Files

### `drip_email_templates.json`
- Email templates (4 emails)
- Case studies (5 specialties)
- Timing (0, 3, 7, 14 days)
- Sender info (name, phone, email)

### `config.json`
- Contractor limit
- Google Sheet URL
- Email provider (Gmail/Smartlead)

---

## 📁 Key Files

| File | Purpose | Size |
|------|---------|------|
| `drip_campaign_agent.py` | Main automation engine | 17KB |
| `run_drip_sequence_daily.py` | Daily email sender | 2KB |
| `generate_daily_report.py` | Daily report generator | 12KB |
| `drip_email_templates.json` | Email templates | 8.5KB |
| `DRIP_CAMPAIGN_README.md` | Full documentation | 18KB |

---

## 🚀 Production Launch Steps

### Week 1: Test (10 contractors)
1. Generate demo emails: `python3 drip_campaign_agent.py`
2. Review with team
3. Start 10 test contractors
4. Monitor for 7 days

### Week 2: Scale (50 contractors)
1. Add 40 more contractors
2. Set up cron jobs (8 AM report, 9 AM emails)
3. Enable daily report emailing
4. Monitor response rates

### Week 3: Optimize
1. A/B test subject lines
2. Test timing (3/7/14 vs 2/5/10 days)
3. Refine personalization
4. Analyze metrics by tier

### Week 4: Full Production
1. Scale to 500 contractors
2. Implement response automation
3. Connect to CRM
4. Train sales team

---

## 📈 Success Metrics

| Metric | Target | Benchmark |
|--------|--------|-----------|
| Email 1 open rate | >30% | 20-25% |
| Email 2 open rate | >25% | 15-20% |
| Email 3 open rate | >20% | 10-15% |
| Email 4 open rate | >15% | 8-12% |
| Overall reply rate | >10% | 1-5% (single) |
| Meeting booking | >5% | 2-3% |

---

## ⚠️ Important Notes

### Email Sending

**POC:** Gmail MCP (`siva@progrowth.services`)
- Volume: 5-50 contractors
- Status: ✅ Active

**Production:** Choose one:
- **Gmail:** Free, 500/day limit, 60-70% deliverability
- **Smartlead:** $99-299/mo, unlimited, 85-95% deliverability

### Compliance

Add to email footers:
```
---
KOG Bonds
[Physical Address]
[Phone]

To unsubscribe, reply "UNSUBSCRIBE"
```

---

## 📞 Support

**Questions?**
- Email: siva@progrowth.services
- Docs: `DRIP_CAMPAIGN_README.md`
- Project: `/Users/sivam1mac/Projects/kog-bonds-poc/`

---

**Ready to launch!** 🚀
