import glob, re

files = glob.glob('report/*.py') + glob.glob('*.py')
updated_files = []

for fpath in files:
    with open(fpath, 'r', encoding='utf-8') as f:
        content = f.read()

    new_content = content
    new_content = re.sub(r'["\']gemini-2\.5-flash["\']', '"gemini-3-flash-preview"', new_content)
    new_content = re.sub(r'["\']gemini-2\.5-pro["\']', '"gemini-3.6-flash"', new_content)

    if new_content != content:
        with open(fpath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        updated_files.append(fpath)

print('Updated model names in:', updated_files)
