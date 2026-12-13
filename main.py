import gspread
import yt_dlp
import os
import json
import time
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# טעינת הגדרות ממשתני סביבה
SHEET_ID = os.environ['SHEET_ID']
FOLDER_ID = os.environ['FOLDER_ID']
# הופכים את ה-JSON ששמרנו ב-Render בחזרה לאובייקט פייתון
creds_dict = json.loads(os.environ['GOOGLE_CREDENTIALS'])

def process_links():
    # 1. התחברות
    scopes = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
    creds = service_account.Credentials.from_service_account_info(creds_dict, scopes=scopes)
    
    client = gspread.authorize(creds)
    sheet = client.open_by_key(SHEET_ID).sheet1
    drive_service = build('drive', 'v3', credentials=creds)
    
    # 2. קריאת השורות
    rows = sheet.get_all_values()
    
    for i, row in enumerate(rows):
        if len(row) < 2: continue
        url = row[0] # הלינק בעמודה הראשונה
        status = row[1] if len(row) > 1 else "" # הסטטוס בעמודה השנייה
        
        if url.startswith("http") and status != "Done":
            print(f"Processing: {url}")
            
            # 3. הורדה
            ydl_opts = {'format': 'best', 'outtmpl': 'video.mp4'}
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            # 4. העלאה
            file_metadata = {'name': 'video.mp4', 'parents': [FOLDER_ID]}
            media = MediaFileUpload('video.mp4', mimetype='video/mp4')
            drive_service.files().create(body=file_metadata, media_body=media).execute()
            
            # 5. עדכון הסטטוס
            sheet.update_cell(i + 1, 2, "Done")
            os.remove('video.mp4')
            print("Successfully uploaded!")

if __name__ == "__main__":
    while True:
        try:
            process_links()
        except Exception as e:
            print(f"Error: {e}")
        time.sleep(300) # בדיקה כל 5 דקות
