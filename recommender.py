import os
import sys
import pandas as pd

# Ensure UTF-8 output encoding for Windows consoles
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr.encoding != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8')

def calculate_score(title, content):
    """Calculates recommendation score based on occurrences of keyword targets."""
    # List of key focus words
    keywords = ["AI", "생성형 AI", "생성형AI", "자동화", "클라우드", "데이터", "보안", "디지털 전환", "디지털전환", "인공지능"]
    
    title_upper = str(title).upper()
    content_upper = str(content).upper()
    
    title_score = 0
    content_score = 0
    
    for kw in keywords:
        kw_upper = kw.upper()
        # Count frequency in title with a weight multiplier of 10
        title_score += title_upper.count(kw_upper) * 10
        # Count frequency in content with a weight multiplier of 1
        content_score += content_upper.count(kw_upper) * 1
        
    return title_score + content_score

def run_recommender():
    print("=== [Info Recommender] Starting Scoring and Recommendation ===")
    
    cleaned_path = 'data/processed/cleaned_policy_news.csv'
    processed_dir = 'data/processed'
    
    if not os.path.exists(cleaned_path):
        print(f"Error: Cleaned data file '{cleaned_path}' does not exist.")
        return
        
    # Read cleaned data
    df = pd.read_csv(cleaned_path)
    print(f"Total cleaned articles to score: {len(df)}")
    
    if len(df) == 0:
        print("Warning: Cleaned dataset is empty.")
        return
        
    # Calculate scores
    df['score'] = df.apply(lambda row: calculate_score(row['title'], row['content']), axis=1)
    
    # Sort by score descending, then by date descending for fresh news
    df_sorted = df.sort_values(by=['score', 'date'], ascending=[False, False])
    
    # Select Top 20
    top_20 = df_sorted.head(20).copy()
    
    # Save recommended articles
    rec_path = os.path.join(processed_dir, 'recommended_policy_news.csv')
    top_20.to_csv(rec_path, index=False, encoding='utf-8-sig')
    print(f"Saved Top {len(top_20)} recommended articles to {rec_path}")
    
    # Print top 5 for evaluation
    print("\n" + "="*40)
    print("=== [Top 5 Recommended Articles] ===")
    for idx, row in enumerate(top_20.head(5).itertuples(), 1):
        print(f"{idx}. [{row.score} pts] {row.title} ({row.date})")
    print("="*40 + "\n")
    
    return top_20.head(5)

if __name__ == '__main__':
    run_recommender()
