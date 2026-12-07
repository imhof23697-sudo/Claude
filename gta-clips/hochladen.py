#!/usr/bin/env python3
"""Lädt einen fertigen Clip über die YouTube Data API v3 auf deinen Kanal hoch.

Aufruf (aus dem Ordner GTA-Clips):
    py hochladen.py anmelden                  # einmalig: Browser-Anmeldung, prüft die Kanal-ID
    py hochladen.py pruefen gta6/clips/01-fertig.mp4
    py hochladen.py hochladen gta6/clips/01-fertig.mp4
    py hochladen.py hochladen gta6/clips/01-fertig.mp4 --ohne-rueckfrage

Titel, Beschreibung, Tags, Sichtbarkeit und Termin stehen in einer Datei neben dem Clip:
    gta6/clips/01-meta.json   (zu 01-fertig.mp4)
"""
import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ORDNER = Path(__file__).resolve().parent
KONFIG = ORDNER / "kanal.json"
CLIENT = ORDNER / "client_secret.json"
TOKEN = ORDNER / "token.json"
PROTOKOLL = ORDNER / "gta6" / "uploads.csv"
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]
SICHTBARKEITEN = {"private", "unlisted", "public"}


def fehler(text):
    print("FEHLER:", text)
    sys.exit(1)


def konfig():
    if not KONFIG.exists():
        fehler(f"{KONFIG.name} fehlt.")
    daten = json.loads(KONFIG.read_text(encoding="utf-8"))
    if not str(daten.get("kanal_id", "")).startswith("UC"):
        fehler("kanal.json: kanal_id muss mit UC beginnen.")
    return daten


def youtube():
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError:
        fehler("Bibliotheken fehlen. Führe einrichten.ps1 aus (oder: py -m pip install -r requirements.txt).")

    cred = None
    if TOKEN.exists():
        cred = Credentials.from_authorized_user_file(str(TOKEN), SCOPES)
    if cred and cred.expired and cred.refresh_token:
        try:
            cred.refresh(Request())
        except Exception:
            cred = None
    if not cred or not cred.valid:
        if not CLIENT.exists():
            fehler("client_secret.json fehlt. Siehe ANLEITUNG.md, Schritt 2.")
        flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT), SCOPES)
        cred = flow.run_local_server(port=0, prompt="consent")
        TOKEN.write_text(cred.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=cred)


def kanal_pruefen(yt, kanal_id):
    antwort = yt.channels().list(part="snippet", mine=True).execute()
    gefunden = {k["id"]: k["snippet"]["title"] for k in antwort.get("items", [])}
    if kanal_id not in gefunden:
        TOKEN.unlink(missing_ok=True)
        fehler(f"Angemeldet ist {gefunden or 'kein Kanal'}, erwartet {kanal_id}. "
               "Token gelöscht. Erneut 'anmelden' und den richtigen Kanal wählen.")
    return gefunden[kanal_id]


def ffprobe(pfad):
    if not shutil.which("ffprobe"):
        fehler("ffprobe nicht gefunden. Führe einrichten.ps1 aus.")
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json",
                          str(pfad)], capture_output=True, text=True)
    if out.returncode:
        fehler(f"ffprobe kann {pfad} nicht lesen: {out.stderr.strip()}")
    return json.loads(out.stdout)


def metadaten(clip):
    nr = clip.stem.split("-")[0]
    meta_pfad = clip.with_name(f"{nr}-meta.json")
    if not meta_pfad.exists():
        fehler(f"{meta_pfad} fehlt. Vorlage: meta-vorlage.json")
    m = json.loads(meta_pfad.read_text(encoding="utf-8"))
    probleme = []
    titel = str(m.get("titel", "")).strip()
    if not titel or len(titel) > 100 or "<" in titel or ">" in titel:
        probleme.append("titel: 1 bis 100 Zeichen, ohne < >")
    if len(str(m.get("beschreibung", "")).encode("utf-8")) > 5000:
        probleme.append("beschreibung: max. 5000 Bytes")
    tags = m.get("tags", [])
    if not isinstance(tags, list) or sum(len(t) + 2 for t in tags) > 500:
        probleme.append("tags: Liste, zusammen max. ca. 500 Zeichen")
    sicht = m.get("sichtbarkeit", "private")
    if sicht not in SICHTBARKEITEN:
        probleme.append(f"sichtbarkeit: eine von {sorted(SICHTBARKEITEN)}")
    termin = m.get("termin")
    if termin:
        try:
            t = datetime.fromisoformat(termin)
            if t.tzinfo is None:
                probleme.append("termin: mit Zeitzone angeben, z. B. 2026-12-10T18:00:00+01:00")
            elif t <= datetime.now(timezone.utc):
                probleme.append("termin liegt in der Vergangenheit")
        except ValueError:
            probleme.append("termin: Format 2026-12-10T18:00:00+01:00")
    if not m.get("regel_check_bestanden"):
        probleme.append("regel_check_bestanden ist nicht true (erst /gta6-skill:regel-check)")
    if not m.get("material_erlaubt"):
        probleme.append("material_erlaubt ist nicht true (Erlaubnis aus dem Kampagnenbrief oder eigenes Material)")
    return m, probleme


def pruefen(clip):
    if not clip.exists():
        fehler(f"{clip} existiert nicht.")
    info = ffprobe(clip)
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    audio = any(s["codec_type"] == "audio" for s in info["streams"])
    dauer = float(info["format"].get("duration", 0))
    probleme = []
    if not video:
        probleme.append("keine Videospur")
    elif (video["width"], video["height"]) != (1080, 1920):
        probleme.append(f"Format {video['width']}x{video['height']}, erwartet 1080x1920")
    if not audio:
        probleme.append("keine Tonspur")
    if not 1 <= dauer <= 180:
        probleme.append(f"Dauer {dauer:.1f}s, Shorts max. 180s")
    m, meta_probleme = metadaten(clip)
    probleme += meta_probleme
    print(f"Clip:         {clip}")
    print(f"Format/Dauer: {video and video['width']}x{video and video['height']}, {dauer:.1f}s, Ton: {'ja' if audio else 'nein'}")
    print(f"Titel:        {m.get('titel')}")
    print(f"Tags:         {', '.join(m.get('tags', []))}")
    print(f"Sichtbarkeit: {m.get('sichtbarkeit', 'private')}" + (f", Termin {m['termin']}" if m.get("termin") else ""))
    print("Beschreibung:\n" + "\n".join("  " + z for z in str(m.get("beschreibung", "")).splitlines()))
    if probleme:
        print("\nOFFEN:")
        for p in probleme:
            print("  -", p)
    else:
        print("\nPrüfung bestanden.")
    return m, probleme


def hochladen(clip, ohne_rueckfrage):
    k = konfig()
    m, probleme = pruefen(clip)
    if probleme:
        fehler("Nicht hochgeladen, erst die offenen Punkte beheben.")
    yt = youtube()
    name = kanal_pruefen(yt, k["kanal_id"])
    print(f"\nZiel-Kanal:   {name} ({k['kanal_id']})")
    if not ohne_rueckfrage and input("Jetzt hochladen? (ja/nein) ").strip().lower() != "ja":
        print("Abgebrochen, nichts hochgeladen.")
        return
    from googleapiclient.http import MediaFileUpload

    status = {"privacyStatus": m.get("sichtbarkeit", "private"), "selfDeclaredMadeForKids": False}
    if m.get("termin"):
        status = {"privacyStatus": "private", "publishAt": m["termin"], "selfDeclaredMadeForKids": False}
    body = {
        "snippet": {"title": m["titel"], "description": m.get("beschreibung", ""),
                    "tags": m.get("tags", []), "categoryId": str(m.get("kategorie", "20")),
                    "defaultLanguage": m.get("sprache", "de")},
        "status": status,
    }
    media = MediaFileUpload(str(clip), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    anfrage = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    antwort = None
    while antwort is None:
        fortschritt, antwort = anfrage.next_chunk()
        if fortschritt:
            print(f"  {int(fortschritt.progress() * 100)} %")
    vid = antwort["id"]
    url = f"https://youtube.com/shorts/{vid}"
    tatsaechlich = antwort.get("status", {}).get("privacyStatus")
    print(f"\nHochgeladen: {url}  (Status laut YouTube: {tatsaechlich})")
    if tatsaechlich == "private" and status["privacyStatus"] != "private":
        print("Hinweis: YouTube hat das Video auf privat gesetzt. Ungeprüfte API-Projekte dürfen nur privat "
              "hochladen. In YouTube Studio auf öffentlich stellen.")
    PROTOKOLL.parent.mkdir(parents=True, exist_ok=True)
    neu = not PROTOKOLL.exists()
    with PROTOKOLL.open("a", encoding="utf-8") as f:
        if neu:
            f.write("zeit,clip,video_id,url,status,titel\n")
        titel = m["titel"].replace('"', "'")
        f.write(f'{datetime.now().isoformat(timespec="seconds")},{clip.name},{vid},{url},{tatsaechlich},"{titel}"\n')


def main():
    p = argparse.ArgumentParser(description="Clips auf deinen YouTube-Kanal hochladen")
    sub = p.add_subparsers(dest="befehl", required=True)
    sub.add_parser("anmelden")
    for name in ("pruefen", "hochladen"):
        s = sub.add_parser(name)
        s.add_argument("clip", type=Path)
        if name == "hochladen":
            s.add_argument("--ohne-rueckfrage", action="store_true",
                           help="ohne ja/nein-Frage hochladen (nur wenn du den Clip schon freigegeben hast)")
    a = p.parse_args()
    if a.befehl == "anmelden":
        k = konfig()
        print("Angemeldet als Kanal:", kanal_pruefen(youtube(), k["kanal_id"]), f"({k['kanal_id']})")
    elif a.befehl == "pruefen":
        _, probleme = pruefen(a.clip)
        sys.exit(1 if probleme else 0)
    else:
        hochladen(a.clip, a.ohne_rueckfrage)


if __name__ == "__main__":
    main()
