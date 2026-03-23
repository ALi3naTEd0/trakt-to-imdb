import json
import csv
import requests
import time
import os

# OMDb API key (free, limited to 1000 requests/day)
OMDB_KEY = "21e1a1bd"

MOVIES_FILE = "watched-movies.json"
SHOWS_FILE = "watched-shows.json"
OUTPUT_FILE = "imdb_import.csv"


def extract_movies():
    movies = []
    if not os.path.exists(MOVIES_FILE):
        return movies
    with open(MOVIES_FILE, encoding="utf-8") as f:
        data = json.load(f)
        for entry in data:
            movie = entry.get("movie")
            if movie:
                title = movie.get("title")
                year = movie.get("year")
                imdb_id = movie.get("ids", {}).get("imdb")
                movies.append({"title": title, "year": year, "imdb_id": imdb_id})
    return movies


def extract_shows():
    shows = []
    if not os.path.exists(SHOWS_FILE):
        return shows
    with open(SHOWS_FILE, encoding="utf-8") as f:
        data = json.load(f)
        for entry in data:
            show = entry.get("show")
            if show:
                title = show.get("title")
                year = show.get("year")
                imdb_id = show.get("ids", {}).get("imdb")
                shows.append({"title": title, "year": year, "imdb_id": imdb_id})
    return shows


import json
import csv
import requests
import time
import os
import sys
from datetime import datetime

# --- CONFIG ---
OMDB_KEY = "21e1a1bd"
CLIENT_ID = 'da9ae75ad3e4d63baca45c0e19c8f06635d246a4ad1857ea8517c9aba5954a2c'
CLIENT_SECRET = 'd0a920a1fd09294b1c945012199f5d28f08d7dba5bf395bb23b9c4803a7244aa'
TRAKT_TOKEN_FILE = 'trakt_token.json'
MOVIES_BASE_FILE = 'imdb_ready.csv'
SHOWS_BASE_FILE = 'imdb_ready_shows.csv'
MOVIES_UPDATE_FILE = 'imdb_ready_update.csv'
SHOWS_UPDATE_FILE = 'imdb_ready_shows_update.csv'
LAST_SYNC_FILE = 'last_sync.json'
SYNC_LOG_FILE = 'sync_log.json'
BLACKLIST = {'tt31896788'}
MOVIES_FILE = "watched-movies.json"
SHOWS_FILE = "watched-shows.json"
OUTPUT_FILE = "imdb_import.csv"

# --- Manual Mode: JSON Export Processing ---
def extract_movies():
    movies = []
    if not os.path.exists(MOVIES_FILE):
        return movies
    with open(MOVIES_FILE, encoding="utf-8") as f:
        data = json.load(f)
        for entry in data:
            movie = entry.get("movie")
            if movie:
                title = movie.get("title")
                year = movie.get("year")
                imdb_id = movie.get("ids", {}).get("imdb")
                movies.append({"title": title, "year": year, "imdb_id": imdb_id})
    return movies

def extract_shows():
    shows = []
    if not os.path.exists(SHOWS_FILE):
        return shows
    with open(SHOWS_FILE, encoding="utf-8") as f:
        data = json.load(f)
        for entry in data:
            show = entry.get("show")
            if show:
                title = show.get("title")
                year = show.get("year")
                imdb_id = show.get("ids", {}).get("imdb")
                shows.append({"title": title, "year": year, "imdb_id": imdb_id})
    return shows

def fetch_imdb_id(title, year):
    query = f"http://www.omdbapi.com/?t={title}&y={year}&apikey={OMDB_KEY}"
    resp = requests.get(query).json()
    return resp.get("imdbID")

def manual_mode():
    if os.path.exists("imdb_ready.csv"):
        print("imdb_ready.csv already exists. First-time import was likely already done.")
        print("If you want to re-import, delete imdb_ready.csv and rerun this script, or use the JSON exports from Trakt.")
        return
    movies = extract_movies()
    shows = extract_shows()
    if not movies and not shows:
        print("No input files found. Please provide watched-movies.json and/or watched-shows.json from your Trakt export, or use imdb_ready.csv if you already have it.")
        return
    all_items = movies + shows
    print(f"Found {len(movies)} movies and {len(shows)} shows.")
    with open(OUTPUT_FILE, "w", newline='', encoding="utf-8") as outfile:
        writer = csv.writer(outfile)
        writer.writerow(["const"])
        for item in all_items:
            title = item["title"]
            year = item["year"]
            imdb_id = item.get("imdb_id")
            if not imdb_id and title and year:
                imdb_id = fetch_imdb_id(title, year)
                time.sleep(0.2)
            if imdb_id:
                writer.writerow([imdb_id])
                print(f"✓ {title} ({year}) → {imdb_id}")
            else:
                print(f"✗ Not found: {title} ({year})")

# --- Auto Sync Mode: Trakt API ---
def obtener_trakt_token():
    if os.path.exists(TRAKT_TOKEN_FILE):
        try:
            with open(TRAKT_TOKEN_FILE, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            print("❌ Corrupted 'trakt_token.json'. Removing and retrying...")
            os.remove(TRAKT_TOKEN_FILE)
    try:
        print("Requesting device code from Trakt...")
        resp = requests.post(
            "https://api.trakt.tv/oauth/device/code",
            json={"client_id": CLIENT_ID},
            headers={"Content-Type": "application/json"},
        )
        resp.raise_for_status()
        device_data = resp.json()
        print(f"\nVisit: {device_data['verification_url']}")
        print(f"Code: {device_data['user_code']}")
        print("Waiting for authorization in Trakt...")
        start = time.time()
        interval = device_data.get("interval", 5)
        expires_in = device_data.get("expires_in", 600)
        token = None
        while time.time() - start < expires_in:
            poll_resp = requests.post(
                "https://api.trakt.tv/oauth/device/token",
                json={
                    "code": device_data["device_code"],
                    "client_id": CLIENT_ID,
                    "client_secret": CLIENT_SECRET,
                },
                headers={"Content-Type": "application/json"},
            )
            if poll_resp.status_code == 200:
                token = poll_resp.json()
                break
            else:
                try:
                    data = poll_resp.json()
                    if data.get("error") in ["authorization_pending", "slow_down"]:
                        time.sleep(interval)
                        if data.get("error") == "slow_down":
                            interval += 2
                        continue
                    else:
                        print("Unexpected error during authentication:", data)
                        break
                except Exception:
                    time.sleep(interval)
                    continue
        if not token:
            print("❌ No token received. You may not have authorized in time.")
            return None
        with open(TRAKT_TOKEN_FILE, 'w') as f:
            json.dump(token, f)
        print("✅ Auth successful. Token saved in 'trakt_token.json'.")
        return token
    except Exception as e:
        print(f"❌ Error during Trakt authentication: {e}")
        return None

def leer_ids_existentes(csv_file):
    if not os.path.exists(csv_file):
        return set()
    ids = set()
    with open(csv_file, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            imdb_id = row.get('Const')
            if imdb_id:
                ids.add(imdb_id)
    return ids

def escribir_csv(csv_file, items, title_type='movie'):
    fieldnames = [
        'Position', 'Const', 'Created', 'Modified', 'Description', 'Title', 'URL',
        'Title Type', 'IMDb Rating', 'Runtime (mins)', 'Year', 'Genres', 'Num Votes',
        'Release Date', 'Directors', 'Your Rating', 'Date Rated'
    ]
    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for i, item in enumerate(items, start=1):
            row = {k: '' for k in fieldnames}
            row['Position'] = i
            row['Const'] = item.get('imdb_id', '')
            row['Title'] = item.get('title', '')
            row['URL'] = f"https://www.imdb.com/title/{item.get('imdb_id', '')}/"
            row['Title Type'] = 'TV Series' if title_type == 'show' else 'movie'
            writer.writerow(row)

def agregar_al_csv_base(csv_file, nuevos_items, title_type='movie'):
    existentes = {}
    if os.path.exists(csv_file):
        with open(csv_file, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                existentes[row['Const']] = row
    for item in nuevos_items:
        if item['imdb_id'] not in existentes:
            existentes[item['imdb_id']] = {
                'Const': item['imdb_id'],
                'Title': item.get('title', ''),
                'URL': f"https://www.imdb.com/title/{item['imdb_id']}/",
                'Title Type': 'TV Series' if title_type == 'show' else 'movie'
            }
    fieldnames = [
        'Position', 'Const', 'Created', 'Modified', 'Description', 'Title', 'URL',
        'Title Type', 'IMDb Rating', 'Runtime (mins)', 'Year', 'Genres', 'Num Votes',
        'Release Date', 'Directors', 'Your Rating', 'Date Rated'
    ]
    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for i, (imdb_id, data) in enumerate(existentes.items(), start=1):
            row = {k: '' for k in fieldnames}
            row.update(data)
            row['Position'] = i
            writer.writerow(row)

def guardar_log_sync(movies_count, shows_count):
    log = {
        'timestamp': datetime.now().isoformat(),
        'movies_synced': movies_count,
        'shows_synced': shows_count
    }
    history = []
    if os.path.exists(SYNC_LOG_FILE):
        with open(SYNC_LOG_FILE, 'r') as f:
            try:
                history = json.load(f)
            except:
                history = []
    history.append(log)
    with open(SYNC_LOG_FILE, 'w') as f:
        json.dump(history, f, indent=2)

def leer_ultimo_sync():
    if os.path.exists(LAST_SYNC_FILE):
        with open(LAST_SYNC_FILE, 'r') as f:
            try:
                return json.load(f)
            except:
                return {}
    return {}

def guardar_ultimo_sync():
    data = {
        'last_sync': datetime.now().isoformat(),
        'movies_count': len(leer_ids_existentes(MOVIES_BASE_FILE)),
        'shows_count': len(leer_ids_existentes(SHOWS_BASE_FILE))
    }
    with open(LAST_SYNC_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def sync_movies(headers, quick_mode=True):
    print("\n🎬 Syncing MOVIES...")
    last_sync = leer_ultimo_sync()
    start_at = None
    if quick_mode and last_sync.get('last_sync'):
        start_at = last_sync['last_sync']
        print(f"  ⚡ Quick mode: since {start_at[:10]}")
    else:
        print(f"  🔄 Full mode: all history")
    all_movies = []
    page = 1
    params = {"limit": 1000, "page": page}
    if start_at:
        params["start_at"] = start_at
    while True:
        print(f"  📄 Fetching page {page}...", end='\r')
        try:
            resp = requests.get(
                "https://api.trakt.tv/sync/history/movies",
                headers=headers,
                params=params,
                timeout=30
            )
            if resp.status_code != 200:
                print(f"\n❌ Error from Trakt: {resp.status_code} {resp.text}")
                break
            page_data = resp.json()
            if not page_data:
                break
            all_movies.extend(page_data)
            page += 1
            params["page"] = page
        except requests.exceptions.Timeout:
            print(f"\n⚠️ Timeout on page {page}, retrying...")
            time.sleep(2)
            continue
        except Exception as e:
            print(f"\n❌ Error: {e}")
            break
    print(f"  📊 Items fetched from Trakt: {len(all_movies)}")
    movies_dict = {}
    for item in all_movies:
        movie = item.get('movie', {})
        imdb_id = movie.get('ids', {}).get('imdb')
        title = movie.get('title')
        if imdb_id and imdb_id not in BLACKLIST:
            movies_dict[imdb_id] = {'imdb_id': imdb_id, 'title': title}
    print(f"  📊 Unique movies: {len(movies_dict)}")
    existentes = leer_ids_existentes(MOVIES_BASE_FILE)
    nuevas = [v for k, v in movies_dict.items() if k not in existentes]
    print(f"  ✅ Already synced: {len(existentes)}")
    print(f"  🆕 New to sync: {len(nuevas)}")
    return list(movies_dict.values()), nuevas

def sync_shows(headers, quick_mode=True):
    print("\n📺 Syncing SHOWS...")
    # Quick mode: watched endpoint
    try:
        resp = requests.get(
            "https://api.trakt.tv/sync/watched/shows",
            headers=headers,
            timeout=30
        )
        if resp.status_code != 200:
            print(f"\n⚠️ Error with watched endpoint, using full history...")
            return sync_shows_traditional(headers)
        watched_data = resp.json()
        print(f"  📊 Shows fetched: {len(watched_data)}")
        series_dict = {}
        for item in watched_data:
            show = item.get('show')
            if not show:
                continue
            imdb_id = show['ids'].get('imdb')
            title = show.get('title')
            if imdb_id and imdb_id not in BLACKLIST:
                series_dict[imdb_id] = {'imdb_id': imdb_id, 'title': title}
        print(f"  📊 Unique shows: {len(series_dict)}")
        existentes = leer_ids_existentes(SHOWS_BASE_FILE)
        nuevas = [v for k, v in series_dict.items() if k not in existentes]
        print(f"  ✅ Already synced: {len(existentes)}")
        print(f"  🆕 New to sync: {len(nuevas)}")
        return list(series_dict.values()), nuevas
    except Exception as e:
        print(f"\n⚠️ Error in quick mode: {e}, using full history...")
        return sync_shows_traditional(headers)

def sync_shows_traditional(headers):
    print(f"  🔄 Full mode: fetching show episode history")
    all_episodes = []
    page = 1
    max_pages = 2
    params = {"limit": 1000, "page": page}
    while page <= max_pages:
        print(f"  📄 Fetching page {page}...", end='\r')
        try:
            resp = requests.get(
                "https://api.trakt.tv/sync/history/shows",
                headers=headers,
                params=params,
                timeout=30
            )
            if resp.status_code != 200:
                print(f"\n❌ Error from Trakt: {resp.status_code} {resp.text}")
                break
            page_data = resp.json()
            if not page_data:
                break
            all_episodes.extend(page_data)
            page += 1
            params["page"] = page
        except requests.exceptions.Timeout:
            print(f"\n⚠️ Timeout on page {page}, retrying...")
            time.sleep(2)
            continue
        except Exception as e:
            print(f"\n❌ Error: {e}")
            break
    print(f"  📊 Episodes fetched: {len(all_episodes)}")
    series_dict = {}
    for item in all_episodes:
        show = item.get('show')
        if not show:
            continue
        imdb_id = show['ids'].get('imdb')
        title = show.get('title')
        if imdb_id and imdb_id not in BLACKLIST:
            series_dict[imdb_id] = {'imdb_id': imdb_id, 'title': title}
    print(f"  📊 Unique shows: {len(series_dict)}")
    existentes = leer_ids_existentes(SHOWS_BASE_FILE)
    nuevas = [v for k, v in series_dict.items() if k not in existentes]
    print(f"  ✅ Already synced: {len(existentes)}")
    print(f"  🆕 New to sync: {len(nuevas)}")
    return list(series_dict.values()), nuevas

def run_sync(quick_mode=True, safe_rebuild=False):
    print("=" * 70)
    print("🔄 INCREMENTAL SYNC TRAKT -> IMDb")
    if safe_rebuild:
        print("🛟 Mode: SAFE REBUILD (recreate local base files, no update exports)")
    if quick_mode:
        print("⚡ Mode: QUICK (recent changes only)")
    else:
        print("🔄 Mode: FULL (all history)")
    print("=" * 70)
    trakt_token = obtener_trakt_token()
    if not trakt_token:
        print("❌ Could not get Trakt token. Exiting.")
        sys.exit(1)
    headers = {
        "Content-Type": "application/json",
        "trakt-api-version": "2",
        "trakt-api-key": CLIENT_ID,
        "Authorization": f"Bearer {trakt_token['access_token']}"
    }
    todas_movies, nuevas_movies = sync_movies(headers, quick_mode)
    todas_shows, nuevas_shows = sync_shows(headers, quick_mode)

    if safe_rebuild:
        escribir_csv(MOVIES_BASE_FILE, todas_movies, 'movie')
        escribir_csv(SHOWS_BASE_FILE, todas_shows, 'show')
        if os.path.exists(MOVIES_UPDATE_FILE):
            os.remove(MOVIES_UPDATE_FILE)
        if os.path.exists(SHOWS_UPDATE_FILE):
            os.remove(SHOWS_UPDATE_FILE)
        guardar_log_sync(0, 0)
        guardar_ultimo_sync()
        print("\n" + "=" * 70)
        print("📊 SAFE REBUILD SUMMARY")
        print("=" * 70)
        print(f"🎬 Movies in rebuilt base: {len(todas_movies)}")
        print(f"📺 Shows in rebuilt base: {len(todas_shows)}")
        print("✅ Base files rebuilt. No update files were created, so nothing new to import.")
        print("=" * 70)
        return

    if nuevas_movies:
        agregar_al_csv_base(MOVIES_BASE_FILE, nuevas_movies, 'movie')
        print(f"\n  📝 Updated base file: {MOVIES_BASE_FILE}")
    if nuevas_shows:
        agregar_al_csv_base(SHOWS_BASE_FILE, nuevas_shows, 'show')
        print(f"  📝 Updated base file: {SHOWS_BASE_FILE}")
    if nuevas_movies:
        escribir_csv(MOVIES_UPDATE_FILE, nuevas_movies, 'movie')
        print(f"  ✨ Update file created: {MOVIES_UPDATE_FILE}")
    else:
        if os.path.exists(MOVIES_UPDATE_FILE):
            os.remove(MOVIES_UPDATE_FILE)
    if nuevas_shows:
        escribir_csv(SHOWS_UPDATE_FILE, nuevas_shows, 'show')
        print(f"  ✨ Update file created: {SHOWS_UPDATE_FILE}")
    else:
        if os.path.exists(SHOWS_UPDATE_FILE):
            os.remove(SHOWS_UPDATE_FILE)
    guardar_log_sync(len(nuevas_movies), len(nuevas_shows))
    guardar_ultimo_sync()
    print("\n" + "=" * 70)
    print("📊 SYNC SUMMARY")
    print("=" * 70)
    print(f"🎬 Movies: {len(todas_movies)} total, {len(nuevas_movies)} new")
    print(f"📺 Shows: {len(todas_shows)} total, {len(nuevas_shows)} new")
    if nuevas_movies:
        print(f"   - Import '{MOVIES_UPDATE_FILE}' to your IMDb list")
    if nuevas_shows:
        print(f"   - Import '{SHOWS_UPDATE_FILE}' to your IMDb list")
    if not nuevas_movies and not nuevas_shows:
        print("✅ Everything is up to date. No new content to import.")
    print("=" * 70)

if __name__ == "__main__":
    # Auto mode:
    # - If both base CSVs exist, assume ongoing maintenance and run full sync.
    # - If one is missing but there are signs of previous sync, safely rebuild bases (no update exports).
    # - If both are missing and no prior sync exists, assume first-time setup from exported JSON files.
    has_movies_base = os.path.exists(MOVIES_BASE_FILE)
    has_shows_base = os.path.exists(SHOWS_BASE_FILE)
    has_prior_sync = os.path.exists(LAST_SYNC_FILE)

    if has_movies_base and has_shows_base:
        print("Detected existing base CSV files. Running FULL sync mode...")
        run_sync(quick_mode=False)
    elif has_movies_base or has_shows_base or has_prior_sync:
        print("Detected missing/partial base files with prior sync data. Running SAFE REBUILD mode...")
        run_sync(quick_mode=False, safe_rebuild=True)
    else:
        print("Base CSV not found. Running FIRST-TIME setup mode...")
        manual_mode()
