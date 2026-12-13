import os
import json
import gspread
import yt_dlp
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def process_links():
    # 1. טעינת הרשאות ממשתני סביבה
    creds_dict = json.loads(os.environ['GOOGLE_CREDENTIALS'])
    scopes = [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/drive'
    ]
    creds = service_account.Credentials.from_service_account_info(creds_dict, scopes=scopes)
    
    # חיבור לשירותים
    client = gspread.authorize(creds)
    sheet = client.open_by_key(os.environ['SHEET_ID']).sheet1
    drive_service = build('drive', 'v3', credentials=creds)
    
    print("Bot connected. Scanning for new links...")

    # 2. קריאת כל השורות מהגליון
    rows = sheet.get_all_values()
    
    # מתחילים מ-1 כדי לדלג על שורת הכותרות (אם יש)
    for i, row in enumerate(rows):
        # row[0] = חותמת זמן, row[1] = לינק, row[2] = סטטוס
        if len(row) < 2: continue
        
        url = row[1] 
        status = row[2] if len(row) > 2 else ""
        
        # אם יש לינק תקין והוא עדיין לא טופל
        if url.startswith("http") and status != "Done":
            print(f"Found new link: {url}")
            try:
                # 3. הורדת הסרטון
                ydl_opts = {'format': 'best', 'outtmpl': 'video.mp4'}
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])
                
                # 4. העלאה לדרייב
                file_metadata = {'name': 'video.mp4', 'parents': [os.environ['FOLDER_ID']]}
                media = MediaFileUpload('video.mp4', mimetype='video/mp4')
                drive_service.files().create(body=file_metadata, media_body=media).execute()
                
                # 5. עדכון הסטטוס בגליון (עמודה C היא האינדקס ה-3)
                sheet.update_cell(i + 1, 3, "Done")
                
                # ניקוי הקובץ המקומי
                if os.path.exists('video.mp4'):
                    os.remove('video.mp4')
                
                print(f"Successfully processed: {url}")
            
            except Exception as e:
                print(f"Error processing {url}: {e}")
                sheet.update_cell(i + 1, 3, "Error")

if __name__ == "__main__":
    try:
        process_links()
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        exit(1)
