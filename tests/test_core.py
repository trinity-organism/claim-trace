from claim_trace.core import Claim, Evidence, evaluate


def test_pass_when_evidence_matches():
    c = Claim("repo is public", requires=[{"key": "private", "equals": False}])
    e = [Evidence("private", False, "gh")]
    r = evaluate(c, e)
    assert r["verdict"] == "PASS"
    assert r["missing"] == []


def test_fail_when_missing_key():
    c = Claim("has stars", requires=[{"key": "stars", "equals": 10}])
    r = evaluate(c, [])
    assert r["verdict"] == "FAIL"
    assert "stars" in r["missing"]


def test_fail_on_mismatch():
    c = Claim("private", requires=[{"key": "private", "equals": True}])
    e = [Evidence("private", False, "gh")]
    r = evaluate(c, e)
    assert r["verdict"] == "FAIL"
    assert r["mismatched"]


def test_unknown_without_requirements():
    c = Claim("vibes", requires=[])
    r = evaluate(c, [Evidence("x", 1)])
    assert r["verdict"] == "UNKNOWN"
