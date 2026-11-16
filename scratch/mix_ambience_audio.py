import os
import subprocess
import imageio_ffmpeg

ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
audio_dir = r"storage/christmas_ambience/audio"

carol1 = os.path.abspath(os.path.join(audio_dir, "Silent_Night_(Kevin_MacLeod)_(ISRC_USUAN1100075).oga"))
carol2 = os.path.abspath(os.path.join(audio_dir, "Deck_the_Halls_A_(Kevin_MacLeod)_(ISRC_USUAN1100263).oga"))
carol3 = os.path.abspath(os.path.join(audio_dir, "Oh_Holy_Night_(Kevin_MacLeod)_(ISRC_USUAN1100127).oga"))
fire_sfx = os.path.abspath(os.path.join(audio_dir, "fireplace_ambience_loop.wav"))

# 1. Create piano playlist concat list
concat_list = os.path.join(audio_dir, "piano_playlist.txt")
with open(concat_list, "w", encoding="utf-8") as f:
    f.write(f"file '{carol1}'\n")
    f.write(f"file '{carol2}'\n")
    f.write(f"file '{carol3}'\n")

piano_full = os.path.join(audio_dir, "piano_full_10min.wav")
print("Concatenating 10-minute piano carols...")
subprocess.run([
    ffmpeg, "-y",
    "-f", "concat", "-safe", "0", "-i", concat_list,
    "-c:a", "pcm_s16le", "-ar", "44100",
    piano_full
], check=True)

# 2. Mix with looping fireplace ambience
master_audio = os.path.join(audio_dir, "christmas_ambience_master_10min.wav")
print("Mixing piano carols with looping fireplace crackle...")
subprocess.run([
    ffmpeg, "-y",
    "-i", piano_full,
    "-stream_loop", "-1", "-i", fire_sfx,
    "-filter_complex",
    "[0:a]volume=1.0[piano];[1:a]volume=0.35[fire];[piano][fire]amix=inputs=2:duration=first:dropout_transition=3[out]",
    "-map", "[out]",
    "-c:a", "pcm_s16le", "-ar", "44100",
    master_audio
], check=True)

size_mb = os.path.getsize(master_audio) / (1024 * 1024)
print(f"Master Audio Ready: {master_audio} ({size_mb:.2f} MB)")

