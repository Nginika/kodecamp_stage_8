import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from agents.quality import QualityAgent


load_dotenv()


llm = ChatOpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    model=os.getenv("MODEL_NAME"),
    temperature=0,
)


agent = QualityAgent(llm)

diff = """
diff --git a/services/blog_service.py b/services/blog_service.py
--- a/services/blog_service.py
+++ b/services/blog_service.py
@@ -1,5 +1,15 @@
+def slugify_title(title: str):
+    # Duplicating logic already in utils/string_helpers.py
+    try:
+        return title.lower().strip().replace(" ", "-")
+    except Exception:
+        # Bare exception handling / swallowing errors silently
+        pass
+    return ""
"""


changed_files = [
    "services/blog_services.py"
]


repo_path = "./test_repo"


print("=== STARTING CODE QUALITY AND MAINTAINABILITY REVIEW ===")

result = agent.review(
    diff=diff,
    changed_files=changed_files,
    repo_path=repo_path,
)

print("\n=== QUALITY AGENT RESULT ===")
print(result)