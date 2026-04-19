from googleapiclient.discovery import build

API_KEY = "AIzaSyDdk_XbRfc4E23J0Z5kl8c2reUgZ46BJCc"

try:
    yt = build('youtube', 'v3', developerKey=API_KEY)
    r = yt.videos().list(part='snippet,statistics', id='dQw4w9WgXcQ', maxResults=1).execute()
    
    if r.get('items'):
        item = r['items'][0]
        title = item['snippet']['title']
        channel = item['snippet']['channelTitle']
        comments = item['statistics'].get('commentCount', '0')
        print("=" * 50)
        print("API Key VALID!")
        print("=" * 50)
        print(f"Test Video: {title}")
        print(f"Channel: {channel}")
        print(f"Comments: {comments}")
        print("=" * 50)
    else:
        print("API Key valid but no data returned")
except Exception as e:
    print(f"ERROR: {e}")
