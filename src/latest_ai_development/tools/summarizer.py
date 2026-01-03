from crews.llm_factory import get_medium_llm
from tools.token_counter import estimate_tokens_for_model, track_token_usage


def summarize_text(text: str, max_tokens: int = 300) -> str:
    """Summarize the given text down to approximately max_tokens using the medium LLM.

    Falls back to a simple truncation if the LLM call fails.
    """
    try:
        # Allow forcing a local/mock summarizer via env var
        import os
        use_mock = os.getenv("USE_MOCK_SUMMARIZER", "false").lower() in ("1", "true", "yes")

        if use_mock:
            # Use local extractive summarizer
            return _simple_extractive_summary(text, max_tokens)

        try:
            llm = get_medium_llm()
        except:
            from crews.llm_factory import get_light_llm
            llm = get_light_llm()

        prompt = [
            {"role": "system", "content": "You are a concise summarization assistant."},
            {"role": "user", "content": f"Summarize the following text in no more than {max_tokens} tokens, focusing on features, complaints, and differentiators. Output plain text summary only.\n\n{text}"}
        ]

        # Estimate tokens for tracking
        input_tokens = estimate_tokens_for_model(text, llm.model)

        # Call the LLM (TokenTrackingLLM or underlying LLM should be compatible)
        resp = llm.call(prompt, max_tokens=max_tokens)
        summary = str(resp).strip() if resp else ""

        # Estimate output tokens and track
        output_tokens = estimate_tokens_for_model(summary, llm.model)
        track_token_usage(f"Summarizer ({llm.model})", input_tokens, output_tokens)

        # Fallback to extractive summary if empty
        if not summary:
            return _simple_extractive_summary(text, max_tokens)

        return summary
    except Exception as e:
        # Use a more capable local fallback instead of naive truncation
        print(f"⚠️ Summarizer failed: {e}. Using local extractive fallback summary.")
        return _simple_extractive_summary(text, max_tokens)


def _fallback_truncate(text: str, max_tokens: int) -> str:
    # Simple fallback that returns the first N characters approximating token count
    avg_chars_per_token = 4
    max_chars = max_tokens * avg_chars_per_token
    return (text[: max_chars] + "...") if len(text) > max_chars else text


def _simple_extractive_summary(text: str, max_tokens: int) -> str:
    """A lightweight extractive summarizer: split into sentences and greedily
    select the most informative ones until we reach max_tokens."""
    import re

    # Split text into sentences (best-effort)
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    if not sentences:
        return _fallback_truncate(text, max_tokens)

    selected = []
    current = ""

    for s in sentences:
        candidate = (current + " " + s).strip() if current else s
        # Estimate tokens using cl100k_base via existing helper
        est = estimate_tokens_for_model(candidate, "local")
        if est <= max_tokens:
            current = candidate
        else:
            # If adding the sentence would exceed, try to add a shortened version
            if not selected:
                # If nothing selected yet, truncate sentence to fit
                avg_chars_per_token = 4
                max_chars = max(50, max_tokens * avg_chars_per_token)
                return (s[: max_chars] + "...") if len(s) > max_chars else s
            break

    return current if current else _fallback_truncate(text, max_tokens)
