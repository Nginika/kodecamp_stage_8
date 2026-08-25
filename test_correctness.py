import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from agents.correctness import CorrectnessAgent

load_dotenv()

llm = ChatOpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    model=os.getenv("MODEL_NAME"),
    temperature=0,
)

agent = CorrectnessAgent(llm)

# BUG TEST
# diff = """
# diff --git a/checkout.py b/checkout.py
# index 123..456 100644
# --- a/checkout.py
# +++ b/checkout.py
# @@ -1,8 +1,8 @@
#  from payment import process_payment

#  def checkout(payment):
#      result = process_payment(payment)

# -    if result["status"] == "success":
# +    if result["status"] == "failed":
#          return "Payment successful"

#      return "Payment failed"
# """

# NO BUG TEST
diff = """
diff --git a/example.py b/example.py
--- a/example.py
+++ b/example.py
@@ -1,3 +1,4 @@
 def add(a, b):
     return a + b
+
+    
"""

changed_files = ["checkout.py"]

result = agent.review(
    diff=diff,
    changed_files=changed_files,
    repo_path="./test_repo",
)

print(result)