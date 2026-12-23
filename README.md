# Meine Nachrichten

Tägliches Börsen-Briefing – **https://nachrichten.kompassapps.de**

Die Seite wird automatisch von Claude befüllt: jeden Morgen (Mo–Fr 7:45 Uhr, Sa/So 8:36 Uhr) und zusätzlich Mo–Fr um 20 Uhr mit einer Abend-Ausgabe.
Die Seite selbst (`index.html`) bleibt gleich, jeden Tag kommt nur eine neue Datei in `data/` dazu.

## Neue Ausgabe eintragen (immer so)

1. `python3 werkzeug/boersentag.py` – zeigt, ob Frankfurt und die Wall Street heute offen sind, bis wann, und den vorherigen und nächsten Handelstag.
2. Neue Datei `data/JJJJ-MM-TT.json` bzw. `data/JJJJ-MM-TT-abend.json` schreiben (Format unten). `erstellt` weglassen.
3. `python3 werkzeug/ausgabe.py data/<Datei>.json` – prüft, vereinheitlicht die Namen, setzt die echte Uhrzeit und baut `index.json`, `verlauf.json` (Kurven) und `suche.json` (Suche) neu. Diese drei Dateien nie von Hand ändern.
   - `FEHLER` beheben und noch einmal starten. `WARNUNG` nachprüfen.
4. Wurde eine ältere Ausgabe berichtigt: `python3 werkzeug/ausgabe.py --alle`.

Ausgaben bleiben ein Jahr stehen; ältere löscht das Werkzeug selbst.

- `schlagzeile`: ein Satz, höchstens 110 Zeichen.
- `hinweis` (freiwillig, ganz oben in der Datei): ein Satz, wenn eine Börse geschlossen ist oder früher schließt. Erscheint als Kasten.
- `data/meine-werte.json`: Aktien und Coins, die in jeder Ausgabe als Kachel stehen sollen.
- Kachel-Namen immer gleich: DAX, DAX vorbörslich, MDAX, Euro Stoxx 50, Dow Jones, S&P 500, Nasdaq Composite, Nasdaq 100, Chip-Index SOX, Nikkei 225, Hang Seng, Öl Brent, Öl WTI, Gold, Silber, Euro/Dollar, Bitcoin, Ethereum, US-Rendite 10 J., VIX. Zusätze wie „Schluss Dienstag“ kommen in `hinweis` der Kachel.

## Aufbau

- `data/index.json` – Liste aller Ausgaben (neueste zuerst)
- `data/JJJJ-MM-TT.json` – Morgen-Ausgabe (bzw. Wochenend-Ausgabe)
- `data/JJJJ-MM-TT-abend.json` – Abend-Ausgabe (Mo–Fr, `"typ": "abend"`)

### data/index.json

```json
{ "ausgaben": [ { "datum": "2026-11-12", "datei": "2026-11-12.json", "schlagzeile": "…" } ] }
```

### data/JJJJ-MM-TT.json

```json
{
  "datum": "2026-11-12",
  "typ": "werktag",                 // oder "wochenende"
  "schlagzeile": "Ein Satz, was heute am wichtigsten ist",
  "kurz": ["5–8 kurze Sätze als Absätze"],
  "kennzahlen": [
    { "gruppe": "US-Börsen (Schluss)", "werte": [
      { "name": "S&P 500", "wert": "7.353,73", "veraenderung": -4.36, "hinweis": "schlechtester Tag seit April 2025" }
    ]}
  ],
  "maerkte": [ { "titel": "USA", "text": ["Absatz", "Absatz"] } ],
  "nachrichten": [ { "titel": "…", "text": ["…"], "quellen": [ { "name": "Reuters", "url": "https://…" } ] } ],
  "termine":  [ { "tag": "", "zeit": "14:30", "titel": "US-Arbeitsmarktbericht", "art": "Wirtschaftsdaten", "wichtig": true, "warum": "…" } ],
  "ausblick": [ { "tag": "Fr.", "zeit": "10:00", "titel": "…", "art": "…", "warum": "…" } ],
  "quellen":  [ { "name": "…", "url": "https://…" } ]
}
```

- `veraenderung` ist eine Zahl in Prozent (positiv = grün, negativ = rot), `wert` ist ein fertig formatierter Text.
- `"umgekehrt": true` dreht die Farben um (z. B. beim VIX oder bei Anleihe-Renditen: steigend = rot).
- `tag` bei Terminen nur am Wochenende bzw. im Ausblick nötig (z. B. „Mo.“).
- Links nur mit `https://`.
- Keine Kauf- oder Verkaufsempfehlungen.

### Abend-Ausgabe

- Datei `data/JJJJ-MM-TT-abend.json`, gleiches Format, aber `"typ": "abend"`.
- In `data/index.json` ein eigener Eintrag mit gleichem `datum` und `"datei": "JJJJ-MM-TT-abend.json"`.
- Morgen- und Abend-Ausgabe desselben Tages stehen beide in `index.json`; doppelt darf nur dieselbe **Datei** nicht sein.
- `termine` = heute Abend und in der Nacht (z. B. Zahlen nach US-Börsenschluss), `ausblick` = morgen (mit `"tag"`).
- Auf der Seite erscheint sie als „· Abend“; der Link lautet `?tag=JJJJ-MM-TT-abend`.
