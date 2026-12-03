---
name: napisy-do-rolki
description: Tworzy plik z napisami (SRT) z nagrania i opcjonalnie wypala je w filmie, po kilka słów naraz. Użyj, gdy użytkownik chce napisy do rolki.
---

# Napisy do rolki

Wymaga: Python 3.10+, `ffmpeg`, `pip install faster-whisper numpy`. Przy pierwszym uruchomieniu pobiera się model.

1. Uruchom skrypt `napisy.py` z folderu tego skilla: `python napisy.py film.mp4` (powstanie `film.srt`).
2. Pokaż tekst użytkownikowi i popraw błędy rozpoznawania. Nazwy własne sprawdź zawsze.
3. Po akceptacji: `python napisy.py film.mp4 --wypal` (z poprawionego `film.srt` powstanie `film_napisy.mp4`).
4. Obejrzyj kilka klatek: napisy nie mogą zasłaniać twarzy ani dolnego paska aplikacji.

Skrypt nie nadpisuje istniejących plików.
