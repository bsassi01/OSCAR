import httpx
import os
import logging

NOTION_TOKEN = os.getenv("NOTION_TOKEN")
NOTION_DB_ID = os.getenv("NOTION_DATABASE_ID").strip().replace("-", "").split('?')[0]

HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json"
}

timeout = httpx.Timeout(10.0)

def add_task(name, category="Général"):
    url = "https://api.notion.com/v1/pages"
    data = {
        "parent": {"database_id": NOTION_DB_ID},
        "properties": {
            "Name": {"title": [{"text": {"content": name}}]},
            "Category": {"select": {"name": category}}
        }
    }
    try:
        with httpx.Client(timeout=timeout) as client:
            res = client.post(url, headers=HEADERS, json=data)
            return res.status_code in [200, 201]
    except: return False

def get_tasks(category_filter=None):
    url = f"https://api.notion.com/v1/databases/{NOTION_DB_ID}/query"
    query = {}
    if category_filter and category_filter.upper() != "TOUT":
        query = {"filter": {"property": "Category", "select": {"equals": category_filter}}}
    try:
        with httpx.Client(timeout=timeout) as client:
            res = client.post(url, headers=HEADERS, json=query)
            results = res.json().get("results", [])
            return [f"[{p['properties']['Category']['select']['name'] if p['properties']['Category']['select'] else 'Général'}] {p['properties']['Name']['title'][0]['plain_text']}" for p in results if p['properties']['Name']['title']]
    except: return []

def archive_task_by_name(name):
    url_search = f"https://api.notion.com/v1/databases/{NOTION_DB_ID}/query"
    query = {"filter": {"property": "Name", "title": {"contains": name}}}
    try:
        with httpx.Client(timeout=timeout) as client:
            search_res = client.post(url_search, headers=HEADERS, json=query)
            results = search_res.json().get("results", [])
            if not results: return True
            page_id = results[0]["id"]
            res = client.patch(f"https://api.notion.com/v1/pages/{page_id}", headers=HEADERS, json={"archived": True})
            return res.status_code == 200
    except: return False

def archive_all_by_category(category):
    url_query = f"https://api.notion.com/v1/databases/{NOTION_DB_ID}/query"
    query = {"filter": {"property": "Category", "select": {"equals": category}}}
    try:
        with httpx.Client(timeout=timeout) as client:
            res = client.post(url_query, headers=HEADERS, json=query)
            for page in res.json().get("results", []):
                client.patch(f"https://api.notion.com/v1/pages/{page['id']}", headers=HEADERS, json={"archived": True})
            return True
    except: return False