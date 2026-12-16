import os
import json
import gspread
import subprocess
import sys
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def process_links():
    # 1. בדיקת ה-Secret של גוגל
    raw_creds = os.environ.get('GOOGLE_CREDENTIALS', '').strip()
    
    if not raw_creds:
        print("ERROR: GOOGLE_CREDENTIALS is missing!")
        sys.exit(1)

    try:
        creds_dict = json.loads(raw_creds)
    except json.JSONDecodeError as e:
        print(f"ERROR: Failed to parse JSON. Position: {e.pos}, Char: {e.msg}")
        sys.exit(1)

    # 2. אימות מול גוגל
    scopes = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
    creds = service_account.Credentials.from_service_account_info(creds_dict, scopes=scopes)
    
    client = gspread.authorize(creds)
    drive_service = build('drive', 'v3', credentials=creds)
    
    # פתיחת ה-Sheet (ודא ש-SHEET_ID מוגדר ב-Secrets)
    sheet = client.open_by_key(os.environ['SHEET_ID']).sheet1
    rows = sheet.get_all_values()
    
    for i, row in enumerate(rows):
        # דילוג על שורה ראשונה (כותרות) או שורות ריקות
        if i == 0 or len(row) < 2: continue
        
        url = row[1] 
        status = row[2] if len(row) > 2 else ""
        
        if url.startswith("http") and status != "Done":
            print(f"Processing: {url}")
            try:
                # 3. הורדה בעזרת yt-dlp (יציב יותר מ-Cobalt)
                # מוריד לקובץ זמני בשם temp.mp4
                cmd = ["yt-dlp", "-f", "best", "-o", "temp.mp4", url]
                subprocess.run(cmd, check=True)
                
                # 4. העלאה לדרייב
                file_metadata = {
                    'name': f'video_{i}.mp4', 
                    'parents': [os.environ['FOLDER_ID']]
                }
                media = MediaFileUpload('temp.mp4', mimetype='video/mp4', resumable=True)
                drive_service.files().create(body=file_metadata, media_body=media).execute()
                
                # 5. עדכון ה-Sheet
                sheet.update_cell(i + 1, 3, "Done")
                
                # ניקוי קובץ זמני
                if os.path.exists('temp.mp4'):
                    os.remove('temp.mp4')
                    
                print("Success!")
            except Exception as e:
                print(f"Failed to process {url}: {e}")

if __name__ == "__main__":
    process_links()
