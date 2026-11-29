"""API-, UI- und JSON-Export-Tests fuer die HansePack Webanwendung unter HP-V2 (CR-02, Termin 8)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import app
from quotation import calculate_quote, export_quote_json

HERE = Path(__file__).resolve().parent
REF = json.loads((HERE / "fixtures" / "HansePack_Referenzfaelle.json").read_text(encoding="utf-8"))
VALID = {c["id"]: c for c in REF["valid_cases"]}
INVALID = {c["id"]: c for c in REF["invalid_cases"]}

client = TestClient(app)


def test_ui_index_contains_net_notice_and_hp_v2() -> None:
    resp = client.get("/")
    assert resp.status_code == 200
    assert "Nettobeträge – Lehrprojekt, kein verbindliches Angebot" in resp.text
    assert "HansePack Angebotsrechner" in resp.text
    assert "HP-V2" in resp.text
    assert "HP-V1" not in resp.text


def test_catalog_endpoint_hp_v2() -> None:
    resp = client.get("/api/catalog")
    assert resp.status_code == 200
    data = resp.json()
    assert {p["sku"] for p in data["products"]} == {"HP-BOX", "HP-TAPE", "HP-FILM"}
    assert data["rule_version"] == "HP-V2"


@pytest.mark.parametrize("case_id", [c["id"] for c in REF["valid_cases"]])
def test_api_quote_and_export_consistent_hp_v2(case_id: str) -> None:
    case = VALID[case_id]
    body = {"items": case["input"]["items"], "rule_version": "HP-V2"}

    r_quote = client.post("/api/quote", json=body)
    assert r_quote.status_code == 200
    quote_data = r_quote.json()

    r_export = client.post("/api/quote/export", json=body)
    assert r_export.status_code == 200
    disp = r_export.headers.get("content-disposition", "")
    assert "attachment" in disp
    assert "HP-V2" in disp
    assert "application/json" in r_export.headers.get("content-type", "")
    export_data = json.loads(r_export.text)

    direct = calculate_quote(case["input"]["items"], rule_version="HP-V2")
    assert quote_data == direct
    assert export_data["total_cents"] == quote_data["total_cents"]
    assert export_data["shipping_cents"] == quote_data["shipping_cents"]
    assert export_data["rule_version"] == "HP-V2"
    assert r_export.text == export_quote_json(direct)


@pytest.mark.parametrize("case_id", [c["id"] for c in REF["invalid_cases"]])
def test_api_rejects_invalid_cases_without_coercion(case_id: str) -> None:
    case = INVALID[case_id]
    body = {"items": case["input"]["items"], "rule_version": "HP-V2"}

    r_quote = client.post("/api/quote", json=body)
    assert r_quote.status_code == 400
    assert "error" in r_quote.json()
    assert "total_cents" not in r_quote.json()

    r_export = client.post("/api/quote/export", json=body)
    assert r_export.status_code == 400
