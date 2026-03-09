"""Seed dummy signup entries into RegSentry."""
import httpx
import sys

API = "http://localhost:8000"

users = [
    {"company_name": "Acme Financial", "email": "john@acmefinancial.com", "password": "demo123456", "full_name": "John Mitchell"},
    {"company_name": "Meridian Compliance", "email": "sarah@meridian.com", "password": "demo123456", "full_name": "Sarah Chen"},
    {"company_name": "NovaTrust Advisory", "email": "alex@novatrust.io", "password": "demo123456", "full_name": "Alex Rivera"},
]

client = httpx.Client(timeout=30)

for u in users:
    try:
        r = client.post(f"{API}/api/auth/signup", json=u)
        if r.status_code in (200, 201):
            data = r.json()
            user_info = data.get("user", {})
            print(f"OK  {u['email']} -> tenant: {user_info.get('tenant_name')}")
        else:
            print(f"ERR {u['email']} -> {r.status_code}: {r.text[:200]}")
    except Exception as e:
        print(f"ERR {u['email']} -> {type(e).__name__}: {e}")

print("\nDone! You can now log in with any of these accounts using password: demo123456")
