"""Napisy do filmu: python napisy.py film.mp4 [--wypal] [--slowa 3] [--jezyk pl] [--model small]"""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def czas(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def transkrybuj(film, srt, a):
    import numpy as np
    from faster_whisper import WhisperModel

    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(film), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    segmenty = model.transcribe(np.frombuffer(raw, np.float32), language=a.jezyk, word_timestamps=True)[0]
    grupy, g = [], []
    for w in (w for s in segmenty for w in s.words):
        if g and (len(g) >= a.slowa or w.start - g[-1].end > 0.4 or g[-1].word.strip().endswith((".", "?", "!"))):
            grupy.append(g)
            g = []
        g.append(w)
    if g:
        grupy.append(g)
    if not grupy:
        sys.exit("Nie rozpoznano mowy.")
    srt.write_text("".join(
        f"{i}\n{czas(g[0].start)} --> {czas(g[-1].end)}\n{''.join(w.word for w in g).strip()}\n\n"
        for i, g in enumerate(grupy, 1)), encoding="utf-8")
    print(f"Zapisano {srt} ({len(grupy)} napisów)")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("film", type=Path)
    p.add_argument("--wypal", action="store_true")
    p.add_argument("--slowa", type=int, default=3)
    p.add_argument("--jezyk", default="pl")
    p.add_argument("--model", default="small", help="nazwa modelu lub folder z modelem")
    a = p.parse_args()
    film = a.film.resolve()
    srt = film.with_suffix(".srt")
    if not film.is_file():
        sys.exit(f"Brak pliku: {film}")
    if not srt.exists():
        transkrybuj(film, srt, a)
    elif not a.wypal:
        sys.exit(f"{srt} już istnieje, nie nadpisuję.")
    if a.wypal:
        wynik = film.with_name(film.stem + "_napisy.mp4")
        if wynik.exists():
            sys.exit(f"{wynik} już istnieje, nie nadpisuję.")
        # ścieżka w filtrze ffmpeg psuje się na Windows, więc kopia o prostej nazwie w folderze tymczasowym
        with tempfile.TemporaryDirectory() as d:
            shutil.copy(srt, Path(d) / "n.srt")
            styl = "Fontname=Arial,Bold=1,Fontsize=14,Outline=2,Alignment=2,MarginV=80"
            subprocess.run(["ffmpeg", "-v", "error", "-i", str(film), "-vf", f"subtitles=n.srt:force_style='{styl}'",
                            "-c:a", "copy", str(wynik)], cwd=d, check=True)
        print(f"Zapisano {wynik}")


if __name__ == "__main__":
    main()
