import os
import json
import gspread
import yt_dlp
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def process_links():
    # 1. טעינת הרשאות
    creds_dict = json.loads(os.environ['GOOGLE_CREDENTIALS'])
    scopes = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
    creds = service_account.Credentials.from_service_account_info(creds_dict, scopes=scopes)
    
    # חיבור לשירותים
    client = gspread.authorize(creds)
    sheet = client.open_by_key(os.environ['SHEET_ID']).sheet1
    drive_service = build('drive', 'v3', credentials=creds)
    
    print("Bot connected. Scanning for new links...")

    rows = sheet.get_all_values()
    
    for i, row in enumerate(rows):
        if len(row) < 2: continue
        url = row[1] 
        status = row[2] if len(row) > 2 else ""
        
        if url.startswith("http") and status != "Done":
            print(f"Attempting to download: {url}")
            try:
                # הגדרות משופרות למניעת חסימה של יוטיוב
                ydl_opts = {
                    'format': 'best',
                    'outtmpl': 'video.mp4',
                    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
                    'extractor_args': {'youtube': {'player_client': ['android']}},
                    'quiet': False,
                    'no_warnings': False
                }
                
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])
                
                # העלאה לדרייב
                file_metadata = {'name': 'video.mp4', 'parents': [os.environ['FOLDER_ID']]}
                media = MediaFileUpload('video.mp4', mimetype='video/mp4')
                drive_service.files().create(body=file_metadata, media_body=media).execute()
                
                # עדכון סטטוס ומחיקת הקובץ
                sheet.update_cell(i + 1, 3, "Done")
                if os.path.exists('video.mp4'):
                    os.remove('video.mp4')
                print(f"Successfully processed: {url}")
            
            except Exception as e:
                print(f"Error processing {url}: {e}")
                sheet.update_cell(i + 1, 3, "Error")

if __name__ == "__main__":
    process_links()
