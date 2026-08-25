import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from agents.security import SecurityAgent

load_dotenv()

llm = ChatOpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    model=os.getenv("MODEL_NAME"),
    temperature=0,
)

agent = SecurityAgent(llm)

diff = """
diff --git a/login.py b/login.py
--- a/login.py
+++ b/login.py
@@ -1,5 +1,8 @@
 def login(username, password):
+    query = f"SELECT * FROM users WHERE username = '{username}'"
+    return database.execute(query)
+
     if authenticate(username, password):
         return True

     return False
"""
changed_files = ["checkout.py"]

result = agent.review(
    diff=diff,
    changed_files=changed_files,
    repo_path="./test_repo",
)

print(result)