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
            print(f"Requesting download for: {url}")
            
            # שימוש ב-API של Cobalt להורדה
            cobalt_url = "https://api.cobalt.tools/api/json"
            headers = {"Accept": "application/json", "Content-Type": "application/json"}
            payload = {"url": url, "vCodec": "h264"}
            
            response = requests.post(cobalt_url, json=payload, headers=headers).json()
            
            if response.get("status") == "tunnel":
                video_url = response["url"]
                # הורדת הוידאו לזיכרון
                video_data = requests.get(video_url).content
                
                # העלאה ישירה לדרייב מהזיכרון
                file_metadata = {'name': 'video.mp4', 'parents': [os.environ['FOLDER_ID']]}
                media = MediaIoBaseUpload(io.BytesIO(video_data), mimetype='video/mp4', resumable=True)
                drive_service.files().create(body=file_metadata, media_body=media).execute()
                
                sheet.update_cell(i + 1, 3, "Done")
                print(f"Successfully uploaded: {url}")
            else:
                print(f"Error from API: {response}")
                sheet.update_cell(i + 1, 3, "Error")

if __name__ == "__main__":
    process_links()
