import os
import subprocess
from pedalboard import Pedalboard, PitchShift
from pedalboard.io import AudioFile


def pitch_shift_video(video_path: str, semitones: float) -> str:
  base_name = video_path.rsplit("/", 1)[0] + "/" + str(semitones) + "_" + video_path.rsplit("/", 1)[1].rsplit(".", 1)[0]
  input_wav = f"{base_name}_in_temp.wav"
  shifted_wav = f"{base_name}_out_temp.wav"
  final_mp4 = f"{base_name}.mp4"
  temp_mp4 = f"{base_name}_final_temp.mp4"

  # Extract audio to standard PCM WAV via ffmpeg
  subprocess.run(
      ["ffmpeg", "-y", "-i", video_path, "-vn", "-acodec", "pcm_s16le", input_wav],
      check=True,
      stdout=subprocess.DEVNULL,
      stderr=subprocess.DEVNULL,
  )

  # Load the WAV file into Pedalboard
  board = Pedalboard([PitchShift(semitones=semitones)])
  with AudioFile(input_wav) as f:
    audio = f.read(f.frames)
    samplerate = f.samplerate

  shifted_audio = board(audio, samplerate)

  with AudioFile(shifted_wav, "w", samplerate, shifted_audio.shape[0]) as f:
    f.write(shifted_audio)

  # Mux the H.264 video stream with the new AAC audio
  subprocess.run(
      [
          "ffmpeg",
          "-y",
          "-i",
          video_path,
          "-i",
          shifted_wav,
          "-c:v",
          "copy",
          "-c:a",
          "aac",
          "-b:a",
          "192k",
          "-map",
          "0:v:0",
          "-map",
          "1:a:0",
          "-shortest",
          temp_mp4,
      ],
      check=True,
      stdout=subprocess.DEVNULL,
      stderr=subprocess.DEVNULL,
  )

  # Clean up temp files and overwrite original
  for f in (input_wav, shifted_wav):
    if os.path.exists(f):
      os.remove(f)

  if video_path != final_mp4 and os.path.exists(video_path):
    os.remove(video_path)

  os.replace(temp_mp4, final_mp4)
  return final_mp4
