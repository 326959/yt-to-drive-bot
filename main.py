import os
import json
import gspread
import requests
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload
import io

def process_links():
    # ... (הגדרת ה-creds שלך נשארת אותו דבר) ...
    creds_dict = json.loads(os.environ['GOOGLE_CREDENTIALS'])
    creds = service_account.Credentials.from_service_account_info(creds_dict, scopes=['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive'])
    
    client = gspread.authorize(creds)
    sheet = client.open_by_key(os.environ['SHEET_ID']).sheet1
    drive_service = build('drive', 'v3', credentials=creds)
    
    rows = sheet.get_all_values()
    
    for i, row in enumerate(rows):
        if len(row) < 2 or (len(row) > 2 and row[2] == "Done"): continue
        url = row[1]
        
        if url.startswith("http"):
            try:
                # 1. קבלת לינק להורדה מ-Cobalt
                response = requests.post("https://api.cobalt.tools/api/json", 
                                       json={"url": url, "vCodec": "h264"},
                                       headers={"Accept": "application/json", "Content-Type": "application/json"})
                
                data = response.json()
                if "url" in data:
                    video_url = data["url"]
                    
                    # 2. שימוש ב-STREAM כדי לא למלא את הזיכרון
                    r = requests.get(video_url, stream=True)
                    
                    # יצירת אובייקט דמוי קובץ ש-Google Drive יכול לקרוא ממנו בזרם
                    media = MediaIoBaseUpload(r.raw, mimetype='video/mp4', resumable=True)
                    
                    file_metadata = {'name': f'video_{i}.mp4', 'parents': [os.environ['FOLDER_ID']]}
                    drive_service.files().create(body=file_metadata, media_body=media).execute()
                    
                    sheet.update_cell(i + 1, 3, "Done")
                    print(f"Successfully processed {url}")
            except Exception as e:
                print(f"Failed: {e}")

if __name__ == "__main__":
    process_links()
