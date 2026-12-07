# GTA-Clips einrichten (Windows)

Kanal: https://www.youtube.com/channel/UC1rkd3aoE-4u5cbHwJfgzIw

## 1. Ordner auf den PC holen
Auf GitHub im Repo `imhof23697-sudo/Claude`, Branch `claude/nifty-brahmagupta-w8gr7i`, auf **Code → Download ZIP**
klicken. Entpacken und den Ordner `gta-clips` z. B. nach `Dokumente\GTA-Clips` kopieren.

## 2. YouTube-Zugang in Google Cloud anlegen (einmalig, ca. 10 Min.)
Mit dem Google-Konto anmelden, dem der Kanal gehört.
1. https://console.cloud.google.com → Projektauswahl → **Neues Projekt** `gta-clips-upload`.
2. **APIs & Dienste → Bibliothek** → „YouTube Data API v3“ → **Aktivieren**.
3. **OAuth-Zustimmungsbildschirm / Google Auth Platform**: Extern, App-Name `gta-clips-upload`, deine E-Mail.
   Unter **Zielgruppe/Testnutzer** deine Gmail eintragen. Dann **App veröffentlichen** (sonst läuft die
   Anmeldung alle 7 Tage ab).
4. **Anmeldedaten → Anmeldedaten erstellen → OAuth-Client-ID** → Typ **Desktop-App** → JSON herunterladen.
   Umbenennen in `client_secret.json` und in den Ordner `GTA-Clips` legen.
   Diese Datei ist ein Schlüssel: nicht in Chats einfügen, nicht hochladen.

## 3. Einrichtung starten
PowerShell im Ordner `GTA-Clips` öffnen (im Explorer in die Adresszeile `powershell` tippen, Enter):

```powershell
powershell -ExecutionPolicy Bypass -File .\einrichten.ps1
```

Installiert Python, ffmpeg, yt-dlp, die Google-Bibliotheken, Claude Code und das gta6-skill-Plugin.
Zeigt es „FEHLT“, das Fenster schließen, neu öffnen und den Befehl wiederholen.

## 4. Kanal verbinden
```powershell
py hochladen.py anmelden
```
Der Browser öffnet sich. Konto und richtigen Kanal wählen. Bei „Google hat diese App nicht überprüft“:
**Erweitert → Weiter zu gta-clips-upload → Zulassen**. Das Skript prüft, dass wirklich der Kanal
`UC1rkd3aoE-4u5cbHwJfgzIw` verbunden ist, und meldet seinen Namen.

## 5. Arbeiten
Im Ordner `claude` starten und z. B. schreiben:
„Mach aus quelle.mp4 einen Clip für meinen Kanal und lade ihn hoch, siehe CLAUDE.md.“
Claude schneidet, prüft und fragt vor dem Upload nach deinem „ja“.

## Gut zu wissen
- Solange Google dein API-Projekt nicht geprüft hat, setzt YouTube API-Uploads auf **privat**. Dann in
  YouTube Studio auf öffentlich stellen. Prüfung beantragen: Google Cloud → OAuth-Zustimmungsbildschirm.
- Ca. 6 Uploads pro Tag sind über die API möglich.
- Ein Termin (`"termin": "2026-12-10T18:00:00+01:00"` in der meta.json) veröffentlicht automatisch zu dieser Zeit.
