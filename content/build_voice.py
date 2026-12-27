"""Record Maëlle's voice for every post, once, with the free Kokoro model.

    python content/build_voice.py            # posts that have no recording yet
    python content/build_voice.py --day 3    # redo one post

Run it after adding posts, then commit content/voice/. The daily job only plays the saved
recordings, so it never needs the model. Needs Python 3.10 to 3.12, ffmpeg and:
    pip install kokoro==0.9.4 soundfile
The model (about 330 MB) downloads from huggingface.co/hexgrad/Kokoro-82M on first use.
"""
import argparse, json, pathlib, re, subprocess, tempfile

import numpy as np
import soundfile as sf
from kokoro import KPipeline

HERE = pathlib.Path(__file__).resolve().parent
VOICE = HERE / "voice"
TIMING = VOICE / "timing.json"      # seconds at which the example starts, per day
RATE = 24000
# Written forms the voice should read out differently. It garbles "Carrément" before a "!".
SPOKEN = {"19h": "dix-neuf heures", "Carrément !": "Carrément."}


def silence(seconds):
    return np.zeros(int(RATE * seconds), "float32")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--day", type=int)
    a = ap.parse_args()
    VOICE.mkdir(exist_ok=True)
    timing = json.loads(TIMING.read_text()) if TIMING.exists() else {}
    voice = KPipeline("f", repo_id="hexgrad/Kokoro-82M")

    def say(text, speed):
        for written, spoken in SPOKEN.items():
            text = text.replace(written, spoken)
        audio = np.concatenate([r.audio.numpy() for r in voice(text, voice="ff_siwis", speed=speed)])
        loud = np.where(abs(audio) > 0.01)[0]
        return audio[max(0, loud[0] - 1200):loud[-1] + 2400]

    for post in json.loads((HERE / "posts.json").read_text(encoding="utf-8")):
        day = post["day"]
        out = VOICE / f"day-{day:03d}.mp3"
        if a.day != day and (a.day or out.exists()):
            continue
        # The phrase, the phrase slowly, then the example ("—" separates two speakers).
        intro = [silence(0.5), say(post["fr"], 0.95), silence(0.8), say(post["fr"], 0.8), silence(0.9)]
        example = []
        for line in re.split(r"\s*—\s*", post["example_fr"]):
            example += [say(line, 0.95), silence(0.35)]
        audio = np.concatenate(intro + example + [silence(1.2)])
        audio *= 0.8 / abs(audio).max()
        with tempfile.TemporaryDirectory() as tmp:
            wav = pathlib.Path(tmp) / "voice.wav"
            sf.write(wav, audio, RATE)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-b:a", "96k", str(out)], check=True)
        timing[str(day)] = round(sum(map(len, intro)) / RATE, 2)
        TIMING.write_text(json.dumps(timing, indent=1) + "\n")
        print(out)


if __name__ == "__main__":
    main()
