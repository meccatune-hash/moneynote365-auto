import os, requests, base64
from dotenv import load_dotenv
load_dotenv()
api = os.getenv('WP_API_URL')
tok = base64.b64encode(f"{os.getenv('WP_USERNAME')}:{os.getenv('WP_PASSWORD')}".encode()).decode()
hdrs = {'Authorization': f'Basic {tok}'}

# Check wp_navigation posts
r = requests.get(f"{api}/navigation", headers=hdrs)
print("Navigation endpoint status:", r.status_code)
if r.status_code == 200:
    for item in r.json():
        print(f"ID: {item.get('id')}, title: {item.get('title',{}).get('rendered')}")
        print("Content snippet:", item.get('content',{}).get('rendered')[:300])

r_menu_items = requests.get(f"{api}/menu-items", headers=hdrs)
print("menu-items status:", r_menu_items.status_code)
if r_menu_items.status_code == 200:
    print("menu items count:", len(r_menu_items.json()))
