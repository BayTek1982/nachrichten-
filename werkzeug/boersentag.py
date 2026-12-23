#!/usr/bin/env python3
"""Börsenkalender: Ist heute in Frankfurt (Xetra) und an der Wall Street Handel?
Aufruf: python3 werkzeug/boersentag.py [JJJJ-MM-TT]"""
import sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

BERLIN, NEWYORK = ZoneInfo("Europe/Berlin"), ZoneInfo("America/New_York")
TAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]


def ostern(j):
    a, b, c = j % 19, j // 100, j % 100
    d, e = b // 4, b % 4
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    n = h + l - 7 * m + 114
    return date(j, n // 31, n % 31 + 1)


def nter(j, monat, wochentag, n):
    d = date(j, monat, 1)
    return d + timedelta((wochentag - d.weekday()) % 7 + 7 * (n - 1))


def letzter_montag_mai(j):
    d = date(j, 5, 31)
    return d - timedelta(d.weekday())


def frankfurt_frei(j):
    o = ostern(j)
    return {date(j, 1, 1): "Neujahr", o - timedelta(2): "Karfreitag", o + timedelta(1): "Ostermontag",
            date(j, 5, 1): "Tag der Arbeit", date(j, 12, 24): "Heiligabend",
            date(j, 12, 25): "1. Weihnachtstag", date(j, 12, 26): "2. Weihnachtstag", date(j, 12, 31): "Silvester"}


def usa_frei(j):
    f = {}

    def fest(d, name):
        if d.weekday() == 6:
            d += timedelta(1)
        elif d.weekday() == 5:
            if name == "Neujahr":
                return
            d -= timedelta(1)
        f[d] = name
    fest(date(j, 1, 1), "Neujahr")
    f[nter(j, 1, 0, 3)] = "Martin-Luther-King-Tag"
    f[nter(j, 2, 0, 3)] = "Presidents’ Day"
    f[ostern(j) - timedelta(2)] = "Karfreitag"
    f[letzter_montag_mai(j)] = "Memorial Day"
    fest(date(j, 6, 19), "Juneteenth")
    fest(date(j, 7, 4), "Unabhängigkeitstag")
    f[nter(j, 9, 0, 1)] = "Labor Day"
    f[nter(j, 11, 3, 4)] = "Thanksgiving"
    fest(date(j, 12, 25), "Weihnachten")
    return f


def frankfurt(d):
    """(offen, grund, schluss)"""
    if d.weekday() > 4:
        return False, "Wochenende", None
    g = frankfurt_frei(d.year).get(d)
    if g:
        return False, g, None
    letzter = date(d.year, 12, 30)
    while letzter.weekday() > 4:
        letzter -= timedelta(1)
    return (True, "letzter Handelstag des Jahres, verkürzt", "14:00") if d == letzter else (True, "", "17:30")


def usa(d):
    if d.weekday() > 4:
        return False, "Wochenende", None
    g = usa_frei(d.year).get(d)
    if g:
        return False, g, None
    kurz = {nter(d.year, 11, 3, 4) + timedelta(1): "Tag nach Thanksgiving", date(d.year, 12, 24): "Heiligabend",
            date(d.year, 7, 3): "Tag vor dem Unabhängigkeitstag"}.get(d)
    s = datetime(d.year, d.month, d.day, 13 if kurz else 16, tzinfo=NEWYORK).astimezone(BERLIN).strftime("%H:%M")
    return True, (kurz + ", verkürzt" if kurz else ""), s


def vorher(d, boerse):
    d -= timedelta(1)
    while not boerse(d)[0]:
        d -= timedelta(1)
    return d


def nachher(d, boerse):
    d += timedelta(1)
    while not boerse(d)[0]:
        d += timedelta(1)
    return d


def dt(d):
    return f"{TAGE[d.weekday()]}, {d:%d.%m.%Y}"


if __name__ == "__main__":
    d = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.now(BERLIN).date()
    print("Tag:", dt(d))
    for name, b in (("Frankfurt (Xetra)", frankfurt), ("Wall Street", usa)):
        offen, grund, schluss = b(d)
        print(f"{name}: " + (f"OFFEN bis {schluss} Uhr deutscher Zeit" + (f" ({grund})" if grund else "") if offen else f"GESCHLOSSEN ({grund})")
              + f" | vorheriger Handelstag: {dt(vorher(d, b))} | nächster: {dt(nachher(d, b))}")
    f, u = frankfurt(d)[0], usa(d)[0]
    if d.weekday() > 4:
        print("Tagesart: WOCHENENDE")
    elif not f and not u:
        print("Tagesart: FEIERTAG (beide Börsen geschlossen)")
    elif not f or not u:
        print("Tagesart: TEILWEISE GESCHLOSSEN")
    else:
        print("Tagesart: NORMALER HANDELSTAG")
