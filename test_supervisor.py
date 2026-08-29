import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from agents.supervisor import SupervisorAgent


load_dotenv()


llm = ChatOpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    model=os.getenv("MODEL_NAME"),
    temperature=0,
)


supervisor = SupervisorAgent(llm)

diff = """
diff --git a/repositories/order_repository.py b/repositories/order_repository.py
index 1234567..abcdefg 100644
--- a/repositories/order_repository.py
+++ b/repositories/order_repository.py
@@ -1,2 +1,7 @@
 def get_orders_for_users(user_ids, db):
-    return []
+    # Existing optimized implementation
+    return db.query(
+        "SELECT * FROM orders WHERE user_id IN (?)",
+        user_ids
+    )
"""


changed_files = [
    "repositories/order_repository.py"
]


repo_path = "./test_repo"

print("=== STARTING SUPERVISOR REVIEW ===")
selected = supervisor.select_agents(
    diff=diff,
    changed_files=changed_files,
    repo_path=repo_path,
)

print("\n=== SUPERVISOR SELECTED AGENTS ===")
print(selected)
