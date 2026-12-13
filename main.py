import os
import json
import gspread
import requests
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload
import io

def process_links():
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
            print(f"Processing via Cobalt: {url}")
            try:
                # שימוש בשרת Cobalt לעקיפת חסימות
                response = requests.post("https://api.cobalt.tools/api/json", 
                                       json={"url": url, "vCodec": "h264"},
                                       headers={"Accept": "application/json", "Content-Type": "application/json"})
                
                data = response.json()
                if "url" in data:
                    video_url = data["url"]
                    video_content = requests.get(video_url).content
                    
                    file_metadata = {'name': 'video.mp4', 'parents': [os.environ['FOLDER_ID']]}
                    media = MediaIoBaseUpload(io.BytesIO(video_content), mimetype='video/mp4', resumable=True)
                    drive_service.files().create(body=file_metadata, media_body=media).execute()
                    
                    sheet.update_cell(i + 1, 3, "Done")
                    print("Success!")
                else:
                    print(f"Cobalt error: {data}")
            except Exception as e:
                print(f"Failed: {e}")

if __name__ == "__main__":
    process_links()
