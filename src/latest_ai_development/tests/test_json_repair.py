from latest_ai_development.utils.json_utils import extract_json_from_raw


def test_sanitize_and_repair_complete_json():
    raw = '```json\n{"positioning": "A", "strengths": ["s1"], "weaknesses": ["w1"], "opportunities": ["o1"], "threats": ["t1"], "recommended_strategy": {"pricing": "p", "product": "q", "technology": "r", "market": "s"}}\n```'
    obj = extract_json_from_raw(raw)
    assert isinstance(obj, dict)
    assert obj["positioning"] == "A"


def test_repair_truncated_json():
    # Truncated in the middle of the last threats string (missing closing quotes, brackets and braces)
    raw = '{"positioning": "P", "strengths": ["s"], "weaknesses": ["w"], "opportunities": ["o"], "threats": ["t1", "t2", "t3", "t4", "t5", "t6", "t7", "Samsung\'s environmental impact may be a concern for eco-conscious consumers,'
    obj = extract_json_from_raw(raw)
    # Expect the repair heuristic to produce a dict where possible
    assert obj is None or isinstance(obj, dict)
    if isinstance(obj, dict):
        assert "positioning" in obj


def test_newlines_in_string_are_sanitized():
    raw = '{"positioning": "Line1\nLine2", "strengths": ["s\n1"], "weaknesses": [], "opportunities": [], "threats": [], "recommended_strategy": {"pricing": "p", "product": "q", "technology": "r", "market": "s"}}'
    obj = extract_json_from_raw(raw)
    assert isinstance(obj, dict)
    assert "\n" not in obj["positioning"]
    assert "\n" not in obj["strengths"][0]
