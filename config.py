import os
from dotenv import load_dotenv
import httpx

load_dotenv()

ES_URL = os.getenv("ES_URL", "http://localhost:9200").rstrip("/")
KIBANA_URL = os.getenv("KIBANA_URL", "http://localhost:5601").rstrip("/")
ES_API_KEY = os.getenv("ES_API_KEY")
ES_USERNAME = os.getenv("ES_USERNAME")
ES_PASSWORD = os.getenv("ES_PASSWORD")
VERIFY_TLS = os.getenv("VERIFY_TLS", "false").lower() in ("1", "true", "yes")


def _auth():
    if ES_API_KEY:
        return None, {"Authorization": f"ApiKey {ES_API_KEY}"}
    if ES_USERNAME:
        return (ES_USERNAME, ES_PASSWORD or ""), {}
    return None, {}


def es_client() -> httpx.Client:
    auth, headers = _auth()
    return httpx.Client(base_url=ES_URL, auth=auth, headers=headers, verify=VERIFY_TLS, timeout=30.0)


def kibana_client() -> httpx.Client:
    auth, headers = _auth()
    headers = {"kbn-xsrf": "true", "Content-Type": "application/json", **headers}
    return httpx.Client(base_url=KIBANA_URL, auth=auth, headers=headers, verify=VERIFY_TLS, timeout=30.0)
