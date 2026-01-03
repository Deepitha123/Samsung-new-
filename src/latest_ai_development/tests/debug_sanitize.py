import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from latest_ai_development.utils.json_utils import extract_json_from_raw
raw = '{"positioning": "Line1\nLine2", "strengths": ["s\n1"], "weaknesses": [], "opportunities": [], "threats": [], "recommended_strategy": {"pricing": "p", "product": "q", "technology": "r", "market": "s"}}'
import json, re
from latest_ai_development.utils.json_utils import _sanitize_strings, _attempt_repair_and_load
cleaned = re.sub(r"```json\s*\n?|\n?```", "", raw).strip()
print('CLEANED:', repr(cleaned))
try:
    loaded = json.loads(cleaned)
    print('json.loads succeeded')
    sanitized = _sanitize_strings(loaded)
    print('SANITIZED:', repr(sanitized))
    print('positioning contains newline?', '\n' in sanitized['positioning'])
    print('strength[0] contains newline?', '\n' in sanitized['strengths'][0])
except Exception as e:
    print('json.loads failed:', e)
    try:
        repaired = _attempt_repair_and_load(cleaned)
        print('repaired:', repaired)
    except Exception as ee:
        print('repair failed:', ee)
