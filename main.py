import os
import json
import gspread
import yt_dlp
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def process_links():
    print("Loading credentials...")
    creds_dict = json.loads(os.environ['GOOGLE_CREDENTIALS'])
    scopes = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
    creds = service_account.Credentials.from_service_account_info(creds_dict, scopes=scopes)
    
    print("Authorizing gspread...")
    client = gspread.authorize(creds)
    
    sheet_id = os.environ['SHEET_ID']
    print(f"Opening sheet: {sheet_id}")
    
    # חיבור ישיר ומפורט
    sheet = client.open_by_key(sheet_id).sheet1
    print("Sheet opened successfully!")

    rows = sheet.get_all_values()
    print(f"Total rows: {len(rows)}")

if __name__ == "__main__":
    process_links()
