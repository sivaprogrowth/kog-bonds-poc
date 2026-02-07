import anthropic
import gspread
from google.oauth2.service_account import Credentials
import os

# Read .env
with open('.env', 'r') as f:
    for line in f:
        if line.strip() and not line.startswith('#'):
            key, value = line.strip().split('=', 1)
            os.environ[key] = value

claude = anthropic.Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'])

# Get contractors from sheet
scopes = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
creds = Credentials.from_service_account_file(os.environ['GOOGLE_SHEETS_CREDENTIALS_PATH'], scopes=scopes)
sheets_client = gspread.authorize(creds)
sheet = sheets_client.open_by_url('https://docs.google.com/spreadsheets/d/1-YNDOL-fRjlVZvAIpr-eMn7LVK2QtkIEqE141avzMBc/edit?usp=sharing')
worksheet = sheet.sheet1

rows = worksheet.get_all_values()[1:]

print("📧 Generating Personalized Emails for 5 Contractors\n")
print("="*70)

emails_generated = []

for i, row in enumerate(rows, 1):
    if len(row) < 4 or not row[2]:
        continue
    
    company = row[2]
    city = row[8] if len(row) > 8 else 'New York'
    state = row[9] if len(row) > 9 else 'NY'
    specialties = row[13] if len(row) > 13 and row[13] else 'construction and property services'
    
    print(f"\n[{i}/5] {company}")
    print(f"Location: {city}, {state}")
    print(f"Specialties: {specialties}\n")
    
    prompt = f"""Generate a personalized cold email for this SDVOB-certified contractor about surety bonding services:

Company: {company}
Location: {city}, {state}
Specialties: {specialties}
Certification: SDVOB (Service-Disabled Veteran-Owned Small Business)

Create a professional, personalized email that:
1. References their SDVOB certification status
2. Mentions their location and specialty area naturally
3. Explains how KOG Bonds helps SDVOB contractors access larger contracts
4. Keeps it under 150 words
5. Has a clear call-to-action

Format:
Subject: [your subject line]

[email body]

Be natural and consultative, not salesy."""

    response = claude.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}]
    )
    
    email = response.content[0].text
    
    print("Generated Email:")
    print("-" * 70)
    print(email)
    print("-" * 70)
    
    emails_generated.append({
        'company': company,
        'email_content': email
    })
    
    # Save to file
    with open(f'email_demo_{i}.txt', 'w') as f:
        f.write(f"TO: {company}\n")
        f.write(f"FROM: KOG Bonds\n\n")
        f.write(email)
    
    print(f"✅ Saved to email_demo_{i}.txt\n")

print("\n" + "="*70)
print(f"✅ Generated {len(emails_generated)} personalized emails!")
print("📁 Saved to: email_demo_1.txt through email_demo_5.txt")
print("\n🎯 DEMO READY! You can show these emails to KOG International")
