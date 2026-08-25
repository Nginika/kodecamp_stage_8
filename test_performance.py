import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from agents.performance import PerformanceAgent


load_dotenv()


llm = ChatOpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    model=os.getenv("MODEL_NAME"),
    temperature=0,
)


agent = PerformanceAgent(llm)

diff = """
diff --git a/controllers/analytics_controller.py b/controllers/analytics_controller.py
--- a/controllers/analytics_controller.py
+++ b/controllers/analytics_controller.py
@@ -5,6 +5,8 @@ def get_user_metrics(user_ids: list[int], user_service: UserService):
     results = []
     for user_id in user_ids:
+        # Generic call where implementation details are hidden in the service layer
+        data = user_service.get_data(user_id)
         results.append({"user_id": user_id, "data": data})
     return results
"""


changed_files = [
    "controllers/analytics_controller.py"
]


repo_path = "./test_repo"


print("=== STARTING PERFORMANCE AND SCALABILITY REVIEW ===")

result = agent.review(
    diff=diff,
    changed_files=changed_files,
    repo_path=repo_path,
)

print("\n=== PERFORMANCE AGENT RESULT ===")
print(result)