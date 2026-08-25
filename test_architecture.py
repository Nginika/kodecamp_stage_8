import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from agents.architecture import ArchitectureAgent


load_dotenv()


llm = ChatOpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    model=os.getenv("MODEL_NAME"),
    temperature=0,
)


agent = ArchitectureAgent(llm)


# Only provide the information that would normally come
# from the code-review system.
#
# Do NOT tell the agent about the existing architecture.
diff = """
diff --git a/controllers/user_controller.py b/controllers/user_controller.py
--- a/controllers/user_controller.py
+++ b/controllers/user_controller.py
@@ -1,5 +1,5 @@
 def get_user(user_service, user_id):
-    return user_service.get_user(user_id)
+    return user_service.fetch_user(user_id)
"""


changed_files = [
    "controllers/user_controller.py"
]


repo_path = "./test_repo"


print("=== STARTING ARCHITECTURE REVIEW ===")

result = agent.review(
    diff=diff,
    changed_files=changed_files,
    repo_path=repo_path,
)

print("\n=== ARCHITECTURE AGENT RESULT ===")
print(result)