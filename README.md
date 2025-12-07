# Bluesky Hashtag Analytics Tool

Ein Python-Tool zum Tracking und Analysieren von Hashtags auf Bluesky für soziologische Forschung und Datenanalyse.

## Features

- Sammelt Posts für konfigurierbare Hashtags
- Speichert Top-10-Posts nach Engagement
- Erstellt Zeitreihen für Trendanalysen
- JSON-Export für weitere Datenverarbeitung
- Automatisierung via Cron

## Installation

```bash
# Repository klonen
git clone https://github.com/deinusername/bluesky-hashtag-analytics.git
cd bluesky-hashtag-analytics

# Virtual Environment erstellen
python3 -m venv bsky_env
source bsky_env/bin/activate

# Dependencies installieren
pip install atproto
```

## Konfiguration

Umgebungsvariablen in `~/.bashrc` setzen:

```bash
export BSKY_HANDLE='dein.handle.bsky.social'
export BSKY_APP_PASSWORD='xxxx-xxxx-xxxx-xxxx'
```

App Password erstellen: **Bluesky → Einstellungen → App Passwords**

## Verwendung

### Manuell

```bash
python3 bsky_tracker.py
```

### Automatisch (Cron)

```bash
crontab -e
```

Täglich um 11 Uhr:
```cron
0 11 * * * /bin/bash -c 'source ~/.bashrc && cd /pfad/zum/script && ./bsky_env/bin/python3 bsky_tracker.py >> logs/cron.log 2>&1'
```

## Ausgabe

- `bsky_data/snapshot_YYYYMMDD_HHMMSS.json` - Vollständige Snapshots mit Top-Posts
- `bsky_data/timeseries.json` - Zeitreihe der Post-Counts
- `logs/cron.log` - Ausführungsprotokolle

## Anpassung

Hashtags in `bsky_tracker.py` anpassen:

```python
'hashtags': [
    '#Soziologie',
    '#Sozialwissenschaften',
    '#Wissenschaftskommunikation',
    '#CfP'
]
```

## Lizenz

GPL-3.0

## Autor

Michael Karbacher