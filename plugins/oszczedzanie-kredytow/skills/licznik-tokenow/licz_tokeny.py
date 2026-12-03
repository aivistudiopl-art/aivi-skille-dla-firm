"""Sumuje tokeny z lokalnych logów Claude Code (tylko odczyt, tylko liczniki)."""
import collections
import json
import os
import sys
from pathlib import Path

KLUCZE = ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
NAZWY = ("wejście", "odpowiedzi", "zapis do pamięci podręcznej", "odczyt z pamięci podręcznej")


def fmt(n):
    return f"{n:,}".replace(",", " ")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    folder = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
    wpisy = {}
    for plik in folder.rglob("*.jsonl"):
        with open(plik, encoding="utf-8", errors="ignore") as fh:
            for i, linia in enumerate(fh):
                if '"usage"' not in linia:
                    continue
                try:
                    d = json.loads(linia)
                    m = d.get("message") or {}
                    u = m.get("usage")
                except (ValueError, AttributeError):
                    continue
                if not isinstance(u, dict):
                    continue
                klucz = (m.get("id") or f"{plik}:{i}", d.get("requestId"))
                wiersz = ((d.get("timestamp") or "")[:10], m.get("model", "?"), [u.get(k) or 0 for k in KLUCZE])
                if klucz not in wpisy or sum(wiersz[2]) > sum(wpisy[klucz][2]):
                    wpisy[klucz] = wiersz
    if not wpisy:
        print(f"Brak danych w {folder}")
        return
    daty = sorted(w[0] for w in wpisy.values() if w[0])
    if daty:
        print(f"Okres: {daty[0]} - {daty[-1]}")
    suma = [sum(w[2][i] for w in wpisy.values()) for i in range(4)]
    print(f"Razem tokenów: {fmt(sum(suma))}")
    for nazwa, ile in zip(NAZWY, suma):
        print(f"  {nazwa}: {fmt(ile)}")
    modele = collections.Counter()
    for _, model, v in wpisy.values():
        modele[model] += sum(v)
    print("Modele:")
    for model, ile in modele.most_common():
        if ile:
            print(f"  {model}: {fmt(ile)}")


if __name__ == "__main__":
    main()
