from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)

def test_health_and_core_lists():
    assert client.get("/health").status_code==200
    assert len(client.get("/customers").json())==14 and len(client.get("/technicians").json())==3
    assert len(client.get("/visits").json())==10 and len(client.get("/waiting-list").json())==4

def test_call_api_invalid():
    r=client.post("/calls/simulate",json={"customer_id":"C001","keypad_input":"7"})
    assert r.status_code==200 and r.json()["outcome"]=="invalid"

def test_rag_api(): assert client.get("/rag/query",params={"q":"warranty"}).status_code==200
def test_docs(): assert client.get("/openapi.json").status_code==200
