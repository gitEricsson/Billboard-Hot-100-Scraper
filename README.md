# Billboard Hot 100 Scraper

A Python web scraper that extracts the current Billboard Hot 100 chart data including song rankings, artist information, and chart metrics.

## Features

- Scrapes the Billboard Hot 100 chart from billboard.com
- Extracts song rank, title, artist, last week's position, peak position, and weeks on chart
- Returns data as a pandas DataFrame for easy analysis
- Saves results to CSV format
- **Intelligent scraping**: First attempts fast requests-based scraping, automatically falls back to Selenium for dynamic content
- **Selenium integration**: Optional browser automation for JavaScript-heavy pages
- Error handling for network issues and scraping failures

## Installation

1. Clone this repository or download the files
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### As a Script

Run the scraper directly from the command line:

```bash
python billboard_scraper.py
```

This will scrape the chart, display the top 20 songs, and save the results to `billboard_hot100.csv`.

### As a Module

Import the scraper in your own Python code:

```python
from billboard_scraper import scrape_billboard_hot100

# Get the chart data
df = scrape_billboard_hot100()

# Display top 10 songs
print(df.head(10))

# Filter by specific artist
artist_songs = df[df['Artist'] == 'Taylor Swift']
print(artist_songs)
```

### Advanced: Using Selenium for Dynamic Content

The scraper automatically falls back to Selenium if the standard requests method fails or returns incomplete data. You can also force Selenium mode:

**Command line:**

```bash
python billboard_scraper.py --selenium
```

**In Python code:**

```python
from billboard_scraper import scrape_billboard_hot100

# Force Selenium mode
df = scrape_billboard_hot100(use_selenium=True)
print(df.head(10))
```

**Setting up Selenium:**

1. Install Selenium: `pip install selenium`
2. Download [ChromeDriver](https://chromedriver.chromium.org/) matching your Chrome version
3. Add ChromeDriver to your PATH or specify its location

### How the Fail-Safe Works

The scraper uses an intelligent approach:

1. **First attempt**: Uses fast `requests` + `BeautifulSoup` (no browser required)
2. **Automatic fallback**: If initial scrape returns <20 rows or fails, automatically tries Selenium
3. **Graceful degradation**: Provides helpful error messages if both methods fail

Example flow:

```
Try Requests Method
    ├─ Success (20+ rows) → Return data
    ├─ Partial data (<20 rows) → Fallback to Selenium
    └─ Failed → Fallback to Selenium
        ├─ Success → Return data
        └─ Failed → Error message
```

## Output

The scraper returns a pandas DataFrame with the following columns:

| Column         | Description                  |
| -------------- | ---------------------------- |
| Rank           | Chart position (1-100)       |
| Song           | Song title                   |
| Artist         | Artist name                  |
| Last Week      | Position in previous week    |
| Peak Position  | Highest position reached     |
| Weeks on Chart | Number of weeks on the chart |

## Dependencies

**Core dependencies:**

- `requests` - HTTP library for fetching web pages
- `beautifulsoup4` - HTML parsing library
- `pandas` - Data analysis and manipulation
- `numpy` - Numerical computing

**Optional (for Selenium fail-safe):**

- `selenium` - Browser automation for JavaScript-heavy content
- Chrome/Chromium browser + ChromeDriver

See `requirements.txt` for specific versions. Selenium is included but optional - the scraper works fine without it using the requests fallback mechanism.

## Notes

- **Default behavior**: Uses fast requests-based scraping with automatic Selenium fallback
- Billboard's HTML structure may change - the scraper will handle most changes gracefully
- Respect Billboard's terms of service and robots.txt when using this scraper
- Consider adding delays between requests if scraping multiple times
- Selenium mode runs with sandbox disabled for compatibility; you can modify options in the code if needed
- For headless mode (no visible browser), uncomment `--headless` in the Selenium options

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

Created as part of a data engineering personal practice project.
