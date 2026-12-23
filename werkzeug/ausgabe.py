#!/usr/bin/env python3
"""Neue Ausgabe prüfen, vereinheitlichen und in die Seite eintragen.
  python3 werkzeug/ausgabe.py data/JJJJ-MM-TT.json    neue Ausgabe (setzt die echte Uhrzeit)
  python3 werkzeug/ausgabe.py --alle                  alles neu aufbauen (Uhrzeiten bleiben)
Schreibt data/index.json, data/verlauf.json und data/suche.json.
FEHLER = muss behoben werden (Ende mit Code 1), WARNUNG = bitte nachprüfen."""
import json, os, re, sys
from datetime import date, datetime, timedelta
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from boersentag import BERLIN, frankfurt, usa, vorher

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(WURZEL, "data")
MUSTER = re.compile(r"^\d{4}-\d\d-\d\d(-abend)?\.json$")
AUFHEBEN_TAGE = 366
MAX_TITEL = 110
REIHENFOLGE = ["DAX", "DAX vorbörslich", "DAX-Future", "MDAX", "SDAX", "TecDAX", "Euro Stoxx 50",
               "Dow Jones", "S&P 500", "Nasdaq Composite", "Nasdaq 100", "Russell 2000", "Chip-Index SOX",
               "Nvidia", "AMD", "Micron", "Broadcom", "Nikkei 225", "Hang Seng", "Shanghai", "CSI 300", "Kospi", "Taiex", "ASX 200",
               "Öl Brent", "Öl WTI", "Gold", "Silber", "Euro/Dollar", "Bitcoin", "Ethereum",
               "US-Rendite 2 J.", "US-Rendite 10 J.", "US-Rendite 30 J.", "Bund-Rendite 10 J.", "VIX"]


def lesen(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def schreiben(p, d, kompakt=False):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=None if kompakt else 2, separators=(",", ":") if kompakt else None)
        f.write("\n")


def zahl(t):
    """'ca. 3.515–3.535 $' -> 3525.0; Prozentangaben zählen nicht."""
    t = str(t or "")
    if "%" in t:
        return None
    z = [float(x.replace(".", "").replace(",", ".")) for x in re.findall(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?", t)]
    if not z:
        return None
    return sum(z[:2]) / 2 if len(z) > 1 and re.search(r"\d\s*[–-]\s*\d", t) else z[0]


def einheitlich(name):
    """-> (einheitlicher Name, Zusatz für den Hinweis)"""
    n = re.sub(r"\s+", " ", str(name)).strip()
    klammer = re.search(r"\s*\(([^)]*)\)\s*$", n)
    zusatz, kern = (klammer.group(1), n[:klammer.start()]) if klammer else ("", n)
    if re.search(r"Rendite|anleihe", n, re.I):
        jahre = re.search(r"\b(2|10|30)\b", n)
        if jahre and re.search(r"US", n):
            return f"US-Rendite {jahre[1]} J.", ""
        if jahre and re.search(r"Bund", n):
            return f"Bund-Rendite {jahre[1]} J.", ""
        return n, ""
    if re.match(r"DAX\b", n):
        if "Future" in n:
            return "DAX-Future", zusatz or re.sub(r"^DAX-Future\s*", "", n)
        if "vorbörslich" in n:
            return "DAX vorbörslich", "" if "vorbörslich" in zusatz else zusatz
        if zusatz.startswith("später"):
            return "DAX (später Handel)", ""
    if re.match(r"VIX\b", n):
        return "VIX", ""
    if re.match(r"Öl\b", n):
        return ("Öl WTI" if "WTI" in n else "Öl Brent" if "Brent" in n else n), ""
    if "Future" in n:
        return re.sub(r"^Nasdaq-Future", "Nasdaq-100-Future", kern), zusatz
    fest = [(r"MDAX$", "MDAX"), (r"Nasdaq$|Nasdaq Composite$", "Nasdaq Composite"), (r"Nasdaq[- ]100$", "Nasdaq 100"),
            (r"(Nikkei|Nikkei 225)$", "Nikkei 225"), (r"Hang[- ]Seng$", "Hang Seng"), (r"Shanghai( Composite)?$", "Shanghai"),
            (r"(Halbleiter-Index|Chip-Index)( SOX)?$", "Chip-Index SOX")]
    if n.startswith("Taiwan"):
        return "Taiex", ""
    if re.search(r"nachbörslich|vorbörslich", zusatz):
        return n, ""
    for m, z in fest:
        if re.match(m, kern, re.I):
            return z, zusatz if re.search(r"Schluss|Freitag", zusatz) else ""
    if re.match(r"Strategy$", kern) or re.match(r"Anthropic$", kern):
        return kern, ""
    if zusatz and not re.match(r"(Südkorea|Japan|China|Hongkong|Taiwan|Taiex|Australien|MDAX|Nebenwerte)$", zusatz):
        return kern, zusatz
    return kern if zusatz in ("Südkorea", "Japan", "China", "Hongkong", "Taiwan", "Australien") else n, ""


def vereinheitlichen(d):
    alle = set()
    for g in d.get("kennzahlen", []):
        neu = []
        for w in g.get("werte", []):
            if zahl(w.get("wert")) is None and "%" not in str(w.get("wert") or "") and w.get("veraenderung") is None:
                continue  # Kachel ohne jeden Wert
            name, zusatz = einheitlich(w["name"])
            if name in alle:
                name, zusatz = w["name"], ""
            alle.add(name)
            w["name"] = name
            if zusatz and zusatz.lower() not in (w.get("hinweis") or "").lower():
                w["hinweis"] = zusatz + ("; " + w["hinweis"] if w.get("hinweis") else "")
            if re.match(r"VIX|.*Rendite", name):
                w["umgekehrt"] = True
            neu.append(w)
        rang = {n: i for i, n in enumerate(REIHENFOLGE)}
        g["werte"] = sorted(neu, key=lambda w: rang.get(w["name"], 999))
    d["kennzahlen"] = [g for g in d.get("kennzahlen", []) if g["werte"]]
    return d


def wert_von(d, name):
    for g in d.get("kennzahlen", []):
        for w in g["werte"]:
            if w["name"] == name:
                return w
    return None


def pruefen(d, datei, davor):
    fehler, warn = [], []
    for k in ("datum", "typ", "schlagzeile", "kurz", "maerkte", "nachrichten", "termine", "quellen"):
        if not d.get(k) and not (k in ("termine", "maerkte") and d.get("hinweis")):
            fehler.append(f"Feld „{k}“ fehlt oder ist leer")
    if d.get("datum") != datei[:10]:
        fehler.append("datum passt nicht zum Dateinamen")
    if d.get("typ") not in ("werktag", "abend", "wochenende"):
        fehler.append("typ muss werktag, abend oder wochenende sein")
    if len(d.get("schlagzeile", "")) > MAX_TITEL:
        fehler.append(f"Schlagzeile hat {len(d['schlagzeile'])} Zeichen, höchstens {MAX_TITEL} sind erlaubt")
    for q in d.get("quellen", []) + [q for n in d.get("nachrichten", []) for q in n.get("quellen", [])]:
        if not str(q.get("url", "")).startswith("https://"):
            fehler.append(f"Link ohne https: {q.get('name')}")
    for g in d.get("kennzahlen", []):
        for w in g["werte"]:
            v, t = w.get("veraenderung"), str(w.get("wert") or "")
            if v is not None and not isinstance(v, (int, float)):
                fehler.append(f"{w['name']}: veraenderung muss eine Zahl sein")
            elif v and "%" in t and "Rendite" not in w["name"] and "zins" not in w["name"].lower():
                if (v > 0 and re.search(r"[−–-]\s*\d", t)) or (v < 0 and "+" in t):
                    fehler.append(f"{w['name']}: Vorzeichen von wert und veraenderung passen nicht zusammen")
    for n in ("DAX", "Dow Jones", "S&P 500", "Nasdaq Composite", "Gold", "Silber", "Euro/Dollar", "Öl Brent", "Öl WTI", "Bitcoin", "Ethereum", "VIX"):
        if not wert_von(d, n) and not d.get("hinweis"):
            warn.append(f"Kachel „{n}“ fehlt")
    if davor:
        tag = date.fromisoformat(d["datum"])
        for n, boerse in (("DAX", frankfurt), ("S&P 500", usa), ("Nasdaq Composite", usa), ("Dow Jones", usa)):
            a, b = wert_von(d, n), wert_von(davor, n)
            x, y = zahl(a and a.get("wert")), zahl(b and b.get("wert"))
            if not x or not y:
                continue
            vt = date.fromisoformat(davor["datum"])
            if d["typ"] != "abend":
                schluss = n == "DAX" or davor["typ"] != "abend"
                selber = davor["typ"] == "abend" and vorher(tag, boerse) == vt or davor["typ"] == "wochenende" and vorher(tag, boerse) < vt
                if schluss and selber and abs(x - y) > 0.5:
                    warn.append(f"{n}: letzte Ausgabe {b['wert']}, jetzt {a['wert']} – gleicher Schlusskurs, einer ist falsch")
            elif vt == tag and isinstance(a.get("veraenderung"), (int, float)) and boerse(tag)[0]:
                soll = y * (1 + a["veraenderung"] / 100)
                if abs(x - soll) / soll > 0.002:
                    warn.append(f"{n}: {a['wert']} passt nicht zu {a['veraenderung']} % gegenüber {b['wert']}")
    return fehler, warn


def aufbauen():
    dateien = sorted(f for f in os.listdir(DATA) if MUSTER.match(f))
    grenze = (datetime.now(BERLIN).date() - timedelta(AUFHEBEN_TAGE)).isoformat()
    for f in [f for f in dateien if f[:10] < grenze]:
        os.remove(os.path.join(DATA, f))
        dateien.remove(f)
    ordnung = lambda f: (f[:10], "abend" in f)
    dateien.sort(key=ordnung)
    alle = [(f, lesen(os.path.join(DATA, f))) for f in dateien]
    schreiben(os.path.join(DATA, "index.json"), {"ausgaben": [
        {"datum": d["datum"], "datei": f, "schlagzeile": d["schlagzeile"]} for f, d in reversed(alle)]})
    reihen = {n: {} for n in ("DAX", "S&P 500", "Bitcoin", "Gold")}
    for f, d in alle:
        tag = date.fromisoformat(d["datum"])
        for n in reihen:
            x = zahl((wert_von(d, n) or {}).get("wert"))
            if not x:
                continue
            if n == "DAX":
                t = tag if d["typ"] == "abend" and frankfurt(tag)[0] else vorher(tag, frankfurt)
            elif n == "S&P 500":
                if d["typ"] == "abend" or f == "2026-11-11.json":  # Kurse mitten im Handel zählen nicht
                    continue
                t = vorher(tag, usa)
            else:
                t = tag
            if n == "DAX" and f == "2026-11-11.json":
                t = tag
            reihen[n][t.isoformat()] = round(x, 2)
    schreiben(os.path.join(DATA, "verlauf.json"), {"reihen": {n: sorted(r.items()) for n, r in reihen.items()}}, True)
    suche = []
    for f, d in reversed(alle):
        t = list(d.get("kurz", []))
        t += [n["titel"] + ": " + " ".join(n.get("text", [])) for n in d.get("nachrichten", [])]
        for m in d.get("maerkte", []):
            t += [m] if isinstance(m, str) else m.get("text", [])
        t += [((x.get("tag") or "") + " " + (x.get("zeit") or "") + " " + x["titel"]).strip() for x in d.get("termine", [])]
        suche.append({"k": f[:-5], "s": d["schlagzeile"], "t": t})
    schreiben(os.path.join(DATA, "suche.json"), {"ausgaben": suche}, True)
    return alle


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--alle":
        for f in sorted(os.listdir(DATA)):
            if MUSTER.match(f):
                p = os.path.join(DATA, f)
                schreiben(p, vereinheitlichen(lesen(p)))
        print(len(aufbauen()), "Ausgaben neu aufgebaut")
        return
    datei = os.path.basename(sys.argv[1])
    if not MUSTER.match(datei):
        sys.exit("FEHLER: Dateiname muss JJJJ-MM-TT.json oder JJJJ-MM-TT-abend.json sein")
    p = os.path.join(DATA, datei)
    d = vereinheitlichen(lesen(p))
    ordnung = lambda f: (f[:10], "abend" in f)
    davor = sorted((f for f in os.listdir(DATA) if MUSTER.match(f) and ordnung(f) < ordnung(datei)), key=ordnung)
    fehler, warn = pruefen(d, datei, lesen(os.path.join(DATA, davor[-1])) if davor else None)
    for w in warn:
        print("WARNUNG:", w)
    for f in fehler:
        print("FEHLER:", f)
    if fehler:
        sys.exit(1)
    d["erstellt"] = datetime.now(BERLIN).isoformat(timespec="seconds")
    schreiben(p, d)
    aufbauen()
    print("OK:", datei, "eingetragen,", d["erstellt"][11:16], "Uhr")


if __name__ == "__main__":
    main()
