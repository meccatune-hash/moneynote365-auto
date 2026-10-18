import os, requests, base64
from dotenv import load_dotenv
load_dotenv()
api = os.getenv('WP_API_URL')
tok = base64.b64encode(f"{os.getenv('WP_USERNAME')}:{os.getenv('WP_PASSWORD')}".encode()).decode()
headers = {'Authorization': f'Basic {tok}', 'Content-Type': 'application/json'}

# 1. Update url and timezone in WordPress settings
update_data = {
    "url": "https://kingbrightsucces.com",
    "timezone_string": "Asia/Seoul"
}
r = requests.post(f'{api}/settings', headers=headers, json=update_data)
print("Settings update status:", r.status_code)
if r.status_code == 200:
    res = r.json()
    print("New url:", res.get("url"))
    print("New timezone:", res.get("timezone_string"))
else:
    print("Error:", r.text[:300])
