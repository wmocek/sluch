# Kształcenie słuchu – ćwiczenia

Interaktywna strona do nauki dwóch utworów z lekcji kształcenia słuchu:
**wystukiwanie rytmu** i **nazywanie dźwięków solmizacją**. Działa w przeglądarce
na telefonie, tablecie i komputerze. Nie wymaga instalacji ani konta.

![Zrzut ekranu](zrzut-ekranu.png)

## Co jest w środku

| Tryb | Co robi |
|---|---|
| **Słuchaj** | Gra melodię i podświetla nuty. Pod nutami są nazwy (do re mi) i sylaby rytmu (ta, ti, ta–a). Do tego nagrania z lekcji ze zmianą prędkości. |
| **Stukaj** | Odlicza takt, potem dziecko stuka rytm albo puls. Każda nuta zmienia kolor według trafienia, na koniec są gwiazdki i wskazówka. |
| **Nazywaj** | Miga zaznaczona nuta, dziecko wybiera jej nazwę albo mówi ją na głos („sol”, „mi”…), bo strona rozpoznaje mowę. Błędne nuty wracają po chwili. Liczony jest też czas odpowiedzi. |
| **Razem** | Dziecko śpiewa nazwy w rytmie i stuka puls. Z włączonym mikrofonem strona sprawdza wysokość każdej zaśpiewanej nuty i koloruje ją na zielono, żółto albo czerwono. Podpowiedzi można stopniowo chować. |

Dodatkowo: wybór fragmentu (po 4 takty), regulacja tempa, metronom brzmiący jak
stuknięcie palcem i plan ćwiczeń na 10 minut dziennie. Postęp (gwiazdki) zapisuje
się lokalnie w przeglądarce.

Utwory:
1. Melodia ludowa, 3/4
2. J. Haydn, Andante z Symfonii nr 94 „Z uderzeniem w kotły” (fragment), 2/4

### Mikrofon

- **Sprawdzanie śpiewu (Razem):** rozpoznawanie wysokości dźwięku (algorytm YIN) działa w całości w przeglądarce, nic nie jest wysyłane ani nagrywane. Oktawa nie ma znaczenia. Liczy się nazwa dźwięku, a tolerancja wynosi mniej więcej ćwierć tonu. Melodia wyłącza się wtedy automatycznie, chyba że dziecko ma słuchawki.
- **Odpowiadanie głosem (Nazywaj):** korzysta z rozpoznawania mowy wbudowanego w przeglądarkę (Chrome, Edge, Safari). Chrome przesyła przy tym dźwięk do usługi rozpoznawania Google. W Firefoksie ta opcja jest niedostępna.
- Mikrofon wymaga strony otwartej przez https, więc GitHub Pages działa. Przy pierwszym użyciu przeglądarka zapyta o zgodę.

### Uwagi od użytkowników

Sekcja „Uwagi” wysyła wiadomości na mocek.w@gmail.com przez darmową usługę [FormSubmit](https://formsubmit.co), bez serwera i bez logowania.
**Przy pierwszej wysłanej uwadze FormSubmit przyśle na ten adres e-mail aktywacyjny. Trzeba w nim kliknąć „Activate Form”**, inaczej kolejne uwagi nie dotrą.
Jeśli wysyłka się nie uda, strona proponuje gotowego maila z treścią uwagi.

## Publikacja na GitHub Pages

```bash
git init
git add .
git commit -m "Ćwiczenia z kształcenia słuchu"
git branch -M main
git remote add origin https://github.com/wmocek/sluch.git
git push -u origin main
```

Potem na GitHubie: **Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch: `main`, folder `/ (root)` → Save**.
Po minucie strona będzie pod adresem `https://wmocek.github.io/sluch/`.

Plik `.nojekyll` wyłącza przetwarzanie Jekyll, dzięki czemu wszystkie pliki są serwowane bez zmian.

## Uruchomienie lokalne

Strona to statyczny HTML. Wystarczy dowolny serwer, np.:

```bash
python3 -m http.server 8000
# otwórz http://localhost:8000
```

(Otwarcie `index.html` bezpośrednio z dysku też zadziała, ale niektóre przeglądarki blokują wtedy nagrania audio.)

## Struktura

```
index.html                 cała aplikacja (HTML + CSS + JS)
vendor/abcjs-basic-min.js  zapis nutowy (abcjs 6.4.4, MIT)
audio/ttt1.mp3, ttt2.mp3   nagrania z lekcji
druk-3d/                   zabawki do druku 3D (STL + skrypty)
```

### Jak dodać nowy utwór

W `index.html` znajdź obiekt `PIECES`. Każdy takt to napis z nutami w formacie
`wysokość/wartość`, np. `'c4/e d4/e e4/q f4/q'`:

- wysokość: `c4` = c¹ (do), `c5` = c² (do), `f#4` = fis¹ (fa♯), `r` = pauza
- wartość: `h` półnuta, `q` ćwierćnuta, `e` ósemka, `de` ósemka z kropką, `s` szesnastka
- przedrostek `.` = staccato, `(` i `)` = łuk

## Druk 3D

W folderze `druk-3d/` są dwie zabawki, które uzupełniają stronę. Wszystkie części drukują się bez podpór
(projektowane pod Bambu Lab X1C, pasują na każdy stół od 160 mm wzwyż):

- **Klocki rytmiczne**: długość klocka odpowiada czasowi trwania nuty, a podstawki mają takty 2/4 i 3/4.
  Służą do układania rytmu z nut i dyktand rytmicznych.
- **Koło solmizacji**: po obróceniu gałki w okienku na pięciolinii pojawia się nuta. Odpowiedź
  widać na spodzie.

Szczegóły druku są w plikach `CZYTAJ_MNIE.txt` w każdym folderze. Modele można
wygenerować ponownie skryptami z `druk-3d/skrypty`:

```bash
pip install manifold3d trimesh shapely matplotlib
python3 druk-3d/skrypty/klocki.py
python3 druk-3d/skrypty/kolo.py   # potrzebuje czcionki z kluczem wiolinowym, np. FreeSerif (CLEF_FONT=...)
```

## Licencja

Kod: MIT (plik `LICENSE`). Biblioteka abcjs: MIT. Utwory: melodia ludowa i J. Haydn
należą do domeny publicznej.
