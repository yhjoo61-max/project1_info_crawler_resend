# 📰 IT 핵심 트렌드 및 정책 뉴스 요약 크롤러 & 메일 발송기

본 프로젝트는 AI, 자동화, 클라우드, 데이터, 보안, 디지털 전환 분야의 뉴스를 공개 RSS를 활용해 자동으로 크롤링하고 정제하여, 개인화 추천 순위를 도출하고 이메일 리포트로 전송해 주는 패키지입니다.

코딩을 처음 접하는 수강생분들도 단 몇 개의 명령어 실행과 간단한 설정만으로 전체 파이프라인을 구동해 볼 수 있도록 설계되었습니다.

---

## 📂 폴더 및 주요 파일 구조

```text
project1_info_crawler_resend/
├── data/
│   ├── raw/                  # 크롤링된 원본 데이터 저장 폴더
│   │   └── crawled_policy_news.csv
│   └── processed/            # 정제 및 추천 처리된 데이터 저장 폴더
│       ├── cleaned_policy_news.csv
│       └── recommended_policy_news.csv
├── reports/                  # 이메일 리포트 미리보기 및 로그 폴더
│   ├── email_preview.html    # 시각적 반응형 이메일 템플릿
│   ├── email_preview.txt     # 텍스트 전용 이메일 템플릿
│   └── resend_send_log.csv   # 이메일 발송 이력 기록 파일
├── logs/                     # 에러 로그 추적 폴더
│   └── resend_error_log.txt  # 메일 발송 에러 상세 로그
├── requirements.txt          # 필요 외부 라이브러리 목록
├── .env.example              # 환경 변수 설정 샘플 파일
├── crawler.py                # 1단계: 공개 RSS 뉴스 수집기
├── cleaner.py                # 2단계: 불필요 문구 제거 및 본문 정제기
├── recommender.py            # 3단계: 가중치 기반 개인화 추천 점수 계산기
├── email_report_builder.py   # 4단계: HTML/TXT 리포트 템플릿 제작기
└── send_resend_email.py      # 5단계: Resend API 이메일 발송 프로그램
```

---

## 🚀 사용법 및 실행 단계 (Step-by-Step)

### 1단계. 관련 라이브러리 설치
터미널을 열고 다음 명령어를 실행해 필요한 라이브러리를 설치합니다.
```bash
pip install -r requirements.txt
```

### 2단계. 뉴스 데이터 크롤링 (수집)
공개 RSS 피드에서 AI, 클라우드, 데이터 등 관심 뉴스를 수집합니다. (기본 250건 수집)
```bash
python crawler.py
```

### 3단계. 데이터 정제 및 중복 제거
불필요한 광고, 기자명, 깨진 기사를 삭제하고 중복된 뉴스를 정리합니다.
```bash
python cleaner.py
```

### 4단계. 추천 기사 선별
가중치 알고리즘을 이용해 상위 20개의 핵심 뉴스를 추출합니다.
```bash
python recommender.py
```

### 5단계. 이메일 미리보기 리포트 생성
추천된 뉴스를 바탕으로 시각적인 HTML과 텍스트 이메일 템플릿을 생성합니다.
```bash
python email_report_builder.py
```

### 6단계. 실제 이메일 발송 설정 및 전송
1. 본 폴더에 `.env` 파일을 생성합니다.
2. `.env.example` 파일의 내용을 복사해서 `.env` 파일에 붙여넣습니다.
3. [Resend](https://resend.com)에 가입한 후 발급받은 API 키를 `RESEND_API_KEY`에 기입합니다.
4. `ENABLE_REAL_EMAIL_SEND`를 `true`로 수정한 후 아래 프로그램을 실행합니다.
```bash
python send_resend_email.py
```

---

## 🛠️ 평가 및 확인 방법
- 수집된 원본 데이터는 `data/raw/crawled_policy_news.csv`에서 확인할 수 있습니다.
- 발송한 이메일 리포트 미리보기는 `reports/email_preview.html` 파일을 크롬이나 웨일 브라우저로 더블클릭해서 열어보실 수 있습니다.
- 메일 발송 결과와 장애 내역은 `reports/resend_send_log.csv` 및 `logs/` 폴더에서 검토하실 수 있습니다.
