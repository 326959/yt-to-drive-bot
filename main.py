import os
import json
import time
import gspread
import yt_dlp
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def process_links():
    # 1. הגדרות וחיבורים
    creds_dict = json.loads(os.environ['GOOGLE_CREDENTIALS'])
    scopes = [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/drive'
    ]
    creds = service_account.Credentials.from_service_account_info(creds_dict, scopes=scopes)
    
    # חיבור לגליון
    client = gspread.authorize(creds)
    sheet = client.open_by_key(os.environ['SHEET_ID']).sheet1
    
    # חיבור לדרייב
    drive_service = build('drive', 'v3', credentials=creds)
    
    print("Bot connected successfully. Checking for links...")

    # 2. קריאת נתונים
    rows = sheet.get_all_values()
    
    for i, row in enumerate(rows):
        # נניח: עמודה 0 = לינק, עמודה 1 = סטטוס
        url = row[0]
        status = row[1] if len(row) > 1 else ""
        
        if url.startswith("http") and status != "Done":
            print(f"Processing: {url}")
            
            # 3. הורדת הסרטון
            ydl_opts = {'format': 'best', 'outtmpl': 'video.mp4'}
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            # 4. העלאה לדרייב
            file_metadata = {'name': 'video.mp4', 'parents': [os.environ['FOLDER_ID']]}
            media = MediaFileUpload('video.mp4', mimetype='video/mp4')
            drive_service.files().create(body=file_metadata, media_body=media).execute()
            
            # 5. עדכון הגליון ומחיקה מקומית
            sheet.update_cell(i + 1, 2, "Done")
            if os.path.exists('video.mp4'):
                os.remove('video.mp4')
            
            print(f"Successfully uploaded: {url}")

if __name__ == "__main__":
    try:
        process_links()
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        exit(1)
