# GTA-Clips: Arbeitsweise für Claude

Ziel: aus erlaubtem Material Shorts für den Kanal `UC1rkd3aoE-4u5cbHwJfgzIw` erstellen und hochladen.

Ablauf je Clip (Plugin `gta6-skill`):
1. `kampagnenbrief.txt` lesen. Fehlt er und ist das Material nicht nachweislich eigenes: nicht weitermachen, nachfragen.
2. `/gta6-skill:momente-finder` → `/gta6-skill:clip-schneider` → `/gta6-skill:untertitel`
3. `/gta6-skill:hook-schreiber` → `/gta6-skill:caption-und-hashtags` → `/gta6-skill:regel-check`
4. `gta6/clips/<nr>-meta.json` nach `meta-vorlage.json` schreiben. `material_erlaubt` und
   `regel_check_bestanden` nur auf `true` setzen, wenn das wirklich geprüft ist.
5. `py hochladen.py pruefen gta6/clips/<nr>-fertig.mp4` (unter Mac/Linux `python3`).
6. Hochladen: `py hochladen.py hochladen gta6/clips/<nr>-fertig.mp4`. Die Option `--ohne-rueckfrage` nur
   verwenden, wenn der Nutzer genau diesen Clip in dieser Sitzung freigegeben hat.
7. Video-URL nennen und mit `/gta6-skill:auszahlungs-tracker` eintragen.

Regeln:
- `client_secret.json` und `token.json` niemals anzeigen, kopieren, committen oder in den Chat geben.
- Kein Umgehen von Download-Sperren, keine erfundenen Untertitel, Zeiten oder Kampagnen.
- Max. ca. 6 Uploads pro Tag (API-Kontingent). Keine fast identischen Clips mehrfach hochladen (Spam-Regeln).
