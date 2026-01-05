import http.server
import socketserver
import os
import json
from api.news import handler as news_handler
from dotenv import load_dotenv

# 1. .env 파일 경로를 명시적으로 탐색하여 로드
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
env_path = os.path.join(parent_dir, '.env')

if os.path.exists(env_path):
    load_dotenv(env_path)
    print(f"✅ 설정 파일 로드 완료: {env_path}")
else:
    # 현재 폴더도 확인
    load_dotenv(os.path.join(current_dir, '.env'))
    print(f"ℹ️ 부모 폴더에 .env가 없어 현재 폴더를 확인합니다.")

# 2. 키 로드 상태 진단 출력
cid = os.environ.get("NAVER_CLIENT_ID")
csec = os.environ.get("NAVER_CLIENT_SECRET")

if cid and csec:
    # 보안을 위해 앞부분 4자리만 출력
    print(f"✅ API 키 인식 성공! (ID: {cid[:4]}***, Secret: {csec[:4]}***)")
else:
    print("❌ 경고: .env 파일을 찾았으나 API 키를 읽지 못했습니다. 변수명을 확인해주세요.")

PORT = 8000

class CombinedHandler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path.startswith('/api/news'):
            print(f"🚀 API 요청 수신: {self.path}")
            try:
                news_handler.do_POST(self)
            except Exception as e:
                print(f"❌ API 처리 중 오류 발생: {e}")
        else:
            super().do_POST()

    def do_GET(self):
        if self.path == '/':
            self.path = 'index.html'
        return super().do_GET()

    def do_OPTIONS(self):
        if self.path.startswith('/api/news'):
            news_handler.do_OPTIONS(self)
        else:
            super().do_OPTIONS()

print(f"\n📢 서버가 실행되었습니다: http://localhost:{PORT}")
print("📢 반드시 위 주소로 접속해야 뉴스 검색이 작동합니다.\n")

with socketserver.TCPServer(("", PORT), CombinedHandler) as httpd:
    httpd.serve_forever()
