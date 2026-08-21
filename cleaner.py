import os
import re
import sys
import pandas as pd

# Ensure UTF-8 output encoding for Windows consoles
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr.encoding != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8')

def clean_text(text):
    """Cleans text of typical reporter credit, emails, ads, and redundant spaces."""
    if not isinstance(text, str) or not text.strip():
        return ""
    
    # 1. Remove email addresses
    text = re.sub(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', '', text)
    
    # 2. Remove typical copyright and distribution disclaimer patterns
    patterns_to_remove = [
        r'무단\s*전재\s*및\s*재배포\s*금지',
        r'저작권자\s*ⓒ\s*.*?\s*금지',
        r'Copyrights\s*ⓒ\s*.*?\s*All\s*rights\s*reserved',
        r'All\s*rights\s*reserved',
        r'\[.*?기자\s*\]',
        r'\(.*?기자\s*\)',
        r'\w{2,4}\s*기자\s*=\s*',
        r'기사제보\s*및\s*보도자료',
        r'재배포\s*금지',
    ]
    for pattern in patterns_to_remove:
        text = re.sub(pattern, '', text, flags=re.IGNORECASE)
        
    # 3. Clean up HTML tag leftovers if any
    text = re.sub(r'<[^>]+>', '', text)
    
    # 4. Clean up multiple whitespaces
    text = " ".join(text.split())
    return text

def run_cleaner():
    print("=== [Info Cleaner] Starting Data Cleaning ===")
    
    raw_path = 'data/raw/crawled_policy_news.csv'
    processed_dir = 'data/processed'
    os.makedirs(processed_dir, exist_ok=True)
    
    if not os.path.exists(raw_path):
        print(f"Error: Raw data file '{raw_path}' does not exist.")
        return
        
    # Read raw data
    df = pd.read_csv(raw_path)
    initial_rows = len(df)
    print(f"Initial raw articles: {initial_rows}")
    
    # Step 1: Remove rows with missing critical fields (title or content)
    df = df.dropna(subset=['title', 'content'])
    df = df[(df['title'].str.strip() != "") & (df['content'].str.strip() != "")]
    after_null_removal = len(df)
    null_removed_count = initial_rows - after_null_removal
    print(f" - Dropped {null_removed_count} rows due to empty title/content")
    
    # Step 2: Clean the content of each article
    df['content'] = df['content'].apply(clean_text)
    df['title'] = df['title'].apply(clean_text)
    
    # Step 3: Remove too short content (under 100 characters)
    # This filters out low quality/scraped pages or raw redirect errors
    length_threshold = 100
    df = df[df['content'].str.len() >= length_threshold]
    after_length_filter = len(df)
    short_removed_count = after_null_removal - after_length_filter
    print(f" - Dropped {short_removed_count} rows with content shorter than {length_threshold} chars")
    
    # Step 4: Deduplicate based on URL and Title similarity
    # Drop exact URL duplicates
    df = df.drop_duplicates(subset=['source_url'])
    after_url_dedup = len(df)
    url_duplicates_count = after_length_filter - after_url_dedup
    
    # Drop exact Title duplicates (clean space comparison)
    df['title_clean'] = df['title'].str.replace(r'\s+', '', regex=True)
    df = df.drop_duplicates(subset=['title_clean'])
    df = df.drop(columns=['title_clean'])
    after_title_dedup = len(df)
    title_duplicates_count = after_url_dedup - after_title_dedup
    
    total_dedup_count = url_duplicates_count + title_duplicates_count
    print(f" - Removed {url_duplicates_count} URL duplicates and {title_duplicates_count} Title duplicates (Total {total_dedup_count} duplicates removed)")
    
    # Save cleaned data to data/processed/cleaned_policy_news.csv
    cleaned_path = os.path.join(processed_dir, 'cleaned_policy_news.csv')
    df.to_csv(cleaned_path, index=False, encoding='utf-8-sig')
    print(f"Saved {len(df)} cleaned articles to {cleaned_path}")
    print(f"============================================\n")
    
    return {
        'initial_rows': initial_rows,
        'null_removed': null_removed_count,
        'short_removed': short_removed_count,
        'duplicates_removed': total_dedup_count,
        'final_rows': len(df)
    }

if __name__ == '__main__':
    run_cleaner()
