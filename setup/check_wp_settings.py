import os, requests, base64
from dotenv import load_dotenv
load_dotenv()
api = os.getenv('WP_API_URL')
tok = base64.b64encode(f"{os.getenv('WP_USERNAME')}:{os.getenv('WP_PASSWORD')}".encode()).decode()
r = requests.get(f'{api}/settings', headers={'Authorization': f'Basic {tok}'})
if r.status_code == 200:
    data = r.json()
    print("title:", data.get("title"))
    print("url:", data.get("url"))
    print("timezone:", data.get("timezone_string"))
else:
    print(r.status_code, r.text[:200])
