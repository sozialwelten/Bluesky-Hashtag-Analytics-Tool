#!/usr/bin/env python3
"""
Bluesky Hashtag Analytics Tool
Trackt soziologische Hashtags und speichert Top-Posts
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from collections import Counter
from atproto import Client

# Konfiguration
CONFIG = {
    'handle': os.getenv('BSKY_HANDLE'),
    'app_password': os.getenv('BSKY_APP_PASSWORD'),
    'hashtags': [
        '#Soziologie',
        '#Sozialwissenschaften',
        '#Wissenschaftskommunikation',
        '#CfP'
    ],
    'max_posts_per_tag': 100,  # Posts pro Hashtag-Suche
    'top_n': 10,  # Top N Posts speichern
    'data_dir': './bsky_data'
}


class BlueskyHashtagTracker:
    def __init__(self, config):
        self.config = config
        self.client = Client()
        self.data_dir = Path(config['data_dir'])
        self.data_dir.mkdir(exist_ok=True)

    def login(self):
        """Authentifizierung bei Bluesky"""
        if not self.config['handle'] or not self.config['app_password']:
            print("✗ BSKY_HANDLE und BSKY_APP_PASSWORD müssen als Umgebungsvariablen gesetzt sein!")
            print("  Füge folgendes zu ~/.bashrc hinzu:")
            print("  export BSKY_HANDLE='dein.handle.bsky.social'")
            print("  export BSKY_APP_PASSWORD='xxxx-xxxx-xxxx-xxxx'")
            return False

        try:
            self.client.login(self.config['handle'], self.config['app_password'])
            print(f"✓ Angemeldet als {self.config['handle']}")
            return True
        except Exception as e:
            print(f"✗ Login fehlgeschlagen: {e}")
            return False

    def search_hashtag(self, hashtag):
        """Sucht Posts für einen Hashtag"""
        try:
            # Entferne # falls vorhanden
            tag = hashtag.lstrip('#')

            # Suche mit Hashtag
            results = self.client.app.bsky.feed.search_posts({
                'q': f'#{tag}',
                'limit': self.config['max_posts_per_tag']
            })

            posts = []
            for post in results.posts:
                posts.append({
                    'uri': post.uri,
                    'cid': post.cid,
                    'author': post.author.handle,
                    'author_display': post.author.display_name or post.author.handle,
                    'text': post.record.text,
                    'created_at': post.record.created_at,
                    'like_count': post.like_count or 0,
                    'repost_count': post.repost_count or 0,
                    'reply_count': post.reply_count or 0,
                    'engagement_score': (post.like_count or 0) +
                                        (post.repost_count or 0) * 2 +
                                        (post.reply_count or 0) * 1.5
                })

            print(f"  {hashtag}: {len(posts)} Posts gefunden")
            return posts

        except Exception as e:
            print(f"  ✗ Fehler bei {hashtag}: {e}")
            return []

    def collect_data(self):
        """Sammelt Daten für alle konfigurierten Hashtags"""
        timestamp = datetime.now(timezone.utc).isoformat()
        all_data = {
            'timestamp': timestamp,
            'hashtags': {}
        }

        print(f"\n🔍 Starte Datensammlung um {timestamp}")
        print("=" * 60)

        for hashtag in self.config['hashtags']:
            posts = self.search_hashtag(hashtag)

            if posts:
                # Sortiere nach Engagement
                sorted_posts = sorted(posts,
                                      key=lambda x: x['engagement_score'],
                                      reverse=True)

                top_posts = sorted_posts[:self.config['top_n']]

                all_data['hashtags'][hashtag] = {
                    'total_posts': len(posts),
                    'top_posts': top_posts,
                    'stats': {
                        'avg_likes': sum(p['like_count'] for p in posts) / len(posts) if posts else 0,
                        'avg_reposts': sum(p['repost_count'] for p in posts) / len(posts) if posts else 0,
                        'avg_replies': sum(p['reply_count'] for p in posts) / len(posts) if posts else 0,
                        'total_engagement': sum(p['engagement_score'] for p in posts)
                    }
                }

        return all_data

    def save_data(self, data):
        """Speichert Daten als JSON"""
        # Aktueller Snapshot
        timestamp = datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')
        snapshot_file = self.data_dir / f'snapshot_{timestamp}.json'

        with open(snapshot_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"\n💾 Snapshot gespeichert: {snapshot_file}")

        # Aktualisiere aggregierte Zeitreihe
        timeseries_file = self.data_dir / 'timeseries.json'

        if timeseries_file.exists():
            with open(timeseries_file, 'r', encoding='utf-8') as f:
                timeseries = json.load(f)
        else:
            timeseries = {'entries': []}

        # Füge kompakte Zusammenfassung hinzu
        entry = {
            'timestamp': data['timestamp'],
            'counts': {tag: data['hashtags'][tag]['total_posts']
                       for tag in data['hashtags']}
        }
        timeseries['entries'].append(entry)

        with open(timeseries_file, 'w', encoding='utf-8') as f:
            json.dump(timeseries, f, ensure_ascii=False, indent=2)

        print(f"📊 Zeitreihe aktualisiert: {timeseries_file}")

    def generate_report(self, data):
        """Generiert Konsolen-Report"""
        print("\n" + "=" * 60)
        print("📈 ZUSAMMENFASSUNG")
        print("=" * 60)

        for hashtag, info in data['hashtags'].items():
            print(f"\n{hashtag}")
            print(f"  Posts gesamt: {info['total_posts']}")
            print(f"  Ø Likes: {info['stats']['avg_likes']:.1f}")
            print(f"  Ø Reposts: {info['stats']['avg_reposts']:.1f}")
            print(f"  Ø Replies: {info['stats']['avg_replies']:.1f}")

            if info['top_posts']:
                print(f"\n  🔥 Top Post:")
                top = info['top_posts'][0]
                text = top['text'][:80] + '...' if len(top['text']) > 80 else top['text']
                print(f"     {text}")
                print(f"     @{top['author']} - Engagement: {top['engagement_score']:.0f}")

    def run(self):
        """Hauptausführung"""
        if not self.login():
            return 1

        try:
            data = self.collect_data()
            self.save_data(data)
            self.generate_report(data)
            print("\n✓ Erfolgreich abgeschlossen!\n")
            return 0

        except Exception as e:
            print(f"\n✗ Fehler: {e}")
            return 1


def main():
    tracker = BlueskyHashtagTracker(CONFIG)
    return tracker.run()


if __name__ == '__main__':
    exit(main())