# -*- coding: utf-8 -*-
"""모든 report/*_generator.py의 모델 리스트를 200 OK 백업 모델 포함 최신 목록으로 통일"""
import glob, re

NEW_MODELS_BLOCK = '''models = [
        "gemini-3.6-flash",
        "gemini-3.5-flash",
        "gemini-3.5-flash-lite",
        "gemini-3.1-flash-lite",
        "gemini-flash-latest",
        "gemini-flash-lite-latest",
    ]'''

files = glob.glob("report/*.py")
for fpath in files:
    if "gemini_helper" in fpath:
        continue
    with open(fpath, "r", encoding="utf-8") as f:
        txt = f.read()

    new_txt = re.sub(
        r'models\s*=\s*\[[^\]]+\]',
        NEW_MODELS_BLOCK,
        txt,
        flags=re.DOTALL
    )
    # 직접 gemini-3.6-flash 단건 호출하는 제목 생성기 등도 gemini-3.5-flash-lite fallback 가능하게 변경
    if new_txt != txt:
        with open(fpath, "w", encoding="utf-8") as f:
            f.write(new_txt)
        print("Updated models list in:", fpath)
