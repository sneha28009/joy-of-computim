from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)

def test_pages():
    for path in ["/","/theory","/experimental","/theoretical","/thermal","/analysis","/validation","/references","/about"]:
        response=client.get(path)
        assert response.status_code==200
def test_engine_status():
    response=client.get("/api/engine-status")
    assert response.status_code==200
    assert "matlab_available" in response.json()
def test_bandgap():
    response=client.post("/api/led/bandgap",json={"wavelength_nm":470,"engine":"python"})
    assert response.status_code==200
    assert response.json()["ev"]>0
def test_invalid_copper_current():
    response=client.post("/api/copper/fit",json={"temperature_c":[25],"voltage_v":[1],"current_a":[0],"engine":"python"})
    assert response.status_code==200
