import gspread
from oauth2client.service_account import ServiceAccountCredentials
import yt_dlp
import os

# הגדרות
SCOPE = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
CREDS_FILE = 'service_account.json' # זה השם של הקובץ שהורדת מגוגל
SHEET_ID = '1UiVvouxl9SafqhqhqLZ9BM0xlUDLVnPVLzh2iLz3GhaKg'

def get_links():
    creds = ServiceAccountCredentials.from_json_keyfile_name(CREDS_FILE, SCOPE)
    client = gspread.authorize(creds)
    sheet = client.open_by_key(SHEET_ID).sheet1
    return sheet.get_all_values() # פה נצטרך לעשות לוגיקה שתביא רק שורות חדשות

def download_and_upload(url):
    # הורדה
    ydl_opts = {'format': 'best', 'outtmpl': 'video.mp4'}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    
    # העלאה (פה נוסיף קוד של Drive API)
    print(f"Downloaded {url}")
    os.remove('video.mp4')

if __name__ == "__main__":
    print("Bot is checking for new links...")
    # כאן נריץ את ה-Loop
