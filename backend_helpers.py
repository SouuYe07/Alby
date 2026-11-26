from dotenv import load_dotenv
from requests import get, post
from youtube_search import YoutubeSearch
import base64
import eyed3
import json
import os

def namer(prompt):
    result = ""
    for letter in prompt:
        if letter in ["\\", "/", "*", "?", "|", "<", ">"]:
            continue
        if letter.isascii():
            result += letter
    return result.strip()

def download_cover(url, path):
    response = get(url, stream=True)
    photo_path = f"{path}/cover_photo.jpeg"

    if response.status_code == 200:
        with open(photo_path, "wb") as f:
            for chunk in response.iter_content(1024):
                f.write(chunk)

    return(photo_path)

def geturl(artist, song, record):
    results = YoutubeSearch(f"{artist} {song} {record} \"Topic\"", max_results=1).to_dict()[0]["url_suffix"]
    url = "https://www.youtube.com/" + results
    return url

def metadata(album):
    artist = album.artist
    record = album.name
    
    for track in album.tracklist:
        print(track.path)

        audiofile = eyed3.load(str(track.path.resolve()))
        if audiofile is None:
            print(f"None {track.path}")
        
        if audiofile.tag is None:
            audiofile.initTag()

        audiofile.tag.artist = artist
        audiofile.tag.album = record
        audiofile.tag.title = track.name
        audiofile.tag.track_num = (track.track_number, album.total_tracks)
        
        with open(album.cover, "rb") as img:
            audiofile.tag.images.set(
                eyed3.id3.frames.ImageFrame.FRONT_COVER,
                img.read(),
                "image/jpeg"                               
            )
            
        audiofile.tag.save(version=eyed3.id3.ID3_V2_3)
    os.remove(album.cover)
    
def get_header():
    load_dotenv()
    client_id = os.getenv("CLIENT_ID")
    client_secret = os.getenv("CLIENT_SECRET")

    auth_string = client_id + ":" + client_secret
    auth_bytes = auth_string.encode("utf-8")
    auth_base64 = str(base64.b64encode(auth_bytes), "utf-8")

    url = "https://accounts.spotify.com/api/token"
    headers = {
        "Authorization": "Basic " + auth_base64,
        "Content-Type": "application/x-www-form-urlencoded"
    }
    data = {"grant_type": "client_credentials"}
    result = post(url, headers=headers, data=data)
    json_result = json.loads(result.content)
    token = json_result["access_token"]

    return{"Authorization": "Bearer " + token}