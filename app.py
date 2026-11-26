from flask import Flask, render_template, request, session
from backend import Search, search_prompt, Artist, search_album, get_tracklist, Album, get_album, download
import json

app = Flask(__name__)
app.secret_key = "RODPOEWPOW#PO@I#$_)C_)EWI)I$@_)#_)WOWNT"


@app.route("/")
def index():
    session.clear
    return render_template("home.html")

@app.route("/search")
def search():
    session.clear
    q = request.args.get("q")
    if q:
        results = Search(search_prompt(q))
        return render_template("searched.html", results=results, query=q)
    else:
        return render_template("search.html")
    
@app.route("/artist")
def artist():
    session.clear
    q = request.args.get("q")
    results = Artist(search_album(q))
    name = request.args.get("name")
    cover = request.args.get("cover")
    return render_template("artist.html", results=results, name=name, cover=cover)
    
@app.route("/tracklist", methods=["GET", "POST"])
def show_tracklist():
    if request.method == "POST":
        album_results = Album(get_album(session["id"]))
        tracklist = get_tracklist(album_results)
        session.clear
        download(album_results)
        return render_template("downloaded.html")
    
    else:
        id = request.args.get("q")
        print(id)
        album_results = Album(get_album(id))
        tracklist = get_tracklist(album_results)
        session["id"] = id
        return render_template("tracklist.html", album_results=album_results, tracklist=tracklist)