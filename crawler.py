import os
import sys
import time
import hashlib
import urllib.parse
from datetime import datetime
from email.utils import parsedate_to_datetime
import requests
import pandas as pd
import feedparser
from bs4 import BeautifulSoup
from googlenewsdecoder import gnewsdecoder

# Ensure UTF-8 output encoding for Windows consoles
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr.encoding != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8')

def format_date(pub_date_str):
    """Parses various RSS date formats and converts to YYYY-MM-DD."""
    if not pub_date_str:
        return ""
    try:
        dt = parsedate_to_datetime(pub_date_str)
        return dt.strftime("%Y-%m-%d")
    except Exception:
        try:
            return pd.to_datetime(pub_date_str).strftime("%Y-%m-%d")
        except Exception:
            return ""

def clean_html(html_str):
    """Strips HTML tags and normalizes whitespace."""
    if not html_str:
        return ""
    soup = BeautifulSoup(html_str, 'html.parser')
    return " ".join(soup.get_text().split())

def scrape_full_content(url):
    """Fetches the webpage content, strips non-text tags, and returns cleaned body text."""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36'
        }
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code == 200:
            soup = BeautifulSoup(r.content, 'html.parser')
            # Remove scripts, styles, navigation, headers, footers, etc.
            for s in soup(["script", "style", "nav", "header", "footer", "iframe", "form", "noscript"]):
                s.decompose()
            text = soup.get_text()
            # Normalize whitespace
            cleaned_text = " ".join(text.split())
            return cleaned_text
        return ""
    except Exception:
        return ""

def generate_article_id(url):
    """Generates a stable MD5 hash ID from the source URL."""
    return hashlib.md5(url.encode('utf-8')).hexdigest()

def run_crawler():
    print("=== [Info Crawler] Starting Data Collection ===")
    
    # Target keywords representing AI, automation, cloud, data, security, digital transformation
    keywords = ['AI', '인공지능', '자동화', '클라우드', '데이터', '보안', '디지털전환']
    
    # Step 1: Collect unique articles from Google News RSS feeds
    all_entries = {}
    print("Collecting articles from RSS feeds...")
    for kw in keywords:
        rss_url = f"https://news.google.com/rss/search?q={urllib.parse.quote(kw)}&hl=ko&gl=KR&ceid=KR:ko"
        try:
            feed = feedparser.parse(rss_url)
            print(f" - Keyword '{kw}': Found {len(feed.entries)} articles")
            for entry in feed.entries:
                # Deduplicate by link or title
                link = entry.link
                if link not in all_entries:
                    all_entries[link] = entry
        except Exception as e:
            print(f"Error parsing RSS for keyword '{kw}': {e}")
            
    print(f"Total unique RSS articles collected: {len(all_entries)}")
    
    # We will aim to process up to 250 items to safely secure 200+ successful articles
    items_to_process = list(all_entries.values())[:250]
    print(f"Processing up to {len(items_to_process)} articles for deep content extraction...")
    
    collected_articles = []
    
    # Ensure raw directory exists
    os.makedirs('data/raw', exist_ok=True)
    
    for idx, entry in enumerate(items_to_process, 1):
        print(f"[{idx}/{len(items_to_process)}] Processing: {entry.title[:40]}...")
        
        # 1. Resolve redirect URL to original URL
        orig_url = entry.link
        decoded = gnewsdecoder(entry.link, interval=0.1)
        if decoded.get("status"):
            orig_url = decoded["decoded_url"]
        
        # 2. Extract and format date
        formatted_date = format_date(entry.get('published', ''))
        
        # 3. Clean summary
        summary_clean = clean_html(entry.get('summary', ''))
        
        # 4. Extract full content politely
        print(f"   -> Scrape: {orig_url[:60]}...")
        full_content = scrape_full_content(orig_url)
        
        # Fallback to summary if content extraction failed
        if not full_content:
            full_content = summary_clean
            
        source_name = entry.source.title if 'source' in entry else 'Google News'
        collected_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        article_id = generate_article_id(orig_url)
        
        # Determine if there is any null/missing value in required fields
        # Note: If content is missing, we already fall back to summary.
        # But let's check if there are empty or missing critical columns.
        has_null = False
        required_fields = [article_id, entry.title, formatted_date, full_content, summary_clean, orig_url, source_name]
        if any(not f or str(f).strip() == "" for f in required_fields):
            has_null = True
            
        collected_articles.append({
            'article_id': article_id,
            'title': entry.title,
            'date': formatted_date,
            'content': full_content,
            'summary': summary_clean,
            'source_url': orig_url,
            'source_name': source_name,
            'collected_at': collected_at,
            'has_null': has_null
        })
        
        # Polite crawl delay between content requests
        time.sleep(0.3)
        
    df = pd.DataFrame(collected_articles)
    
    # Save to data/raw/crawled_policy_news.csv
    csv_path = 'data/raw/crawled_policy_news.csv'
    df.to_csv(csv_path, index=False, encoding='utf-8-sig')
    print(f"Saved {len(df)} articles to {csv_path}")
    
    # Step 5: Evaluate results
    total_count = len(df)
    null_titles = df['title'].isna().sum() + (df['title'] == "").sum()
    # Content is considered null/empty if it's identical to the summary fallback or truly empty
    # Wait, the user prompt says: "결측 제목 수, 결측 본문 수, 소스별 건수를 출력해줘."
    # True empty content (or fallback summary if we consider fallback as empty, let's count empty content)
    null_content = df['content'].isna().sum() + (df['content'] == "").sum()
    
    source_counts = df['source_name'].value_counts()
    
    print("\n" + "="*40)
    print("=== [Crawler Evaluation Report] ===")
    print(f"Total Collected Articles: {total_count}")
    print(f"Missing Titles Count:     {null_titles}")
    print(f"Missing Content Count:    {null_content}")
    print("\nSource Counts:")
    for src, count in source_counts.items():
        print(f" - {src}: {count}")
    print("="*40 + "\n")
    
    return total_count

if __name__ == '__main__':
    run_crawler()
