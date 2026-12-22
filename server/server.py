import os
import subprocess
import uvicorn

from configparser import ConfigParser
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from glob import glob
from pydantic import BaseModel

from utils import pitch_shift_video



class SongRequest(BaseModel):
    song_id : str
    pitch: int = 0

app = FastAPI()

origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

config = ConfigParser()
config.read(os.path.dirname(__file__) + "/config.ini")
cfg = config["DEFAULT"]

use_online_mode = cfg["online_mode"] == "1"
temp_videos = cfg["temp_videos_path"]

memory_db = {"songs" : []}

if not use_online_mode:
    songs = \
        glob(cfg["songs_path"] + "*.webm") +\
        glob(cfg["songs_path"] + "*.mp4") +\
        glob(cfg["songs_path"] + "*.mkv") +\
        glob(cfg["songs_path"] + "*.wmv")

    if len(songs) < 1:
        raise Exception("No songs found, check if your songs_path in config.ini is configured correctly.")

    for indx, song in enumerate(songs):
        obj = {
            "path" : song,
            "name" : song.replace(cfg["songs_path"], "").rsplit('.', 1)[0].rsplit('[', 1)[0],
            "id" : indx
        }
        memory_db["songs"].append(obj)
        del obj

    print("Loaded " + str(len(memory_db["songs"])) + " songs.")


@app.get("/available_songs")
def get_available_songs():
    try:
        return memory_db["songs"]
    except Exception as e:
        print(e)
        return 400

@app.get("/queue")
def get_queue():
    try:
        queue_file = open(cfg["queue_path"], "r")
        queue_raw = queue_file.read()
        queue_file.close()
        if not use_online_mode:
            queue = [int(x) for x in queue_raw.split('\n') if x != '']
            songs_in_queue = []
            for song_id in queue:
                songs_in_queue.append(list(filter(lambda x: x['id'] == song_id, memory_db['songs']))[0])
            return songs_in_queue
        else:
            temp_video_files = glob(temp_videos + "*.*")
            queue = list(map(
                lambda id: list(filter(
                    lambda y: id in y,
                    temp_video_files
                ))[0].split(id, 1)[-1].rsplit(".", 1)[0],
                [x for x in queue_raw.split('\n') if x != '']
            ))
            return queue
    except Exception as e:
        print(e)
        return 400

@app.get("/current_song")
def get_current_song():
    try:
        current_song_file = open(cfg["current_song_path"], "r")
        current_song_id = current_song_file.read()
        current_song_file.close()
        if current_song_id == "":
            return ""
        else:
            if not use_online_mode:
                try:
                    current_song_id = int(current_song_id)
                    return (list(filter(lambda x: x['id'] == current_song_id, memory_db['songs']))[0])
                except Exception as e:
                    print(e)
                    return 400
            else:
                return current_song_id
    except Exception as e:
        print(e)
        return 400

@app.post("/add_to_queue")
def add_to_queue(song: SongRequest):
    song_id = song.song_id
    pitch = song.pitch
    try:
        if not use_online_mode:
            queue_file = open(cfg["queue_path"], "a")
            queue_file.write(str([x["id"] for x in memory_db["songs"] if x["id"] == int(song_id)][-1]) + "\n")
            queue_file.close()
        else:
            if not os.path.isdir(temp_videos):
                os.mkdir(temp_videos)
            result = subprocess.run([
                "yt-dlp",
                "--remote-components", "ejs:github", 
                song_id,
                "-f", "bv*[height<=720][vcodec^=avc]+ba[acodec^=mp4a]/b[height<=720][ext=mp4]/bv*[height<=720]+ba",
                "--merge-output-format", "mp4",
                "-o", temp_videos + "%(id)s %(title)s.%(ext)s",
                "--print", "after_move:filepath",
                "--no-simulate"
                ],
                capture_output=True,
                text=True,
                check=True
            )

            if pitch != 0:
                downloaded_file = result.stdout.strip()
                shifted_file = pitch_shift_video(downloaded_file, pitch)
                queue_file = open(cfg["queue_path"], "a")
                queue_file.write(str(pitch) + "_" + song_id.rsplit('/', 1)[-1] + "\n")
                queue_file.close()
            else:
                queue_file = open(cfg["queue_path"], "a")
                queue_file.write(song_id.rsplit('/', 1)[-1] + "\n")
                queue_file.close()

        return 200
    except Exception as e:
        print(e)
        return 400

@app.get("/skip_button")
def skip():
    try:
        skip_file = open(cfg["skip_path"], "w")
        skip_file.write("1")
        skip_file.close()
        return 200
    except Exception as e:
        print("Error writing skip file 1:", e)
        return 400

@app.get("/using_online_mode")
def using_online_mode():
    try:
        return use_online_mode
    except Exception as e:
        print(e)
        return 400

uvicorn.run(app, host="0.0.0.0", port=int(cfg["port"]))
