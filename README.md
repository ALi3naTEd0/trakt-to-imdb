
# 🎬 Trakt to IMDb Importer

Simple tool to import your Trakt.tv watched movies and shows into IMDb.

## ✨ Features

- 🎬 Imports movies and shows from your Trakt.tv export
- 🔍 Gets IMDb IDs using the OMDb API (fallback if not present)
- 📝 Generates a CSV ready for IMDb import
- ⚡ Simple 4-step process

## 📋 Requirements

- Python 3.6+
- [Trakt.tv](https://trakt.tv) account
- [IMDb](https://www.imdb.com) account
- Browser with user script support (Chrome, Firefox, Edge, etc.)

## 🚀 Installation

1. Clone the repository:
```bash
git clone https://github.com/your-username/trakt-imdb.git
cd trakt-imdb
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```


## ⚙️ How to Use

This tool supports two modes:

### 1. Automatic Sync (Recommended)

Automatically syncs your Trakt history to IMDb using the Trakt API. This mode keeps your IMDb lists up to date with minimal effort.

**First time:**
```bash
python app.py
```

**Features:**
- Authenticates with Trakt (you’ll be prompted to authorize the app the first time or if your token expires)
- Downloads your watched movies and shows
- Compares with your existing IMDb CSVs and only exports new items
- Generates or updates:
  - `imdb_ready.csv` (all movies)
  - `imdb_ready_shows.csv` (all shows)
  - `imdb_ready_update.csv` (new movies since last sync)
  - `imdb_ready_shows_update.csv` (new shows since last sync)

**To force a full sync (not just recent changes):**
```bash
python app.py --full
```

**Authentication:**
- The first time, you’ll be shown a code and a URL to authorize the app with your Trakt account.
- A file `trakt_token.json` will be created and used for future syncs.
- If the token expires or is deleted, you’ll be prompted to re-authenticate.

### 2. Manual Mode (Offline Export)

If you prefer not to use the Trakt API, you can use your manual Trakt export:

1. Go to your Trakt.tv profile
2. Go to **Settings** → **Your Data**
3. Click **Export Your Data** and download the ZIP
4. Extract `watched-movies.json` and `watched-shows.json` from the `watched` folder
5. Place both files in this project folder

Then run:
```bash
python app.py --manual
```

This will generate `imdb_import.csv` with all IMDb IDs found in your export (using OMDb API as fallback if needed).

### Importing to IMDb

1. Install a user script manager:
   - **Chrome/Edge**: [Tampermonkey](https://chrome.google.com/webstore/detail/tampermonkey/dhdgffkkebhmkfjojejmpbldmpobfkfo)
   - **Firefox**: [Greasemonkey](https://addons.mozilla.org/firefox/addon/greasemonkey/) or [Tampermonkey](https://addons.mozilla.org/firefox/addon/tampermonkey/)
2. Install the [IMDb List Importer](https://greasyfork.org/en/scripts/23584-imdb-list-importer) user script
3. Go to your [IMDb Watchlist](https://www.imdb.com/list/watchlist) or any custom list
4. Use the import button to upload the generated CSV (choose the correct file for movies or shows)

**That’s it! Your IMDb list will be updated.**

## 📁 File Structure

```
trakt-imdb/
├── app.py              # Main script
├── requirements.txt    # Python dependencies
├── .gitignore          # Files excluded from Git
├── README.md           # This file
│
├── watched-movies.json # Your Trakt export (not in Git)
├── watched-shows.json  # Your Trakt export (not in Git)
├── imdb_import.csv     # IMDb IDs (not in Git)
```

## 🔑 OMDb API

This project uses the free OMDb API. The included key is limited to 1000 requests per day.

If you need to process more movies/shows:
1. Get your own API key at [OMDb API](http://www.omdbapi.com/apikey.aspx)
2. Replace `OMDB_KEY` in `app.py` with your key


## 🟢 Example Output

```
✓ Inception (2010) → tt1375666
✓ The Dark Knight (2008) → tt0468569
✓ Interstellar (2014) → tt0816692
✗ Not found: Some Obscure Movie (1999)
...
```

## 🐛 Troubleshooting

### Error: "File not found: watched-movies.json or watched-shows.json"
**Solution**: Make sure you exported your data from Trakt and copied both files into the project folder.

### Some movies/shows are not found
**Explanation**: This can happen if:
- The title in Trakt is different from IMDb
- The movie/show is very new or obscure
- The movie/show is not in the OMDb database

**Solution**: You can add these manually to your IMDb list.

### API Error: "Request limit exceeded"
**Solution**: You have reached the daily limit of 1000 requests. Wait 24 hours or get your own OMDb API key.

### The extension does not appear in IMDb
**Solution**:
1. Make sure Tampermonkey/Greasemonkey is enabled
2. Check that the IMDb List Importer script is installed and enabled
3. Reload the IMDb page

## 📝 CSV Format

The script generates a file in the format expected by IMDb:

```csv
const
tt1375666
tt0468569
tt0816692
```

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a branch for your feature (`git checkout -b feature/YourFeature`)
3. Commit your changes (`git commit -m 'Add a new feature'`)
4. Push to your branch (`git push origin feature/YourFeature`)
5. Open a Pull Request


## 📝 License

This project is open source and available under the MIT License. See the LICENSE file for details.

## ⚠️ Disclaimer

This project is not affiliated with Trakt.tv, IMDb, or OMDb. It is an open-source tool to help migrate your data between platforms.

## 🙏 Acknowledgements

- [Trakt.tv](https://trakt.tv) for their data export feature
- [OMDb API](http://www.omdbapi.com/) for their free API
- [IMDb List Importer](https://greasyfork.org/en/scripts/23584-imdb-list-importer) for the import extension

---

**Enjoy your movies and shows on IMDb! 🎬**

