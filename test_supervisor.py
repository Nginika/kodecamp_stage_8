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
diff --git a/services/payment_service.py b/services/payment_service.py
--- a/services/payment_service.py
+++ b/services/payment_service.py
@@ -10,3 +10,8 @@ def process_payment(amount: float):
     return True
+
+def process_refund(transaction_id: str, amount: float) -> bool:
+    if amount <= 0:
+        raise ValueError("Refund amount must be positive")
+    return True
"""


changed_files = [
    "services/payment_services.py"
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
