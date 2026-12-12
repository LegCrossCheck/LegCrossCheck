from faster_whisper import WhisperModel
import json, glob, sys

m = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=6)
for key, extension in [("yuhao", "mov"), ("kevin", "kevin.m4a"), ("tong", "tong.m4a")]:
    if sys.argv[1:] and key not in sys.argv[1:]:
        continue
    s, _ = m.transcribe(
        glob.glob("sources_for_demo/" + ("*.mov" if key == "yuhao" else extension))[0],
        word_timestamps=True,
        beam_size=3,
    )
    words = []
    for a in s:
        print(a.start, a.text, flush=True)
        words.extend([w.start, w.end, w.word.strip()] for w in a.words)
    json.dump(words, open("video/timing/" + key + ".json", "w"), indent=1)
