# NY State Contractor Extraction Guide

## Overview

This tool extracts construction contractor data from the NY State Comptroller's contract database and loads it into the KOG POC Google Sheets for automated enrichment and outreach.

**Source:** https://wwe2.osc.state.ny.us/transparency/contracts/contractresults.cfm

## Features

- ✅ Scrapes NY State contract database (5-10 pages, ~100-250 contracts)
- ✅ Filters for construction contractors only
- ✅ Aggregates by vendor (sums contract values)
- ✅ Maps to KOG Google Sheets schema (26 columns)
- ✅ Deduplicates against existing contractors
- ✅ Auto-enriches with websites, emails, phone numbers
- ✅ Generates summary reports

## Quick Start

### 1. Install Dependencies

```bash
cd /Users/sivam1mac/Projects/kog-bonds-poc
pip3 install beautifulsoup4 gspread google-auth
```

### 2. Configure Settings

Edit `ny_state_config.json`:

```json
{
  "ny_state_settings": {
    "max_pages": 10,
    "min_contract_value": 100000,
    "construction_keywords": ["construction", "building", ...]
  },
  "google_sheets": {
    "credentials_path": "/path/to/service_account.json",
    "sheet_url": "https://docs.google.com/spreadsheets/d/...",
    "sheet_name": "KOG POC Contractors"
  },
  "enrichment": {
    "auto_enrich": true,
    "max_contractors_to_enrich": 20
  }
}
```

### 3. Run Scraper

**Dry run (no sheet write):**
```bash
python3 ny_state_scraper.py --dry-run --max-pages 2
```

**Small test (5 pages):**
```bash
python3 ny_state_scraper.py --max-pages 5
```

**Full extraction with enrichment:**
```bash
python3 ny_state_scraper.py --max-pages 10 --enrich
```

## Usage

### Command-Line Arguments

- `--max-pages N` - Number of pages to scrape (default: 10)
- `--dry-run` - Test mode, no Google Sheets write
- `--use-cache` - Load from cached data (skip scraping)
- `--enrich` - Auto-enrich contractors after loading

### Examples

**Test scraping 2 pages:**
```bash
python3 ny_state_scraper.py --dry-run --max-pages 2
```

**Load 10 pages without enrichment:**
```bash
python3 ny_state_scraper.py --max-pages 10
```

**Full pipeline with enrichment:**
```bash
python3 ny_state_scraper.py --max-pages 10 --enrich
```

**Use cached data (resume after error):**
```bash
python3 ny_state_scraper.py --use-cache --enrich
```

## Data Pipeline

### Step 1: Scraping
- Loops through pages 1-N with pagination (`?PageNum_rsContract=1,2,3...`)
- Uses Firecrawl MCP to scrape HTML
- Parses `<table id="tableData">` with BeautifulSoup
- Extracts 11 columns per contract
- Saves checkpoint every 5 pages

### Step 2: Filtering
- **Contract type:** Must be "Service" (excludes "Equipment")
- **Keywords:** Must contain construction-related terms
- **Minimum value:** Must be >= $100,000
- Result: ~50% of contracts pass filters

### Step 3: Aggregation
- Groups contracts by vendor name (case-insensitive)
- Sums all contract amounts per vendor
- Collects unique contract descriptions (specialties)
- Counts total contracts and agencies

### Step 4: Mapping
Maps NY State fields → KOG schema:

| NY State Field | KOG Column | Transformation |
|----------------|------------|----------------|
| vendor_name | Company_Name | Direct |
| SUM(contract_amount) | Revenue_Estimate | "$1M-$5M", "$5M-$10M", etc. |
| UNIQUE(description) | Specialties | Top 3 descriptions |
| f(total_value) | Qualification_Score | 40-100 based on value |
| f(total_value) | Tier_Classification | Tier 1/2/3 |
| "NY State Comptroller" | Data_Source | Fixed |
| hash(name, NY) | Contractor_ID | SHA256 hash |

### Step 5: Deduplication
- Fetches existing contractors from Google Sheet
- Builds set of (Company_Name, State) pairs
- Filters new contractors not in existing set
- Skips duplicates (no updates)

### Step 6: Google Sheets Load
- Appends rows using `gspread.append_rows()`
- Batch operation for efficiency
- Updates all 26 columns per row

### Step 7: Auto-Enrichment (Optional)
- Imports `KOGPOCAgent` from `kog_poc_agent.py`
- For each contractor:
  - Google search for "{company_name} construction NY"
  - Claude identifies official website
  - Scrapes website with Firecrawl
  - Extracts: email, phone, address, decision makers
  - Updates Google Sheet with enriched data

## Configuration Reference

### NY State Settings

```json
"ny_state_settings": {
  "base_url": "https://wwe2.osc.state.ny.us/transparency/contracts/contractresults.cfm",
  "max_pages": 10,                    // Pages to scrape (1-100)
  "checkpoint_interval": 5,           // Save progress every N pages
  "rate_limit_seconds": 2,            // Delay between requests
  "construction_keywords": [...],     // Filter keywords
  "min_contract_value": 100000        // Minimum contract amount
}
```

### Google Sheets Settings

```json
"google_sheets": {
  "credentials_path": "/path/to/service_account.json",
  "sheet_url": "https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID/edit",
  "sheet_name": "KOG POC Contractors"
}
```

### Enrichment Settings

```json
"enrichment": {
  "auto_enrich": true,                // Auto-enrich after loading
  "max_contractors_to_enrich": 20     // Max to enrich per run
}
```

## Tier Classification Logic

```python
if total_contract_value >= $50M:
    tier = "Tier 1 (70-100)"
    score = 85
elif total_contract_value >= $10M:
    tier = "Tier 1 (70-100)"
    score = 75
elif total_contract_value >= $5M:
    tier = "Tier 2 (50-69)"
    score = 60
elif total_contract_value >= $1M:
    tier = "Tier 2 (50-69)"
    score = 50
else:
    tier = "Tier 3 (30-49)"
    score = 40
```

## Construction Filtering

### Keywords

```
construction, building, renovation, demolition,
infrastructure, highway, bridge, road,
plumbing, electrical, hvac, mechanical,
concrete, masonry, carpentry, roofing,
excavation, grading, site work, paving
```

### Filter Logic

1. Contract type must be "Service" (not "Equipment")
2. Description must contain at least one keyword
3. Contract amount must be >= $100,000

## Error Handling

### Rate Limiting
- 2 seconds between page requests
- Exponential backoff on errors: 2s → 4s → 8s → 16s
- Max 3 retries per page

### Checkpoint Recovery
- Saves progress every 5 pages to `ny_state_cache.json`
- On error, resume with `--use-cache` flag
- Format: `{"page": 5, "contracts": [...]}`

### Validation
- Empty vendor names → Skip
- Invalid amounts → Default to $0
- Missing dates → Use empty string

## Output Files

### ny_state_cache.json
Checkpoint file for resuming after errors:
```json
{
  "page": 5,
  "timestamp": "2025-01-15T10:30:00",
  "contracts": [...]
}
```

### ny_state_summary_report.json
Summary statistics:
```json
{
  "timestamp": "2025-01-15T11:00:00",
  "statistics": {
    "total_contracts": 247,
    "filtered_contracts": 94,
    "unique_vendors": 42,
    "new_contractors": 35,
    "enriched_contractors": 28,
    "total_contract_value": 487000000
  },
  "configuration": {...}
}
```

## Expected Results

**10 pages scraped:**
- Total contracts: ~100-250
- Construction contracts: ~50-100
- Unique vendors: ~40-80
- New contractors: ~30-60
- Enriched contractors: ~20-40

**Contract value distribution:**
- Tier 1 (≥$10M): 5-10 contractors
- Tier 2 ($1M-$10M): 15-25 contractors
- Tier 3 (<$1M): 10-20 contractors

## Verification Checklist

After running, verify in Google Sheets:
- [ ] New rows added
- [ ] Company_Name populated
- [ ] State = "NY"
- [ ] Qualification_Score between 40-100
- [ ] Tier_Classification set (Tier 1/2/3)
- [ ] Data_Source = "NY State Comptroller"
- [ ] No duplicate contractors
- [ ] If enriched: Website, Email, Phone populated
- [ ] Summary report generated

## Troubleshooting

### "Table not found in HTML"
- Check if NY State website structure changed
- Verify URL is accessible
- Try manual page load in browser

### "No contractors to load"
- Check filter settings (may be too strict)
- Lower `min_contract_value` threshold
- Add more construction keywords

### "Duplicate contractors"
- Normal behavior, skips existing entries
- Check Google Sheet for existing NY contractors
- Use `--dry-run` to preview results

### "Enrichment failed"
- Some contractors may not have websites
- Normal to have 20-30% enrichment failure rate
- Manually add websites for high-value contractors

### Rate limiting errors
- Increase `rate_limit_seconds` in config
- Use `--use-cache` to resume
- Wait 5 minutes before retrying

## Integration with KOG POC

### After Loading Contractors

1. **Manual Review** (Optional)
   - Open Google Sheet
   - Review new contractors
   - Add notes or flags

2. **Auto-Enrichment**
   - Run: `python3 kog_poc_agent.py`
   - Select option: "Enrich all pending contractors"
   - Reviews NY State contractors first

3. **Email Campaign**
   - Wait for enrichment to complete
   - Run: `python3 kog_poc_agent.py`
   - Select: "Start email campaign"
   - NY State contractors included automatically

## Best Practices

1. **Start small:** Test with 2-5 pages first
2. **Review filters:** Check results match expectations
3. **Monitor enrichment:** Some contractors won't have websites
4. **Update regularly:** Run monthly for new contracts
5. **Track results:** Compare response rates vs other sources

## Files

- `ny_state_scraper.py` - Main scraper script
- `ny_state_config.json` - Configuration
- `ny_state_cache.json` - Checkpoint (auto-generated)
- `ny_state_summary_report.json` - Summary (auto-generated)
- `README_NY_STATE.md` - This file

## Support

For issues or questions:
1. Check troubleshooting section
2. Review configuration settings
3. Test with `--dry-run` flag
4. Check checkpoint file for partial results
