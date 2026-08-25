import sys
from agents.correctness import CorrectnessAgent
from tools.git_tools import get_diff, get_changed_files
from langchain_openai import ChatOpenAI
from tools.git_tools import (
    is_git_repository,
    get_changed_files,
    get_diff,
)
from tools.repository_tools import (
    read_file,
    list_directory,
    search_repository,
)
from dotenv import load_dotenv
import os



load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "nvidia/nemotron-3-nano-30b-a3b:free")

repo_path = sys.argv[1]

print("=== Repository Check ===")
print(is_git_repository(repo_path))

print("\n=== Changed Files ===")
for file in get_changed_files(repo_path):
    print(file)

print("\n=== Git Diff ===")
print(get_diff(repo_path))

print("\n=== Repository Files ===")
for file in list_directory(repo_path):
    print(file)



llm = ChatOpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1",
    model=MODEL_NAME,
    temperature=0,
)
agent = CorrectnessAgent(llm)

diff = get_diff(repo_path)
changed_files = get_changed_files(repo_path)


findings = agent.review(
    diff=diff,
    changed_files=changed_files,
)

print("\n=== Correctness Findings ===")
print(findings)

for finding in findings:
    print(finding.model_dump())