import re
import json


def _sanitize_strings(obj):
    """Recursively replace newline characters in strings with spaces to keep JSON machine-parsable."""
    if isinstance(obj, str):
        return obj.replace('\n', ' ').replace('\r', ' ')
    if isinstance(obj, list):
        return [ _sanitize_strings(x) for x in obj ]
    if isinstance(obj, dict):
        return { k: _sanitize_strings(v) for k, v in obj.items() }
    return obj


def _count_unescaped_quotes(s: str) -> int:
    count = 0
    escape = False
    for c in s:
        if c == '"' and not escape:
            count += 1
            escape = False
            continue
        if c == '\\' and not escape:
            escape = True
        else:
            escape = False
    return count


def _attempt_repair_and_load(cleaned: str):
    """Try to repair common truncation/malformed issues by trimming or balancing braces/brackets."""
    # Quick attempt: try loading as-is
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Heuristic 1: trim to last '}' or ']' and attempt to parse
    last_closing = max(cleaned.rfind('}'), cleaned.rfind(']'))
    if last_closing != -1:
        candidate = cleaned[:last_closing+1]
        # Try progressively trimming trailing characters until valid JSON
        while candidate:
            try:
                return json.loads(candidate)
            except json.JSONDecodeError:
                candidate = candidate[:-1]
                if len(candidate) < 10:
                    break

    # Heuristic 2: try to balance brackets and close open strings
    # Count unmatched braces/brackets
    open_braces = cleaned.count('{') - cleaned.count('}')
    open_brackets = cleaned.count('[') - cleaned.count(']')
    # Check unescaped quote parity
    quote_count = _count_unescaped_quotes(cleaned)
    needs_closing_quote = (quote_count % 2) == 1

    candidate = cleaned
    if needs_closing_quote:
        candidate = candidate + '"'
    if open_brackets > 0:
        candidate = candidate + (']' * open_brackets)
    if open_braces > 0:
        candidate = candidate + ('}' * open_braces)

    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        # As a last resort, try trimming after the last comma to remove partial array element
        last_comma = cleaned.rfind(',')
        if last_comma != -1:
            candidate = cleaned[:last_comma]
            # close open structures conservatively
            if needs_closing_quote and '"' not in candidate[-1]:
                candidate = candidate + '"'
            if open_brackets > 0:
                candidate = candidate + (']' * open_brackets)
            if open_braces > 0:
                candidate = candidate + ('}' * open_braces)
            try:
                return json.loads(candidate)
            except Exception:
                return None
        return None


def _normalize_json_string(cleaned: str) -> str:
    """Replace literal newline characters inside JSON string values with spaces so json.loads can parse them."""
    out_chars = []
    in_string = False
    escape = False
    for c in cleaned:
        if c == '"' and not escape:
            in_string = not in_string
            out_chars.append(c)
            escape = False
            continue
        if c == '\\' and not escape:
            escape = True
            out_chars.append(c)
            continue
        if (c == '\n' or c == '\r') and in_string:
            # replace newline inside a JSON string with a single space
            out_chars.append(' ')
            escape = False
            continue
        out_chars.append(c)
        escape = False
    return ''.join(out_chars)


def extract_json_from_raw(raw_text: str):
    if not raw_text:
        return None

    cleaned = re.sub(r"```json\s*\n?|\n?```", "", raw_text).strip()

    if cleaned and not cleaned.startswith("{"):
        json_match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if json_match:
            cleaned = json_match.group(0)
        else:
            return None

    # Normalize raw: replace newlines inside string values with spaces first
    normalized = _normalize_json_string(cleaned)

    # First try a direct parse
    try:
        loaded = json.loads(normalized)
        return _sanitize_strings(loaded)
    except json.JSONDecodeError:
        # Attempt repair on normalized text
        repaired = _attempt_repair_and_load(normalized)
        if repaired is not None:
            return _sanitize_strings(repaired)
        return None
