# System Kontroli Jakości Owoców

Projekt prostego systemu wizyjnego opartego na YOLOv8. Służy do automatycznego sortowania i klasyfikacji owoców (świeże vs zepsute). Aplikacja działa w tle i po wykryciu nowego zdjęcia w folderze zrzutu automatycznie je ocenia i przenosi do odpowiedniego katalogu.

## Wymagania

Kod był pisany i testowany na systemie Windows. Do odpalenia potrzebujesz Pythona (najlepiej 3.9 lub nowszego).

Paczki zainstalujesz komendą:
```bash
pip install -r requirements.txt
```
*Uwaga: Jeśli masz kartę graficzną NVIDIA, polecam najpierw doinstalować paczki `torch` i `torchvision` w wersji z obsługą CUDA (bezpośrednio ze strony PyTorcha). Przyspieszy to znacznie działanie modelu i ewentualne dotrenowywanie.*

## Główne pliki

- `gui.py` - interfejs graficzny. Tutaj odpala się cały system i można ręcznie wrzucać zdjęcia do podglądu.
- `sorter.py` - główna logika (watchdog). Obserwuje folder wejściowy, przepuszcza klatki przez model i rozdziela na podkatalogi.
- `trenuj.py` - mały skrypt konfiguracyjny do odpalania nauki na własnym zbiorze zdjęć.

## Jak uruchomić

Wystarczy wejść do katalogu z projektem w terminalu i odpalić interfejs:

```bash
python gui.py
```

Przy pierwszym uruchomieniu skrypt sam utworzy sobie potrzebne foldery (`_INBOX_`, `OWOCE_SWIEZE`, `OWOCE_ZGNITE`). Żeby przetestować działanie w czasie rzeczywistym, wystarczy wcisnąć START w oknie programu i skopiować jakieś zdjęcie do folderu `_INBOX_`.
