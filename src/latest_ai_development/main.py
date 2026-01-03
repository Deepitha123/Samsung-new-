import json
import sys
import re

from crews.discovery_crew import run_discovery_crew
from crews.collection_crew import run_collection_crew
from crews.analysis_crew import run_analysis_crew
from crews.aggregation_crew import run_aggregation_crew
from crews.customer_intelligence_crew import run_customer_intelligence_crew
from tools.token_counter import get_token_summary
from tools.summarizer import summarize_text


# --------------------------------------------------
# Utility: Extract JSON from markdown-wrapped LLM output
# --------------------------------------------------
def _sanitize_strings(obj):
    """Recursively replace newline characters in strings with spaces to keep JSON machine-parsable."""
    if isinstance(obj, str):
        return obj.replace('\n', ' ').replace('\r', ' ')
    if isinstance(obj, list):
        return [ _sanitize_strings(x) for x in obj ]
    if isinstance(obj, dict):
        return { k: _sanitize_strings(v) for k, v in obj.items() }
    return obj


def _attempt_repair_and_load(cleaned: str):
    """Try to repair common truncation/malformed issues by trimming after the last plausible closing brace/bracket."""
    import json
    # Quick attempt: try loading as-is
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Heuristic: trim to last '}' or ']' and attempt to parse
    last_closing = max(cleaned.rfind('}'), cleaned.rfind(']'))
    if last_closing == -1:
        return None

    candidate = cleaned[:last_closing+1]
    # Try progressively trimming trailing characters until valid JSON
    while candidate:
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            candidate = candidate[:-1]
            # Skip small candidates
            if len(candidate) < 10:
                break
    return None


from utils.json_utils import extract_json_from_raw



def main(company_name: str):
    print(f"\n🚀 Starting Competitor Intelligence for: {company_name}\n")

    # --------------------------------------------------
    # 1️⃣ Discovery Phase
    # --------------------------------------------------
    print("🔍 Discovering competitors...")
    discovery_output = run_discovery_crew(company_name)

    discovery_data = (
        discovery_output.json_dict
        or extract_json_from_raw(discovery_output.raw)
    )

    if not discovery_data:
        raise RuntimeError("❌ Discovery crew did not return valid JSON")

    competitors = discovery_data.get("competitors", [])
    print(f"✅ Found {len(competitors)} competitors")

    # --------------------------------------------------
    # 2️⃣ Collection Phase
    # --------------------------------------------------
    print("\n🌐 Collecting competitor data...")
    collected_data = []

    for comp in competitors:
        name = comp.get("name")
        website = comp.get("website")

        if not website:
            print(f"⚠️ Skipping {name}, no website found")
            continue

        try:
            collection_output = run_collection_crew(name, website)
            collection_data = (
                collection_output.json_dict
                or extract_json_from_raw(collection_output.raw)
            )

            if collection_data:
                collected_data.append(collection_data)
                print(f"  ✔ Collected data for {name}")
            else:
                print(f"  ⚠️ No structured data for {name}")

        except Exception as e:
            print(f"  ❌ Failed collecting {name}: {e}")

    # Create concise summaries for collected data to reduce tokens in later steps
    print("\n🧾 Summarizing collected competitor data to reduce token usage...")
    for comp in collected_data:
        try:
            comp_text = f"""
        Features: {comp.get("features", [])}
        Pricing: {comp.get("pricing", "")}
        Offerings: {comp.get("offerings", [])}
        """
            comp_summary = summarize_text(comp_text, max_tokens=200)
            comp["summary"] = comp_summary
        except Exception as e:
            print(f"⚠️ Failed to summarize {comp.get('competitor', 'unknown')}: {e}")
            comp["summary"] = ""


    # --------------------------------------------------
    # 2️⃣.5 Customer Intelligence Phase (🔥 NEW)
    # --------------------------------------------------
    print("\n🧑‍💬 Running customer intelligence...")

    customer_insights = {}

    for comp in collected_data:
        name = comp["competitor"]

        sources = [
            f"https://www.google.com/search?q={name}+reviews",
            f"https://www.trustpilot.com/review/{name.lower()}.com",
            f"https://www.g2.com/products/{name.lower()}/reviews"
        ]

        try:
            ci_output = run_customer_intelligence_crew(name, sources)

    # Extract real JSON from CrewOutput objects
            ci_data = {}
            for agent_name, out in ci_output.items():
                if hasattr(out, "json_dict") and out.json_dict:
                    ci_data[agent_name] = out.json_dict
                elif hasattr(out, "raw"):
                    ci_data[agent_name] = extract_json_from_raw(out.raw)

            ci_summary = summarize_text(json.dumps(ci_data), max_tokens=250)

            customer_insights[name] = {
        "data": ci_data,
        "summary": ci_summary
    }

            print(f"  ✔ Customer intelligence collected for {name}")
        except Exception as e:
            print(f"  ❌ Customer intelligence failed for {name}: {e}")

    # --------------------------------------------------
    # 3️⃣ Strategic Analysis Phase (now with customer data)
    # --------------------------------------------------
    print("\n🧠 Running strategic analysis...")
    analysis_output = run_analysis_crew(company_name, collected_data, customer_insights)

    strategy_data = (
        analysis_output.json_dict
        or extract_json_from_raw(analysis_output.raw)
    )

    if not strategy_data:
        raise RuntimeError("❌ Strategic analysis failed")

    # --------------------------------------------------
    # 4️⃣ Aggregation Phase
    # --------------------------------------------------
    print("\n📦 Aggregating final insights...")
    final_payload = {
        "company": company_name,
        "competitors": competitors,
        "competitor_details": collected_data,
        "customer_intelligence": customer_insights,
        "strategy": strategy_data
    }

    aggregation_output = run_aggregation_crew(final_payload)
    exec_summary = (
    aggregation_output.json_dict
    or extract_json_from_raw(aggregation_output.raw)
)


    final_json = {
    "company": company_name,
    "competitors": competitors,
    "competitor_details": collected_data,
    "customer_intelligence": customer_insights,
    "strategic_insights": strategy_data,
    "executive_summary": exec_summary
}



    if not final_json:
        raise RuntimeError("❌ Aggregation failed")

    # --------------------------------------------------
    # 5️⃣ Output
    # --------------------------------------------------
    print("\n✅ Competitor Intelligence Report Generated\n")
    print(json.dumps(final_json, indent=2))

    with open("competitor_report.json", "w", encoding="utf-8") as f:
        json.dump(final_json, f, indent=2)

    print("\n💾 Saved as competitor_report.json\n")

    # --------------------------------------------------
    # 6️⃣ Token Usage Summary
    # --------------------------------------------------
    print(get_token_summary())


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py <company_name>")
        sys.exit(1)

    company = sys.argv[1]
    main(company)
