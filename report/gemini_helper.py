# -*- coding: utf-8 -*-
"""
Gemini AI 안정적 호출 헬퍼 (report/gemini_helper.py)
- requests.post + 명시적 timeout=45초 적용으로 SDK 무한 대기(hang) 원천 차단
- 503 피크타임 과부하 및 404 모델 폐기에 대비한 다중 모델 Fallback + 재시도
"""
import os
import re
import time
import requests
from dotenv import load_dotenv

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

RESILIENT_MODELS = [
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-flash-latest",
    "gemini-flash-lite-latest",
]


def call_gemini_resilient(prompt: str, min_len: int = 400, fallback_text: str = "") -> str:
    """
    다중 모델 Fallback 및 명시적 타임아웃(45초)을 통해 안정적으로 텍스트 생성
    """
    api_key = os.getenv("GEMINI_API_KEY") or GEMINI_API_KEY
    for model in RESILIENT_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payload = {"contents": [{"parts": [{"text": prompt}]}]}

        for attempt in range(2):
            try:
                resp = requests.post(url, json=payload, timeout=25)
                if resp.status_code == 200:
                    data = resp.json()
                    cands = data.get("candidates", [])
                    if cands:
                        parts = cands[0].get("content", {}).get("parts", [])
                        text = "".join(p.get("text", "") for p in parts).strip()
                        text = re.sub(r"^```html?\s*", "", text, flags=re.IGNORECASE)
                        text = re.sub(r"\s*```\s*$", "", text)
                        if len(text) >= min_len:
                            print(f"    [모델: {model}] 생성 성공 ({len(text):,}자)")
                            return text.strip()
                else:
                    err_msg = resp.text[:120]
                    print(f"    [{model} 시도{attempt+1}] HTTP {resp.status_code}: {err_msg}")
                    if resp.status_code == 404:
                        break  # 없는 모델이면 즉시 다음 모델로 이동
                    if attempt == 0 and resp.status_code in (429, 500, 503):
                        time.sleep(2)
                        continue
                    break
            except Exception as e:
                print(f"    [{model} 시도{attempt+1}] 예외: {str(e)[:80]}")
                if attempt == 0:
                    time.sleep(2)
                    continue
                break
    return fallback_text
