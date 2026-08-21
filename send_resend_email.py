import os
import sys
import traceback
from datetime import datetime
import pandas as pd
from dotenv import load_dotenv
import resend

# Ensure UTF-8 output encoding for Windows consoles
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr.encoding != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8')

# Load environment variables from .env file
load_dotenv()

def check_duplicate_send(receiver_email, subject):
    """Checks if a successful send for the same receiver and subject has occurred on the same date."""
    log_file = 'reports/resend_send_log.csv'
    if not os.path.exists(log_file):
        return False
    try:
        df = pd.read_csv(log_file)
        if df.empty:
            return False
        
        # Current date format: YYYY-MM-DD
        today_str = datetime.now().strftime("%Y-%m-%d")
        
        # Check standard columns
        required_cols = ['sent_at', 'receiver_email', 'subject', 'status']
        if not all(col in df.columns for col in required_cols):
            return False
            
        for _, row in df.iterrows():
            sent_at_val = str(row['sent_at'])
            row_receiver = str(row['receiver_email']).strip()
            row_subject = str(row['subject']).strip()
            row_status = str(row['status']).strip()
            
            # Extract date from sent_at (first 10 characters)
            row_date = sent_at_val[:10] if len(sent_at_val) >= 10 else ""
            
            if (row_date == today_str and 
                row_receiver == receiver_email.strip() and 
                row_subject == subject.strip() and 
                row_status == "Success"):
                return True
        return False
    except Exception as e:
        print(f"Warning: Could not check duplicates in log file: {e}")
        return False

def log_sending_result(sent_at, receiver_email, subject, status, resend_email_id):
    """Appends sending log to reports/resend_send_log.csv in the specified schema."""
    os.makedirs('reports', exist_ok=True)
    log_file = 'reports/resend_send_log.csv'
    
    new_log = {
        'sent_at': [sent_at],
        'receiver_email': [receiver_email],
        'subject': [subject],
        'status': [status],
        'resend_email_id': [resend_email_id]
    }
    new_df = pd.DataFrame(new_log)
    
    if os.path.exists(log_file):
        try:
            df_existing = pd.read_csv(log_file)
            # If schema differs (e.g. from previous run), reset/align to the new requested columns
            if 'receiver_email' not in df_existing.columns or 'resend_email_id' not in df_existing.columns:
                new_df.to_csv(log_file, index=False, encoding='utf-8-sig')
            else:
                df_combined = pd.concat([df_existing, new_df], ignore_index=True)
                df_combined.to_csv(log_file, index=False, encoding='utf-8-sig')
        except Exception:
            new_df.to_csv(log_file, index=False, encoding='utf-8-sig')
    else:
        new_df.to_csv(log_file, index=False, encoding='utf-8-sig')

def log_error_to_file(error_msg):
    """Appends full error trace to logs/resend_error_log.txt."""
    os.makedirs('logs', exist_ok=True)
    error_file = 'logs/resend_error_log.txt'
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(error_file, 'a', encoding='utf-8') as f:
        f.write(f"[{timestamp}] ERROR: {error_msg}\n")
        f.write("-" * 50 + "\n")

def run_email_sender():
    print("=== [Resend Email Sender] Starting Send Process ===")
    
    # 1. Retrieve config from environment
    api_key = os.getenv("RESEND_API_KEY", "").strip()
    sender_email = os.getenv("SENDER_EMAIL", "").strip()
    receiver_email = os.getenv("RECEIVER_EMAIL", "").strip()
    enable_real_send_str = os.getenv("ENABLE_REAL_EMAIL_SEND", "false").strip().lower()
    enable_real_send = (enable_real_send_str == "true")
    
    subject = "IT 핵심 트렌드 및 정책 요약 리포트"
    html_path = 'reports/email_preview.html'
    
    if not os.path.exists(html_path):
        print(f"Error: Email template '{html_path}' not found. Please run email_report_builder.py first.")
        return
        
    # Read HTML content
    with open(html_path, 'r', encoding='utf-8') as f:
        html_content = f.read()
        
    sent_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 2. Check if real sending is disabled or misconfigured
    is_key_missing = (not api_key or api_key == "re_your_api_key_here" or api_key.startswith("your_"))
    
    if is_key_missing or not enable_real_send:
        print("\n" + "="*50)
        print("💡 [PREVIEW MODE ACTIVE] Real email sending is skipped.")
        print(f"   - ENABLE_REAL_EMAIL_SEND is currently set to: '{enable_real_send_str}'")
        print(f"   - RESEND_API_KEY status: {'[MISSING/DEFAULT]' if is_key_missing else '[CONFIGURED]'}")
        print("\n📝 [Action Required to Send Real Emails]")
        print("   1. Create an '.env' file in the project folder.")
        print("   2. Copy the fields from '.env.example' and fill in your RESEND_API_KEY.")
        print("   3. Set ENABLE_REAL_EMAIL_SEND=true in '.env'.")
        print("="*50 + "\n")
        
        log_sending_result(
            sent_at=sent_at,
            receiver_email=receiver_email if receiver_email else "preview_recipient@example.com",
            subject=subject,
            status="Simulated (Preview Mode)",
            resend_email_id="simulated_preview_id"
        )
        print("Preview simulation logged successfully.")
        return

    # 3. Prevent duplicate sending (Same date, same receiver, same subject)
    if check_duplicate_send(receiver_email, subject):
        print("\n" + "="*50)
        print("🚫 [DUPLICATE SEND BLOCKED]")
        print("이유: 중복 발송 방지 기능이 활성화되었습니다.")
        print(f"오늘 날짜({sent_at[:10]})에 동일한 수신자({receiver_email})에게 이미 성공적으로 발송된 이력이 존재합니다.")
        print("="*50 + "\n")
        return

    # 4. Perform real sending
    print("Connecting to Resend API...")
    print(f" - Sender: {sender_email}")
    print(f" - Receiver: {receiver_email}")
    print(f" - Subject: {subject}")
    
    try:
        resend.api_key = api_key
        params = {
            "from": sender_email,
            "to": [receiver_email],
            "subject": subject,
            "html": html_content
        }
        
        response = resend.Emails.send(params)
        message_id = response.get("id", "no_id_returned")
        print(f"\n🎉 Email successfully sent! Resend Message ID: {message_id}")
        
        # Log success
        log_sending_result(
            sent_at=sent_at,
            receiver_email=receiver_email,
            subject=subject,
            status="Success",
            resend_email_id=message_id
        )
        print("Success log saved to reports/resend_send_log.csv")
        
    except Exception as e:
        error_msg = str(e)
        trace_details = traceback.format_exc()
        print(f"\n❌ Failed to send email via Resend API: {error_msg}")
        
        # Check for 403 Forbidden error (Sender / Domain validation issues)
        is_403 = "403" in error_msg or "forbidden" in error_msg.lower() or "validation" in error_msg.lower()
        if is_403:
            print("\n" + "="*50)
            print("🛑 [403 FORBIDDEN ERROR DIAGNOSIS / 도메인 미검증 문제]")
            print("Resend API가 요청을 거부했습니다. 주요 원인 및 해결 방법은 다음과 같습니다:")
            print("\n1. [무료 플랜 제한 - 수신인 미확정]")
            print("   - Resend 무료 계정(Free tier)은 기본 도메인이 검증되지 않았기 때문에,")
            print("     오직 Resend 가입에 사용하신 본인의 이메일 계정으로만 메일을 보낼 수 있습니다.")
            print("     따라서 RECEIVER_EMAIL 이 본인의 Resend 계정 이메일과 일치하는지 확인해 주세요.")
            print("\n2. [기본 발신 도메인 설정]")
            print("   - 개별 도메인을 연동하지 않은 초기 상태에서는 SENDER_EMAIL 에")
            print("     반드시 'onboarding@resend.dev'를 지정하셔야 발송이 허용됩니다.")
            print("\n3. [해결 조치]")
            print("   - 다른 외부 도메인이나 임의의 주소로 메일을 발송하고 싶으시다면,")
            print("     Resend 대시보드(https://resend.com) -> 'Domains' 메뉴로 가셔서")
            print("     사용 중인 도메인의 DNS 레코드(SPF, DKIM)를 등록 및 검증하셔야 합니다.")
            print("="*50 + "\n")
            
        # Log to file and system
        log_error_to_file(trace_details)
        log_sending_result(
            sent_at=sent_at,
            receiver_email=receiver_email,
            subject=subject,
            status=f"Failed (403 Error)" if is_403 else "Failed",
            resend_email_id=""
        )
        print("Error details saved to logs/resend_error_log.txt")

if __name__ == '__main__':
    run_email_sender()
