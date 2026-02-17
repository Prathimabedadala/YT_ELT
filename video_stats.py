import requests
import json
from dotenv import load_dotenv
import os

load_dotenv(dotenv_path='./.env')
maxResults=50
API_KEY= os.getenv("API_KEY")
CHANNEL_HANDLE='MrBeast'

def fetch_channel_playlist_id():
    try:
        url=  F'https://youtube.googleapis.com/youtube/v3/channels?part=ContentDetails&forHandle={CHANNEL_HANDLE}&key={API_KEY}'

        resp = requests.get(url)
        resp.raise_for_status()
        print(resp)

        data = resp.json()
        # i=json.dumps(data,indent=4)
        channel_playlist_id= data["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        return channel_playlist_id
    except requests.exceptions.RequestException as e:
        raise e
    
def get_video_ids(playlistId):
    video_ids=[]
    pageToken=None
    print(playlistId)
    url = f"https://youtube.googleapis.com/youtube/v3/playlistItems?part=ContentDetails&maxResults={maxResults}&playlistId={playlistId}&key={API_KEY}"
    try:
        while True:
            reqUrl = url
            if pageToken:
                reqUrl += f"&pageToken={pageToken}"
            response = requests.request("GET", reqUrl)
            data = response.json()
            for item in data.get('items',[]):
                video_id =item['contentDetails']['videoId']
                video_ids.append(video_id)
            pageToken = data.get('nextPageToken')

            if not pageToken:
                break
        return video_ids
    except requests.exceptions.RequestException as e:
        raise e



def extract_video_data(video_ids):
    extracted_data = []
    def batch_list(video_ids,batch_size):
        for video_id in range(0, len(video_ids), batch_size):
            yield video_ids[video_id:video_id + batch_size]
    try:
        for batch in batch_list(video_ids, maxResults):
            video_ids_str = ','.join(batch)
            print(video_ids_str)
            url =f"https://youtube.googleapis.com/youtube/v3/videos?part=snippet,contentDetails,statistics&id={video_ids_str}&key={API_KEY}"
            response = requests.request("GET", url)
            response.raise_for_status()
            data = response.json()
            for item in data.get('items', []):
                video_id = item['id']
                snippet = item['snippet']
                contentDetails = item['contentDetails']
                view_count = item['statistics'].get('viewCount',None)
                like_count = item['statistics'].get('likeCount',None)
                comment_count = item['statistics'].get('commentCount',None)
                extracted_data.append({
                    'video_id': video_id,
                    'title': snippet['title'],
                    "publishedAt": snippet['publishedAt'],
                    "duration": contentDetails['duration'],
                    'view_count': view_count,
                    'like_count': like_count,
                    'comment_count': comment_count
                })
        return extracted_data
    except requests.exceptions.RequestException as e:
        raise e
from datetime import date
def save_to_json(extracted_data):
    file_path= f"./data/YT_data_{date.today()}.json"
    with open(file_path, 'w',encoding='utf-8') as json_file:
        json.dump(extracted_data, json_file, indent=4,ensure_ascii=False)

if __name__ == "__main__":
    playlistId =fetch_channel_playlist_id()
    video_ids= get_video_ids(playlistId)
    video_data= extract_video_data(video_ids)
    save_to_json(video_data)
    # print(extract_video_data(video_ids))