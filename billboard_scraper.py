"""
Billboard Hot 100 Chart Scraper

This script scrapes the Billboard Hot 100 chart and extracts song rankings,
artist information, and chart metrics.
"""

import requests
import bs4
import pandas as pd
import numpy as np
import time

# Optional Selenium imports for dynamic content
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False


def scrape_billboard_hot100(url="https://www.billboard.com/charts/hot-100/", use_selenium=False):
    """
    Scrape the Billboard Hot 100 chart from the given URL.
    
    Args:
        url (str): URL to scrape (default: Billboard Hot 100)
        use_selenium (bool): Force use of Selenium for JavaScript-heavy content (default: False)
        
    Returns:
        pd.DataFrame: DataFrame containing chart data with columns:
                     Rank, Song, Artist, Last Week, Peak Position, Weeks on Chart
    
    Notes:
        - First attempts to scrape with requests + BeautifulSoup for speed
        - Falls back to Selenium if initial scrape fails or returns few results
        - Requires Chrome/Chromium and chromedriver for Selenium functionality
    """
    # Try initial requests-based approach first (faster, no browser needed)
    if not use_selenium:
        try:
            df = _scrape_with_requests(url)
            if df is not None and len(df) > 20:
                return df
            elif df is not None:
                print(f"Warning: Only {len(df)} rows extracted. Attempting Selenium fallback...\n")
            else:
                print("Initial scrape returned no data. Attempting Selenium fallback...\n")
        except Exception as e:
            print(f"Requests-based scraping failed: {e}. Attempting Selenium fallback...\n")
    
    # Fall back to Selenium for dynamic content
    if SELENIUM_AVAILABLE:
        try:
            return _scrape_with_selenium(url)
        except Exception as e:
            print(f"Selenium scraping also failed: {e}")
            return None
    else:
        print("Selenium not installed. Install with: pip install selenium")
        return None


def _scrape_with_requests(url):
    """
    Scrape using requests and BeautifulSoup (faster, no browser required).
    
    Args:
        url (str): URL to scrape
        
    Returns:
        pd.DataFrame or None: Extracted chart data
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # Raise an exception for bad status codes
        
        soup = bs4.BeautifulSoup(response.text, 'html.parser')
        
        # Billboard's chart rows are ul elements with 'o-chart-results-list-row' class
        rows = soup.find_all('ul', {'class': lambda x: x and 'o-chart-results-list-row' in str(x)})
        
        print(f"Found {len(rows)} chart rows with requests\n")
        
        # Extract data from each row
        row_data = []
        for r in rows:
            # Get rank - first span with c-label class
            rank_span = r.find('span', {'class': 'c-label'})
            rank = rank_span.get_text(strip=True) if rank_span else ''
            
            # Get song title - h3 with c-title class
            song_elem = r.find('h3', {'class': 'c-title'})
            song = song_elem.get_text(strip=True) if song_elem else ''
            
            # Get all spans with c-label class
            c_labels = r.find_all('span', {'class': 'c-label'})
            
            # Extract metadata: artist[1], last_week[2], peak_pos[3], weeks[4]
            artist = c_labels[1].get_text(strip=True) if len(c_labels) > 1 else ''
            last_week = c_labels[2].get_text(strip=True) if len(c_labels) > 2 else ''
            peak_pos = c_labels[3].get_text(strip=True) if len(c_labels) > 3 else ''
            weeks = c_labels[4].get_text(strip=True) if len(c_labels) > 4 else ''
            
            if rank and song:
                row_data.append([rank, song, artist, last_week, peak_pos, weeks])
        
        print(f"Extracted {len(row_data)} data rows\n")
        
        # Create DataFrame
        header = ['Rank', 'Song', 'Artist', 'Last Week', 'Peak Position', 'Weeks on Chart']
        
        if row_data:
            df = pd.DataFrame(data=row_data, columns=header)
            return df
        else:
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"Error with requests method: {e}")
        return None


def _scrape_with_selenium(url):
    """
    Scrape using Selenium for JavaScript-rendered content.
    
    Args:
        url (str): URL to scrape
        
    Returns:
        pd.DataFrame or None: Extracted chart data
    """
    driver = None
    try:
        print("Launching Selenium browser...\n")
        
        # Configure Chrome options
        options = webdriver.ChromeOptions()
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        # Uncomment the line below to run in headless mode (no visible browser window)
        # options.add_argument('--headless')
        
        driver = webdriver.Chrome(options=options)
        driver.get(url)
        
        # Wait for chart rows to load
        print("Waiting for page to load...")
        WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "ul[class*='o-chart-results-list-row']")
            )
        )
        
        time.sleep(2)  # Additional wait for content stabilization
        
        html = driver.page_source
        soup = bs4.BeautifulSoup(html, 'html.parser')
        
        # Billboard's chart rows are ul elements with 'o-chart-results-list-row' class
        rows = soup.find_all('ul', {'class': lambda x: x and 'o-chart-results-list-row' in str(x)})
        
        print(f"Found {len(rows)} chart rows with Selenium\n")
        
        # Extract data from each row
        row_data = []
        for r in rows:
            # Get rank - first span with c-label class
            rank_span = r.find('span', {'class': 'c-label'})
            rank = rank_span.get_text(strip=True) if rank_span else ''
            
            # Get song title - h3 with c-title class
            song_elem = r.find('h3', {'class': 'c-title'})
            song = song_elem.get_text(strip=True) if song_elem else ''
            
            # Get all spans with c-label class
            c_labels = r.find_all('span', {'class': 'c-label'})
            
            # Extract metadata: artist[1], last_week[2], peak_pos[3], weeks[4]
            artist = c_labels[1].get_text(strip=True) if len(c_labels) > 1 else ''
            last_week = c_labels[2].get_text(strip=True) if len(c_labels) > 2 else ''
            peak_pos = c_labels[3].get_text(strip=True) if len(c_labels) > 3 else ''
            weeks = c_labels[4].get_text(strip=True) if len(c_labels) > 4 else ''
            
            if rank and song:
                row_data.append([rank, song, artist, last_week, peak_pos, weeks])
        
        print(f"Extracted {len(row_data)} data rows\n")
        
        # Create DataFrame
        header = ['Rank', 'Song', 'Artist', 'Last Week', 'Peak Position', 'Weeks on Chart']
        
        if row_data:
            df = pd.DataFrame(data=row_data, columns=header)
            return df
        else:
            return None
            
    except Exception as e:
        print(f"Error with Selenium method: {e}")
        return None
        
    finally:
        if driver:
            driver.quit()


if __name__ == "__main__":
    import sys
    
    # Allow command line argument to force Selenium
    use_selenium = '--selenium' in sys.argv
    
    print("=" * 60)
    print("Billboard Hot 100 Chart Scraper")
    print("=" * 60)
    print(f"Method: {'Selenium (forced)' if use_selenium else 'Requests (with Selenium fallback)'}\\n")
    
    # Scrape the chart
    df = scrape_billboard_hot100(use_selenium=use_selenium)
    
    if df is not None:
        # Display top 20 songs
        print(df.head(20).to_string(index=False))
        
        # Optionally save to CSV
        df.to_csv('billboard_hot100.csv', index=False)
        print(f"\\nSuccess! Data saved to billboard_hot100.csv ({len(df)} rows)")
    else:
        print("\\nError: Failed to scrape data from Billboard.")
        print("Troubleshooting:")
        print("  - Check your internet connection")
        print("  - Try running with --selenium flag")
        print("  - Ensure Chrome and chromedriver are installed for Selenium")
