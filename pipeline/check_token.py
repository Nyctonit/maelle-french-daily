"""Explain what IG_ACCESS_TOKEN can reach, without printing the token.

    python pipeline/check_token.py
"""
import json, os, urllib.error, urllib.parse, urllib.request

TOKEN = os.environ["IG_ACCESS_TOKEN"].strip()
IG_ID = os.environ.get("IG_USER_ID", "")
V = os.environ.get("IG_API_VERSION", "v25.0")


def get(host, path, **params):
    params["access_token"] = TOKEN
    url = f"https://{host}/{V}/{path}?{urllib.parse.urlencode(params)}"
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {"HTTP": e.code, "body": json.loads(e.read() or b"{}").get("error", {}).get("message")}


print("token kind:", TOKEN[:4], "length", len(TOKEN), "| had whitespace:", TOKEN != os.environ["IG_ACCESS_TOKEN"])
print("fb /me:", get("graph.facebook.com", "me", fields="id,name"))
perms = get("graph.facebook.com", "me/permissions")
print("fb permissions:", [p.get("permission") + ":" + p.get("status") for p in perms.get("data", [])] or perms)
print("fb IG object:", get("graph.facebook.com", IG_ID, fields="id,username"))
print("fb /me/accounts:", get("graph.facebook.com", "me/accounts", fields="id,name,instagram_business_account"))
print("ig /me:", get("graph.instagram.com", "me", fields="user_id,username"))
print("fb IG via Page:", get("graph.facebook.com", "1504070639460911", fields="instagram_business_account{id,username}"))
print("fb publish limit:", get("graph.facebook.com", f"{IG_ID}/content_publishing_limit"))
