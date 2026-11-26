# THE MAIN FUNCTIONALITY WITHOUT THE WEBSITE
# Class function would be written in another file to make it usable for the actual program

from backend import get_header, tracklist, Album, Track
import json
from requests import get

def search_artist(prompt):
    artist_list = []
    headers = get_header()
    query_url = f"https://api.spotify.com/v1/search?q={prompt}&type=album%2Cartist&limit=2"

    result = get(query_url, headers=headers)
    json_result = json.loads(result.content)

    print("\nARTISTS:")
    for artist in json_result["artists"]["items"]:
        print(artist["name"])

    print()

    print("ALBUMS:")
    for album in json_result["albums"]["items"]:
        print(album["name"])

    query = input("\nChoose: ")

    for artist in json_result["artists"]["items"]:
        if query == artist["name"]:
            search_album(artist["id"])
        continue

    for album in json_result["albums"]["items"]:
        if query == album["name"]:
            album = Album(name=query, id=album["id"], artist=album["artists"][0]["name"], cover=album["images"][0]["url"], release=album["release_date"], total_tracks=album["total_tracks"])
            tracklist(album)

def search_album(id):
    headers = get_header()
    query_url = f"https://api.spotify.com/v1/artists/{id}/albums?include_groups=album%2C+single"

    result = get(query_url, headers=headers)
    json_result = json.loads(result.content)

    for album in json_result["items"]:
        print(album["name"])

    print()

    query = input("Choose: ")

    for album in json_result["items"]:
        if query == album["name"]:
            album = Album(name=query, id=album["id"], artist=album["artists"][0]["name"], cover=album["images"][0]["url"], release=album["release_date"], total_tracks=album["total_tracks"])
            tracklist(album)


search_artist("The Beatles")


