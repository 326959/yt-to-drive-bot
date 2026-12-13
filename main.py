import os
import json
import gspread
from google.oauth2 import service_account

print("Starting bot...")
try:
    creds_dict = json.loads(os.environ['GOOGLE_CREDENTIALS'])
    scopes = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
    creds = service_account.Credentials.from_service_account_info(creds_dict, scopes=scopes)
    client = gspread.authorize(creds)
    
    sheet_id = os.environ['SHEET_ID']
    print(f"Attempting to open sheet ID: {sheet_id}")
    
    sheet = client.open_by_key(sheet_id).sheet1
    print("Successfully connected to sheet!")
except Exception as e:
    print(f"DETAILED ERROR: {type(e).__name__}: {e}")
    exit(1)
