import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from agents.consolidator import ConsolidationAgent

load_dotenv()

llm = ChatOpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    model=os.getenv("MODEL_NAME"),
    temperature=0,
)

consolidator = ConsolidationAgent(llm)

findings = [
    {
        "agent": "performance",
        "findings": {
            "findings": [
                {
                    "title": "N+1 query problem",
                    "category": "performance",
                    "severity": "high",
                    "confidence": "high",
                    "file": "services/order_service.py",
                    "location": "lines 13-20",
                    "explanation": "A database query is executed inside a loop.",
                    "impact": "Causes excessive database queries as the number of users grows.",
                    "recommendation": "Use a single bulk query."
                }
            ]
        }
    },
    {
        "agent": "correctness",
        "findings": {
            "findings": [
                {
                    "title": "Return type changed",
                    "category": "correctness",
                    "severity": "medium",
                    "confidence": "medium",
                    "file": "services/order_service.py",
                    "location": "get_user_orders",
                    "explanation": "The function now returns a list of lists instead of the previous result.",
                    "impact": "Existing callers may break.",
                    "recommendation": "Verify that callers support the new return type."
                }
            ]
        }
    }
]

result = consolidator.review(findings)

print("\n=== CONSOLIDATED REVIEW ===")
print(result)