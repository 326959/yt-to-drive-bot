import os
import json
import gspread
import yt_dlp
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def process_links():
    # חיבור לגוגל
    creds_dict = json.loads(os.environ['GOOGLE_CREDENTIALS'])
    scopes = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
    creds = service_account.Credentials.from_service_account_info(creds_dict, scopes=scopes)
    
    client = gspread.authorize(creds)
    sheet = client.open_by_key(os.environ['SHEET_ID']).sheet1
    drive_service = build('drive', 'v3', credentials=creds)
    
    rows = sheet.get_all_values()
    
    for i, row in enumerate(rows):
        if len(row) < 2: continue
        url = row[1] 
        status = row[2] if len(row) > 2 else ""
        
        if url.startswith("http") and status != "Done":
            print(f"Downloading: {url}")
            try:
                # הגדרות עוצמתיות ל-yt-dlp
                ydl_opts = {
                    'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
                    'outtmpl': 'video.mp4',
                    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
                    'extractor_args': {'youtube': {'player_client': ['web', 'android']}},
                    'noplaylist': True,
                }
                
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])
                
                # העלאה לדרייב
                file_metadata = {'name': 'video.mp4', 'parents': [os.environ['FOLDER_ID']]}
                media = MediaFileUpload('video.mp4', mimetype='video/mp4')
                drive_service.files().create(body=file_metadata, media_body=media).execute()
                
                sheet.update_cell(i + 1, 3, "Done")
                if os.path.exists('video.mp4'): os.remove('video.mp4')
                print(f"Success: {url}")
            
            except Exception as e:
                print(f"Failed to download {url}: {e}")
                sheet.update_cell(i + 1, 3, "Error")

if __name__ == "__main__":
    process_links()
