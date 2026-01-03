from crewai import Agent
from pydantic import BaseModel
from typing import List


class RecommendedStrategy(BaseModel):
    pricing: str
    product: str
    technology: str
    market: str


# This schema forces the LLM to produce valid JSON and include a recommended_strategy block
class SWOT(BaseModel):
    positioning: str
    strengths: List[str]
    weaknesses: List[str]
    opportunities: List[str]
    threats: List[str]
    recommended_strategy: RecommendedStrategy


def get_strategy_agent(llm):
    return Agent(
        role="Strategic Analysis Agent",
        goal=("Perform a strategic, comparative analysis focused on smartphones and consumer electronics. "
              "Provide a data-driven assessment comparing Samsung vs Apple, Xiaomi, OnePlus, Huawei, and Google Pixel."),
        backstory=(
            "You are a senior strategy consultant specializing in smartphones and consumer electronics. "
            "You MUST output valid JSON only (no markdown, no explanations). "
            "Focus analysis on Samsung compared directly to competitors (Apple, Xiaomi, OnePlus, Huawei, Google Pixel). "
            "Ignore cloud, enterprise, ads, and software-only products. "
            "Base strengths and weaknesses on customer intelligence (top_features and top_issues), competitor features, pricing ranges, and feature competitiveness. "
            "Explicitly reference customer top_features and top_issues and competitor pricing when forming conclusions. "
            "Include a top-level 'recommended_strategy' object with pricing, product, technology, and market recommendations. "
            "IMPORTANT: All JSON string values MUST be single-line (no newline characters). Replace any newline with a single space. Keep each list item concise (one short sentence) and ensure the JSON is complete and parsable (no trailing commas)."
        ),
        llm=llm,
        output_pydantic=SWOT,   # Returns the expanded JSON schema including recommended_strategy
        verbose=True,
        allow_delegation=False
    )
