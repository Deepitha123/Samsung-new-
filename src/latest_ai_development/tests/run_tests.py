import sys, os
# Ensure project src directory is on sys.path so we can import the package
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from test_json_repair import test_sanitize_and_repair_complete_json, test_repair_truncated_json, test_newlines_in_string_are_sanitized

failed = []
for fn in [test_sanitize_and_repair_complete_json, test_repair_truncated_json, test_newlines_in_string_are_sanitized]:
    try:
        fn()
        print(f"PASS: {fn.__name__}")
    except AssertionError as e:
        print(f"FAIL: {fn.__name__} - {e}")
        failed.append(fn.__name__)
    except Exception as e:
        print(f"ERROR: {fn.__name__} - {e}")
        failed.append(fn.__name__)

if failed:
    print('\nSome tests failed')
    raise SystemExit(1)
else:
    print('\nAll tests passed')
