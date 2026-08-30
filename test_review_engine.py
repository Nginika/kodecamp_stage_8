from langchain_openai import ChatOpenAI
from agents.review_engine import ReviewEngine
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

# LLM_MODEL_NAME = os.environ.get("LLM_MODEL_NAME", "gemini-2.5-flash")
llm = ChatOpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    model=os.getenv("MODEL_NAME"),
    temperature=0,
)

# llm = ChatGoogleGenerativeAI(
#     model="gemini-2.5-flash",
#     temperature=0,
#     google_api_key=os.getenv("GEMINI_API_KEY"),
# )

engine = ReviewEngine(llm)

diff = """
diff --git a/services/order_service.py b/services/order_service.py
--- a/services/order_service.py
+++ b/services/order_service.py
@@ -10,3 +10,14 @@
 def get_user_orders(users, db):
-    return get_orders_for_users(users, db)
+    results = []
+
+    for user in users:
+        orders = db.query(
+            "SELECT * FROM orders WHERE user_id = ?",
+            user.id
+        )
+        results.append(orders)
+
+    return results
"""

changed_files = [
    "services/order_service.py"
]

repo_path = "./test_repo"

result = engine.run_agents(
    diff=diff,
    changed_files=changed_files,
    repo_path=repo_path,
)

print("\n=== FINAL REVIEW ===")

print(
    "Recommendation:",
    result.get("recommendation")
)

print("\n=== FINDINGS ===")

for finding in result.get("findings", []):
    print(f"\nTitle: {finding.get('title')}")
    print(f"Category: {finding.get('category')}")
    print(f"Severity: {finding.get('severity')}")
    print(f"Confidence: {finding.get('confidence')}")
    print(f"File: {finding.get('file')}")
    print(f"Location: {finding.get('location')}")
    print(f"Explanation: {finding.get('explanation')}")
    print(f"Impact: {finding.get('impact')}")
    print(f"Recommendation: {finding.get('recommendation')}")