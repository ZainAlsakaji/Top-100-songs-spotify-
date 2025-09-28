
import requests
from bs4 import BeautifulSoup
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import os
from dotenv import load_dotenv

load_dotenv()



CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")
REDIRECT_URL = os.getenv("SPOTIFY_REDIRECT_URL")
users_id = os.getenv("SPOTIFY_USER_ID")

#Scrape 100 top songs
year=input("which year do you want to travel to? Type date in this format YYYY-MM-DD:")
YYYY=year[:4]
url="https://www.billboard.com/charts/hot-100/"
headers = {"User-Agent": "Mozilla/5.0"}
real_url=f'{url}{year}/'
response= requests.get(real_url, headers=headers)
webpage=response.text
soup=BeautifulSoup(webpage, "html.parser")
title=soup.select("li.o-chart-results-list__item h3#title-of-a-story")
songs=[song.getText().strip() for song in title ]
#print(songs)
#Get URI for top 100 songs
sp=spotipy.Spotify(
    auth_manager=SpotifyOAuth(
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        scope="playlist-modify-private",
        redirect_uri=REDIRECT_URL,
        username=users_id,
        show_dialog=True,
        cache_path="token.txt",
    )
)
user_id=sp.current_user()["id"]
uri_list=[]
for name in songs:
    query=f'track:{name} year:{YYYY}'
    results = sp.search(q=query, type="track", limit=1)

    try:
        uri = results["tracks"]["items"][0]["uri"]
        uri_list.append(uri)
    except IndexError:
        print("song not here. Skipped")
print(uri_list)
#add songs into spotify playlist
playlist=sp.user_playlist_create(user=user_id, public=False, name=year, collaborative=False)
playlist_id=playlist["id"]
for song_uri in uri_list:
    sp.playlist_add_items(playlist_id, [song_uri])
    print(f"Song with URI {song_uri} added to playlist {playlist_id}.")



