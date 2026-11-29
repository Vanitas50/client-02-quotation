"""Eigene Produktchecks fuer HansePack HP-V2 (CR-02, Termin 8) gegen die unveraenderte Kundenreferenzdatei.

Aufruf: python -m pytest -q
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from quotation import QuotationError, build_export_payload, calculate_quote, export_quote_json

HERE = Path(__file__).resolve().parent
REF = json.loads((HERE / "fixtures" / "HansePack_Referenzfaelle.json").read_text(encoding="utf-8"))
VALID = {c["id"]: c for c in REF["valid_cases"]}
INVALID = {c["id"]: c for c in REF["invalid_cases"]}

ALL_VALID_IDS = [c["id"] for c in REF["valid_cases"]]
ALL_INVALID_IDS = [c["id"] for c in REF["invalid_cases"]]


@pytest.mark.parametrize("case_id", ALL_VALID_IDS)
def test_valid_case_hp_v2(case_id: str) -> None:
    case = VALID[case_id]
    result = calculate_quote(case["input"]["items"], rule_version="HP-V2")
    exp = case["expected"]["HP-V2"]

    assert result["goods_net_cents"] == exp["goods_net_cents"]
    assert result["shipping_cents"] == exp["shipping_cents"]
    assert result["total_cents"] == exp["total_cents"]
    assert result["currency"] == exp["currency"]
    assert result["rule_version"] == "HP-V2"

    # Positionswerte und Rabatte bleiben identisch zu HP-V1 (Regressionsschutz L8.2 / B2)
    assert len(result["lines"]) == len(case["expected_lines"])
    for got, want in zip(result["lines"], case["expected_lines"]):
        for key, value in want.items():
            assert got[key] == value, f"{case_id} {key}: {got[key]!r} != {value!r}"

    for key in ("goods_net_cents", "shipping_cents", "total_cents"):
        assert type(result[key]) is int


def test_cr02_default_rule_version_is_hp_v2() -> None:
    """Ohne expliziten Parameter rechnet das Produkt standardmaessig nach HP-V2."""
    res = calculate_quote([{"sku": "HP-BOX", "quantity": 1}])
    assert res["rule_version"] == "HP-V2"
    assert res["shipping_cents"] == 1500
    assert res["total_cents"] == 1750


def test_cr02_boundary_q06_discount_evaluated_before_shipping() -> None:
    """Q06 (HP-BOX x 200): 50000 ct Liste - 5000 ct Rabatt = 45000 ct >= 40000 ct -> 0 ct Versand."""
    res = calculate_quote(VALID["Q06"]["input"]["items"])
    assert res["goods_net_cents"] == 45000
    assert res["shipping_cents"] == 0
    assert res["total_cents"] == 45000
    assert res["rule_version"] == "HP-V2"


def test_cr02_boundary_q10_exact_threshold_400_eur_is_free() -> None:
    """Q10 (HP-FILM x 32): exakt 40000 ct (400,00 EUR) inklusive Gleichheit -> 0 ct Versand."""
    res = calculate_quote(VALID["Q10"]["input"]["items"])
    assert res["goods_net_cents"] == 40000
    assert res["shipping_cents"] == 0
    assert res["total_cents"] == 40000
    assert res["rule_version"] == "HP-V2"


def test_cr02_boundary_q11_just_below_threshold_costs_15_eur() -> None:
    """Q11 (HP-FILM x 31): 38750 ct (< 40000 ct) -> 1500 ct Versand, Gesamt 40250 ct."""
    res = calculate_quote(VALID["Q11"]["input"]["items"])
    assert res["goods_net_cents"] == 38750
    assert res["shipping_cents"] == 1500
    assert res["total_cents"] == 40250
    assert res["rule_version"] == "HP-V2"


@pytest.mark.parametrize("case_id", ALL_INVALID_IDS)
def test_invalid_case_rejected(case_id: str) -> None:
    case = INVALID[case_id]
    with pytest.raises(QuotationError) as excinfo:
        calculate_quote(case["input"]["items"])
    assert excinfo.value.reason == case["expected_reason"]
    assert str(excinfo.value)


@pytest.mark.parametrize("case_id", ALL_VALID_IDS)
def test_export_consistency_hp_v2(case_id: str) -> None:
    case = VALID[case_id]
    result = calculate_quote(case["input"]["items"], rule_version="HP-V2")

    json_str = export_quote_json(result)
    exported = json.loads(json_str)
    for key in ("lines", "goods_net_cents", "shipping_cents", "total_cents", "currency", "rule_version"):
        assert exported[key] == result[key], f"Export JSON mismatch for {case_id} on {key}"

    payload = build_export_payload(result)
    assert payload["rule_version"] == "HP-V2"
    assert payload["total_cents"] == result["total_cents"]


if __name__ == "__main__":
    sys.exit(pytest.main(["-q", str(Path(__file__).resolve())]))
