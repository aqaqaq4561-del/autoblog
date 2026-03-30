"""네이버 쿠키 저장 스크립트
브라우저가 열리면 직접 네이버에 로그인하세요.
로그인 완료 후 자동으로 쿠키가 저장됩니다.
"""
import json
import os
import time

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

COOKIE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "naver_cookies.json")

options = Options()
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option("useAutomationExtension", False)

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=options)
driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

# 네이버 로그인 페이지 열기
driver.get("https://nid.naver.com/nidlogin.login")
print("=" * 50)
print("  브라우저에서 네이버에 로그인해주세요.")
print("  로그인 완료 후 자동으로 쿠키가 저장됩니다.")
print("=" * 50)

# 로그인 완료 대기 (최대 120초)
for i in range(120):
    time.sleep(1)
    current_url = driver.current_url
    if "nidlogin" not in current_url and "login" not in current_url.split("/")[-1]:
        print(f"\n로그인 감지! ({i+1}초)")
        time.sleep(2)  # 쿠키 완전 저장 대기

        cookies = driver.get_cookies()
        with open(COOKIE_FILE, "w", encoding="utf-8") as f:
            json.dump(cookies, f, ensure_ascii=False)

        print(f"쿠키 저장 완료: {COOKIE_FILE} ({len(cookies)}개)")
        print("이제 자동 포스팅이 캡차 없이 동작합니다!")
        time.sleep(3)
        driver.quit()
        exit(0)

print("\n시간 초과 — 로그인이 감지되지 않았습니다.")
driver.quit()
