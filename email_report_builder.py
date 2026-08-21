import os
import sys
import pandas as pd

# Ensure UTF-8 output encoding for Windows consoles
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr.encoding != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8')

def build_email_reports():
    print("=== [Email Report Builder] Starting Preview File Generation ===")
    
    rec_path = 'data/processed/recommended_policy_news.csv'
    reports_dir = 'reports'
    os.makedirs(reports_dir, exist_ok=True)
    
    if not os.path.exists(rec_path):
        print(f"Error: Recommended articles file '{rec_path}' does not exist.")
        return
        
    df = pd.read_csv(rec_path)
    print(f"Loaded {len(df)} recommended articles.")
    
    if len(df) == 0:
        print("Warning: Dataset is empty. Cannot generate report preview.")
        return
        
    # --- 1. Build HTML Report Preview ---
    html_items = []
    for idx, row in enumerate(df.itertuples(), 1):
        # Format some details
        score = int(row.score) if hasattr(row, 'score') else 0
        date = row.date if hasattr(row, 'date') else "N/A"
        source = row.source_name if hasattr(row, 'source_name') else "알 수 없음"
        title = row.title if hasattr(row, 'title') else "제목 없음"
        summary = row.summary if hasattr(row, 'summary') else "요약 정보가 없습니다."
        url = row.source_url if hasattr(row, 'source_url') else "#"
        
        item_html = f"""
        <div class="card">
            <div class="card-header">
                <span class="badge score-badge">★ 추천 {score}점</span>
                <span class="rank-badge">#{idx}</span>
            </div>
            <h2 class="card-title">{title}</h2>
            <div class="card-meta">
                <span class="meta-item">📅 {date}</span>
                <span class="meta-item">📰 {source}</span>
            </div>
            <p class="card-summary">{summary}</p>
            <div class="card-actions">
                <a href="{url}" target="_blank" class="btn">원문 보기 →</a>
            </div>
        </div>
        """
        html_items.append(item_html)
        
    joined_html_items = "\n".join(html_items)
    
    # Modern responsive CSS inside the HTML
    html_template = f"""<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>IT 핵심 정책 및 트렌드 요약 리포트 (미리보기)</title>
    <style>
        body {{
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif;
            background-color: #f3f4f6;
            margin: 0;
            padding: 20px;
            color: #1f2937;
            line-height: 1.6;
        }}
        .container {{
            max-width: 800px;
            margin: 0 auto;
            background: #ffffff;
            border-radius: 12px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
            overflow: hidden;
            padding: 30px;
        }}
        header {{
            border-bottom: 2px solid #e5e7eb;
            padding-bottom: 20px;
            margin-bottom: 30px;
            text-align: center;
        }}
        header h1 {{
            color: #4f46e5;
            margin: 0 0 10px 0;
            font-size: 28px;
            font-weight: 800;
        }}
        header p {{
            color: #4b5563;
            margin: 0;
            font-size: 16px;
        }}
        .preview-tag {{
            display: inline-block;
            background-color: #fef3c7;
            color: #d97706;
            padding: 4px 12px;
            border-radius: 9999px;
            font-size: 12px;
            font-weight: bold;
            margin-bottom: 15px;
            border: 1px solid #fde68a;
        }}
        .card {{
            background: #ffffff;
            border: 1px solid #e5e7eb;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
            transition: transform 0.2s, box-shadow 0.2s;
        }}
        .card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05);
            border-color: #cbd5e1;
        }}
        .card-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
        }}
        .badge {{
            display: inline-block;
            padding: 4px 10px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 600;
        }}
        .score-badge {{
            background-color: #e0e7ff;
            color: #4f46e5;
        }}
        .rank-badge {{
            font-size: 16px;
            font-weight: 700;
            color: #9ca3af;
        }}
        .card-title {{
            margin: 0 0 10px 0;
            font-size: 20px;
            font-weight: 700;
            color: #111827;
        }}
        .card-meta {{
            font-size: 13px;
            color: #6b7280;
            margin-bottom: 12px;
            display: flex;
            gap: 15px;
        }}
        .meta-item {{
            display: flex;
            align-items: center;
        }}
        .card-summary {{
            color: #374151;
            font-size: 14.5px;
            margin: 0 0 15px 0;
            text-align: justify;
        }}
        .card-actions {{
            text-align: right;
        }}
        .btn {{
            display: inline-block;
            background-color: #4f46e5;
            color: white;
            text-decoration: none;
            padding: 8px 16px;
            border-radius: 6px;
            font-size: 13px;
            font-weight: 600;
            transition: background-color 0.2s;
        }}
        .btn:hover {{
            background-color: #4338ca;
        }}
        footer {{
            margin-top: 40px;
            border-top: 1px solid #e5e7eb;
            padding-top: 20px;
            text-align: center;
            font-size: 12px;
            color: #9ca3af;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <span class="preview-tag">📝 리포트 미리보기 모드 (Preview Mode)</span>
            <h1>IT 핵심 트렌드 및 정책 요약 리포트</h1>
            <p>인공지능, 자동화, 클라우드, 데이터, 보안 분야 추천 Top 20 뉴스피드</p>
        </header>
        
        <div class="list">
            {joined_html_items}
        </div>
        
        <footer>
            <p>본 메일은 수강생 과제용 뉴스 자동 크롤러 및 요약 시스템에서 전송된 테스트용 리포트 미리보기 파일입니다.</p>
            <p>© 2026 IT Info Crawler. All rights reserved.</p>
        </footer>
    </div>
</body>
</html>
"""
    
    html_out_path = os.path.join(reports_dir, 'email_preview.html')
    with open(html_out_path, 'w', encoding='utf-8') as f:
        f.write(html_template)
    print(f"Generated HTML Preview: {html_out_path}")
    
    # --- 2. Build Text Report Preview ---
    text_items = []
    text_items.append("======================================================================")
    text_items.append("   [미리보기] IT 핵심 트렌드 및 정책 요약 리포트 (Text Mode)   ")
    text_items.append("======================================================================\n")
    text_items.append("인공지능, 자동화, 클라우드, 데이터, 보안 분야의 추천 뉴스 Top 20 리포트입니다.\n\n")
    
    for idx, row in enumerate(df.itertuples(), 1):
        score = int(row.score) if hasattr(row, 'score') else 0
        date = row.date if hasattr(row, 'date') else "N/A"
        source = row.source_name if hasattr(row, 'source_name') else "알 수 없음"
        title = row.title if hasattr(row, 'title') else "제목 없음"
        summary = row.summary if hasattr(row, 'summary') else "요약 정보가 없습니다."
        url = row.source_url if hasattr(row, 'source_url') else "#"
        
        item_text = (
            f"[{idx}] {title}\n"
            f" - 추천 점수: {score}점 | 발행일: {date} | 출처: {source}\n"
            f" - 요약: {summary}\n"
            f" - 원문 링크: {url}\n"
            f"----------------------------------------------------------------------"
        )
        text_items.append(item_text)
        
    text_items.append("\n* 본 리포트는 텍스트 미리보기 파일입니다. 실제 이메일 발송 시 HTML 형식을 기본 권장합니다.")
    text_items.append("© 2026 IT Info Crawler. All rights reserved.")
    
    joined_text = "\n".join(text_items)
    text_out_path = os.path.join(reports_dir, 'email_preview.txt')
    with open(text_out_path, 'w', encoding='utf-8') as f:
        f.write(joined_text)
    print(f"Generated TXT Preview: {text_out_path}")
    
    print("=== [Email Report Builder] Successfully Finished! ===")

if __name__ == '__main__':
    build_email_reports()
