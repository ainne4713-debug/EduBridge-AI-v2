import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

tmp = tempfile.TemporaryDirectory()
os.environ["DATABASE_URL"] = "sqlite:///" + (Path(tmp.name)/"unit.db").as_posix()
os.environ.pop("TUTOR_URL", None)
os.environ.pop("EMBED_URL", None)
from app.main import app
from app.studio import calculate, retrieve
from app.database import engine

A = {"X-Student":"a"*64}
B = {"X-Student":"b"*64}


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c
    engine.dispose()
    tmp.cleanup()


@pytest.mark.parametrize("abc,d,n", [
    ((1,-2,-3),16,2), ((1,2,1),0,1), ((1,0,1),-4,0),
    ((0,2,-6),None,1), ((0,0,1),None,0), ((0,0,0),None,0),
    ((-5,10,10),300,2),
])
def test_curve(abc,d,n):
    data=calculate(*abc)
    assert data["delta"]==d and len(data["real"])==n
    assert data["verified"]==bool(data["roots"])
    assert data["points"][120]==[0,abc[2]]


def test_limits(client):
    for a in [6, 0.2, "1"]:
        assert client.post("/api/studio/curve",json=dict(a=a,b=1,c=1)).status_code==422


def test_retrieval(client):
    assert retrieve("判別式怎麼判斷實根的個數？")[0]["id"]=="Q2"
    assert retrieve("月球的距離")==[]
    result=client.post("/api/studio/ask",json=dict(question="如何求頂點",a=1,b=2,c=3)).json()
    assert result["mode"]=="教材檢索" and "draft" not in result and "[Q1]" in result["answer"]


def test_profile_isolation(client):
    path="/api/learning/records"
    assert client.get(path).status_code==401
    for correct in [True,True,False]:
        assert client.post(path,headers=A,json=dict(question="交點",category="algebra",correct=correct)).status_code==200
    assert client.get(path,headers=B).json()==[]
    assert client.get("/api/learning/profile",headers=A).json()["scores"]["algebra"]==66.7


def test_assessment_isolation(client):
    data=dict(scores=dict.fromkeys("RIASEC",15),holland_code="RI",answers=[3]*30)
    rid=client.post("/api/assessment/submit",headers=A,json=data).json()["id"]
    path=f"/api/assessment/{rid}/analysis"
    assert client.get(path,headers=A).json()["record_id"]==rid
    assert "error" in client.get(path,headers=B).json()
    assert client.get("/api/assessment/history",headers=B).json()==[]


def test_solver(client):
    res=client.post("/api/agent/solve",json={"question":"解方程式 x^2 - 5*x + 6 = 0"}).json()
    assert res["verified"] and res["answer"], res


def test_catalog(client):
    for url in ["resources","activities"]:
        assert client.get("/api/"+url,headers=A).json()
        assert client.post("/api/"+url,headers=A,json={}).status_code==405


@pytest.mark.parametrize("question,expected", [
    ("微分 x^3 + 2*x",["3*x**2 + 2"]),
    ("2*x + 4 = 0",["-2"]),
])
def test_examples(client, question, expected):
    result=client.post("/api/agent/solve", json={"question":question}).json()
    assert result["verified"] and result["answer"] == expected


def test_preflight(client):
    url="/api/learning/profile"
    headers={"Origin":"http://127.0.0.1:3036","Access-Control-Request-Method":"GET",
             "Access-Control-Request-Headers":"X-Student"}
    assert client.options(url,headers=headers).status_code == 200
    headers["Origin"]="https://example.org"
    assert client.options(url,headers=headers).status_code == 400
