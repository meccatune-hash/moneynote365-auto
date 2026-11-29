# -*- coding: utf-8 -*-
import os, requests, base64
from dotenv import load_dotenv
load_dotenv()

api = os.getenv('WP_API_URL')
user = os.getenv('WP_USERNAME')
pw = os.getenv('WP_PASSWORD')
tok = base64.b64encode(f'{user}:{pw}'.encode()).decode()
hdrs = {'Authorization': f'Basic {tok}', 'Content-Type': 'application/json'}

r = requests.get(f'{api}/navigation/111', headers=hdrs)
if r.status_code == 200:
    c = r.json().get('content', {}).get('raw', '')
    print('Current Nav 111 Content snippet:', c[:150])
    if 'mobility' not in c:
        item = '<!-- wp:navigation-link {"label":"🚗 모빌리티","type":"category","description":"","url":"https://kingbrightsucces.com/category/mobility/","kind":"taxonomy"} /-->'
        new_c = c + '\n' + item
        up = requests.post(f'{api}/navigation/111', headers=hdrs, json={'content': new_c})
        print('Updated nav 111 status:', up.status_code)
    else:
        print('Mobility already in nav 111')
