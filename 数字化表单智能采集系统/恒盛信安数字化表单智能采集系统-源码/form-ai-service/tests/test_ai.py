import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient

from app.config import settings
from app.detectors import l1_rules, l2_duplicate, simhash, hamming
from app.main import app
from app.models import CheckRequest, FieldDef
from app.privacy import mask_fields, mask_value

client = TestClient(app)
HEADERS = {"X-Internal-Token": settings.ai_internal_token}


def test_health():
    r = client.get("/ai/health")
    assert r.status_code == 200
    assert r.json()["status"] in {"OK", "DEGRADED"}


def test_internal_token_required():
    r = client.post("/internal/ai/check", json={"submissionId": 1})
    assert r.status_code == 403


def test_no_key_degrades_without_blocking():
    r = client.post("/internal/ai/check", headers=HEADERS, json={
        "submissionId": 1, "formTitle": "自查表",
        "fields": [{"key": "riskLevel", "label": "风险等级", "type": "radio"}],
        "values": {"riskLevel": "低"},
    })
    assert r.status_code == 200
    data = r.json()
    assert data["status"] in {"SUCCESS", "DEGRADED"}
    assert data["model"] == "rule-stat-only" or data["status"] == "SUCCESS"


def test_rule_hit_high_risk_contradiction():
    req = CheckRequest(submissionId=2, values={"riskLevel": "高", "riskDesc": "无"})
    score, reasons = l1_rules(req)
    assert score > 0
    assert any(r.category == "logical_conflict" for r in reasons)


def test_duplicate_detection():
    base = {"a": "发现了严重的安全漏洞并需要整改", "b": "已完成整改计划"}
    req = CheckRequest(submissionId=3, values=base,
                       history=[{"values": dict(base)}])
    score, reasons = l2_duplicate(req)
    assert score == 1.0
    assert reasons


def test_simhash_hamming():
    a = simhash("信息安全自查表发现弱口令")
    b = simhash("信息安全自查表发现弱口令")
    assert hamming(a, b) == 0


def test_privacy_masks_phone_and_name():
    assert mask_value("phone", "手机号", "13800138000").startswith("PHONE:")
    assert mask_value("realName", "姓名", "张三丰") == "张**"
    fields = [FieldDef(key="phone", label="手机号"), FieldDef(key="name", label="姓名")]
    masked = mask_fields(fields, {"phone": "13800138000", "name": "张三丰"})
    assert "13800138000" not in str(masked)
    assert "张三丰" not in str(masked)
