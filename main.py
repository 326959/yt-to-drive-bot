import os
import json
import gspread
from google.oauth2 import service_account

print("Starting bot...")

# בדיקת משתני סביבה
if 'GOOGLE_CREDENTIALS' not in os.environ:
    print("Error: GOOGLE_CREDENTIALS not found!")
    exit(1)

print("Loading credentials...")
creds_dict = json.loads(os.environ['GOOGLE_CREDENTIALS'])
scopes = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
creds = service_account.Credentials.from_service_account_info(creds_dict, scopes=scopes)

print("Connecting to Google Sheets...")
try:
    client = gspread.authorize(creds)
    sheet = client.open_by_key(os.environ['SHEET_ID']).sheet1
    print("Successfully connected to sheet!")
except Exception as e:
    print(f"Error connecting to sheet: {e}")
    exit(1)

# בדיקה אם יש נתונים
data = sheet.get_all_values()
print(f"Found {len(data)} rows in sheet.")

# לוגיקה זמנית רק כדי לראות אם זה עובד
if len(data) > 1:
    print(f"First link found: {data[1][0]}")
else:
    print("No data found in sheet.")

print("Bot finished successfully.")
