## FILE CONTAINING ALL USABLE CODE FOR THE FRONT END
from backend_helpers import namer, download_cover, geturl, metadata, get_header
from pathlib import Path
from pytubefix import YouTube
from requests import get
import json
import os
import subprocess

class Artist:
    def __init__(self, json):        
        for index, album in enumerate(json["items"]):
            name = album["name"]
            id = album["id"]
            cover = album["images"][0]["url"] if album["images"][0] else "static/NotFound.png"
            
            setattr(self, f"name{index}", name)
            setattr(self, f"id{index}", id)
            setattr(self, f"cover{index}", cover)
            setattr(self, "amount", index)

    def __repr__(self):
        return f"Artist {self.name1} {self.id1} {self.cover1}"

class Search:
    def __init__(self, json):
        for index, artist in enumerate(json["artists"]["items"]):
            name = artist["name"]
            profile = artist["images"][0]["url"] if artist["images"] else "static/NotFound.png"
            id = artist["id"]
            
            setattr(self, f"artist{index + 1}", name)
            setattr(self, f"profile{index + 1}", profile)
            setattr(self, f"artistId{index + 1}", id)
            
        for index, record in enumerate(json["albums"]["items"]):
            album = record["name"]
            cover = record["images"][0]["url"] if record["images"] else "static/NotFound.jpg"
            albumId = record["id"]
            
            setattr(self, f"album{index + 1}", album)
            setattr(self, f"cover{index + 1}", cover)
            setattr(self, f"albumId{index + 1}", albumId)  
          
class Album:
    def __init__(self, json, disc_total=1):
        self.name = namer(json["name"])
        self.id = json["id"]
        self.artist = namer(json["artists"][0]["name"])

        foldername = self.name
        folder = Path("downloads") / foldername
        print("Trying to create:", folder)

        try:
            folder.mkdir(parents=True, exist_ok=True)
            print("Folder created.")
            
        except Exception as e:
            print("Failed to create folder:", e)


        coverpath = download_cover(json["images"][0]["url"], folder)

        self.coverurl = json["images"][0]["url"]
        self.cover = coverpath
        self.release = json["release_date"]
        self.total_tracks = json["total_tracks"]
        self.disc_total = disc_total
        self.tracklist = []
        self.directory = folder

    def __repr__(self):
        return f"Album({self.name}, {self.id}, {self.artist}, {self.cover}, {self.release}, {self.total_tracks}, {self.disc_total})"

    def add_to_tracklist(self, track):
        self.tracklist.append(track)

class Track:
    def __init__(self, name, album_json):
        self.name = namer(name)
        self.artist = namer(album_json.artist)
        self.cover = album_json.cover
        self.track_number = None
        self.disc_number = album_json.disc_total
        self.path = None

    def __repr__(self):
        return f"Track({self.name}, {self.artist}, {self.cover}, {self.track_number}, {self.disc_number})\n"

def get_album(id):
    headers = get_header()
    query_url = f"https://api.spotify.com/v1/albums/{id}"

    result = get(query_url, headers=headers)
    json_result = json.loads(result.content)
    return json_result

# Searches Artist and Album from user prompt
def search_prompt(prompt):
    headers = get_header()
    query_url = f"https://api.spotify.com/v1/search?q={prompt}&type=album%2Cartist&limit=4"

    result = get(query_url, headers=headers)
    json_result = json.loads(result.content)
    return json_result

# Takes Artist id from user selection and returns discography
def search_album(id):
    headers = get_header()
    query_url = f"https://api.spotify.com/v1/artists/{id}/albums?include_groups=album%2C+single"

    result = get(query_url, headers=headers)
    json_result = json.loads(result.content)
    return json_result

# Takes album class as input and returns album with tracklist
def get_tracklist(album):
    id = album.id

    headers = get_header()
    query_url = f"https://api.spotify.com/v1/albums/{id}/tracks"

    result = get(query_url, headers=headers)
    json_result = json.loads(result.content)

    for index, track in enumerate(json_result["items"], start=1):
        song = Track(track["name"], album)
        song.track_number = index

        if track["disc_number"] > album.disc_total:
            album.disc_total = track["disc_number"]

        song.disc_number = album.disc_total

        album.add_to_tracklist(song)

    return album

# Downloads album and embeds it's metadata
def download(album):
    record = album.name
    artist = album.artist

    output_path=album.directory

    for track in album.tracklist:
        song = track.name
        url = geturl(artist, song, record)
        temp = f"{song}.m4a"

        yt = YouTube(url)

        ys = yt.streams.get_audio_only()
        ys.download(output_path=output_path, filename=temp)

        filepath = output_path / f"{song}.mp3"
        temp_path = output_path / temp
        
        subprocess.run(["ffmpeg", "-y", "-i", str(temp_path), str(filepath)])
        os.remove(temp_path)
        
        track.path = filepath
        
    metadata(album)    
