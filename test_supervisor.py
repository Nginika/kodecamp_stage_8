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
diff --git a/test_repo/services/order_service.py b/test_repo/se
rvices/order_service.py
index 0950be0..9acab37 100644
--- a/test_repo/services/order_service.py
+++ b/test_repo/services/order_service.py
@@ -1,3 +1,10 @@
 def get_user_orders(users, db):
-    
-    return []
\ No newline at end of file
+    results = []^M
+^M
+    for user in users:^M
 orders = db.query(^M
+            "SELECT * FROM orders WHERE user_id = ?",^M
+            user.id^M
+        )^M
+        results.append(orders)^M
+    return results
\ No newline at end of file
"""


changed_files = [
    "services/order_services.py"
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
