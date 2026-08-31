# AI Code Review System

An agentic AI code review system that uses a Supervisor Agent and multiple specialist review agents to analyze code changes in the context of a Git repository.

The system can review local repositories, Git diffs, individual commits, and pull-request-style branch comparisons.

## Features

* Supervisor Agent dynamically selects relevant specialist agents.
* Six specialist review agents:

  * Correctness & Logic
  * Security
  * Architecture & Design
  * Performance & Scalability
  * Code Quality & Maintainability
  * Testing
* Specialists can inspect repository files and search repository content for additional context.
* High-severity findings can be cross-validated by another specialist.
* Findings are consolidated to remove duplicate or overlapping issues.
* Findings include:

  * Title
  * Category
  * Severity
  * Confidence
  * File
  * Location
  * Explanation
  * Impact
  * Recommended fix
* Final reviews provide an overall recommendation:

  * `APPROVE`
  * `APPROVE WITH COMMENTS`
  * `REQUEST CHANGES`
  * `BLOCK MERGE`
* Streamlit UI for running and viewing reviews.
* Command-line interface for running reviews from the terminal.
* Filters for findings by file, category, and severity.
* Review history for revisiting previous reviews.
* Supports:

  * Local repositories
  * Git diffs
  * Individual commits
  * Pull-request-style base/head comparisons
* Reproducible evaluation scenarios for testing the review system.

## Project Structure

```text
.
├── agents/
│   ├── architecture.py
│   ├── consolidator.py
│   ├── correctness.py
│   ├── performance.py
│   ├── quality.py
│   ├── review_engine.py
│   ├── security.py
│   ├── supervisor.py
│   └── testing.py
│
├── models/
│   └── findings.py
│
├── tools/
│   ├── agent_tools.py
│   ├── git_tools.py
│   └── repository_tools.py
│
├── test_repo/
│   ├── controllers/
│   ├── models/
│   ├── repositories/
│   ├── services/
│   ├── tests/
│   ├── utils/
│   ├── checkout.py
│   └── payment.py
│
├── evaluation/
│   ├── create_scenarios.py
│   ├── README.md
│   ├── scenario_1.md
│   ├── scenario_2.md
│   ├── scenario_3.md
│   ├── scenario_4.md
│   └── scenario_5.md
│
├── main.py
├── ui.py
├── review_history.py
├── requirement.txt
├── .env.example
├── .gitignore
└── README.md
```

## Requirements

* Python 3.10+
* An OpenRouter API key
* A Git repository to review

## Installation

Clone the repository and enter the project directory:

```bash
git clone <repository-url>
cd <repository-directory>
```

Create a virtual environment.

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux/macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file in the project root.

Use `.env.example` as the template:

```env
OPENROUTER_API_KEY=<your openrouter api key>
MODEL_NAME=<your llm model name>
```

Replace the placeholders with your actual OpenRouter API key and the model you want to use.

The application reads:

* `OPENROUTER_API_KEY` — OpenRouter authentication key.
* `MODEL_NAME` — LLM model used by the review agents.

Do not commit `.env` or expose your API key.

## Running the Application

The Agent UI is built with Streamlit.

Start it with:

```bash
streamlit run ui.py
```

The Streamlit interface will open in your browser.

## Running Reviews from the CLI

The project also provides a command-line interface through `main.py`.

The CLI uses the same review engine as the Streamlit UI and supports local repositories, commits, pull-request-style comparisons, and Git diffs.

### Local Repository

Review the current changes in a local or cloned repository:

```bash
python main.py ./test_repo
```

### Individual Commit

Review a specific commit:

```bash
python main.py ./test_repo --type commit --commit <commit-hash>
```

Example:

```bash
python main.py ./test_repo --type commit --commit abc1234
```

### Pull Request

Review the changes between a base and head branch:

```bash
python main.py ./test_repo --type pull-request --base main --head feature-branch
```

### Git Diff

Review a supplied Git diff:

```bash
python main.py ./test_repo --type diff --diff "<git-diff>" --changed-files services/order_service.py
```

Multiple changed files can be supplied:

```bash
python main.py ./test_repo \
    --type diff \
    --diff "<git-diff>" \
    --changed-files services/order_service.py repositories/order_repository.py
```

The CLI prints the final review recommendation and the findings produced by the review engine, including severity, confidence, affected file, explanation, impact, and recommended fix.

## Using the Agent UI

### 1. Select the Review Type

The UI supports four review input types:

* `Local Repository`
* `Commit`
* `Pull Request`
* `Git Diff`

### 2. Local Repository

Select **Local Repository** and provide the path to a local or cloned Git repository.

Example:

```text
C:\projects\my-repository
```

The system uses the repository's current changes as the review input.

### 3. Individual Commit

Select **Commit** and provide:

* Repository path
* Commit hash

Example:

```text
Repository: C:\projects\my-repository
Commit: abc1234
```

The system obtains the changes associated with the specified commit and sends them through the review pipeline.

### 4. Pull Request

Select **Pull Request** and provide:

* Repository path
* Base branch/ref
* Head branch/ref

Example:

```text
Repository: C:\projects\my-repository
Base branch: main
Head branch: feature/payment-fix
```

The system reviews the changes between the base and head references.

This implementation uses local Git references rather than requiring direct GitHub or GitLab API integration.

### 5. Git Diff

Select **Git Diff** and provide:

* Repository path
* Git diff
* Changed files

Changed files should be provided one per line.

Example:

```text
services/payment_service.py
repositories/payment_repository.py
```

### 6. Start the Review

Click **Start Code Review**.

The system then:

1. Prepares the review input.
2. Sends the change to the Supervisor Agent.
3. The Supervisor selects relevant specialist agents.
4. Selected specialists inspect the changes and repository context.
5. High-severity findings may be cross-validated.
6. The Consolidation Agent combines the findings.
7. A final review report and recommendation are displayed.

## Review Report

The final report displays the overall recommendation and individual findings.

Each finding can contain:

* **Title**
* **Category**
* **Severity**
* **Confidence**
* **File**
* **Location**
* **Explanation**
* **Impact**
* **Recommendation**

Findings can be filtered by:

* File
* Category
* Severity

## Review History

Completed reviews are stored in `review_history.json`.

Previous reviews can be selected from the **Review History** section in the Streamlit sidebar.

This allows previously generated reports to be revisited without running the review again.

## Evaluation Scenarios

The project includes five evaluation scenarios covering different review areas:

1. Correctness
2. Security
3. Performance
4. Architecture
5. Testing

The evaluation documentation is located in:

```text
evaluation/
```

For detailed instructions on creating, running, and cleaning the evaluation scenarios, see:

```text
evaluation/README.md
```

### Creating the Evaluation Scenarios

Run:

```bash
python evaluation/create_scenarios.py
```

The script creates the intentionally dysfunctional source files for:

* Scenario 1 — Correctness
* Scenario 2 — Security
* Scenario 4 — Architecture
* Scenario 5 — Testing

**Scenario 3 — Performance is independently testable.**

Its dysfunctional performance code already exists in:

```text
test_repo/services/order_service.py
```

The evaluation script does not create, overwrite, or delete the Scenario 3 file. This means Scenario 3 can be reviewed independently without first running the scenario setup script.

The script also uses `create_file_if_missing()`, so existing evaluation files are not overwritten.

### Running Individual Scenarios

Each scenario can be tested independently.

For Scenarios 1, 2, 4, and 5, create the evaluation files first:

```bash
python evaluation/create_scenarios.py
```

Then review the relevant repository changes using either the Streamlit UI or CLI.

For Scenario 3, the existing performance scenario can be reviewed directly without running the scenario creation script.

For example:

```bash
python main.py ./test_repo
```

The Supervisor should select the relevant specialist agent based on the changes and repository context.

Compare the resulting findings against the corresponding:

```text
evaluation/scenario_1.md
evaluation/scenario_2.md
evaluation/scenario_3.md
evaluation/scenario_4.md
evaluation/scenario_5.md
```

### Cleaning Up

After evaluation, remove the intentionally dysfunctional files created by the scenario script:

```bash
python evaluation/create_scenarios.py --clean
```

This removes the files created for Scenarios 1, 2, 4, and 5.

The existing Scenario 3 performance file is **not modified or deleted**.

This allows Scenario 3 to remain independently testable while preventing the other intentionally vulnerable or defective files from remaining in the repository.

## Agent Architecture

The system follows a Supervisor/Sub-Agent architecture:

```text
                    Code Review Input
                           |
                           v
                   +---------------+
                   |   Supervisor   |
                   +---------------+
                           |
             Selects relevant specialists
                           |
       +----------+--------+--------+----------+----------+
       |          |        |        |          |          |
       v          v        v        v          v          v
 Correctness  Security  Architecture Performance Quality Testing
       |          |        |        |          |          |
       +----------+--------+--------+----------+----------+
                           |
                           v
                    Cross-Validation
                           |
                           v
                     Consolidation
                           |
                           v
                      Final Review
                           |
                           v
                Recommendation + Findings
```

The Supervisor does not perform the detailed review itself. It determines which specialists are relevant to the submitted changes.

Specialist agents can inspect files outside the changed code when repository context is required.

## Security

API keys must be provided through environment variables.

Never commit:

```text
.env
```

or any file containing a real API key.

Evaluation scenario source files containing intentionally vulnerable or dysfunctional code are also excluded from version control.

## Notes

The system is designed to prioritize meaningful software defects rather than subjective formatting preferences. Specialist agents should report style or maintainability concerns only when they materially affect maintainability or violate established repository conventions.



*******last minute edit, receives repo url and clones it. but currently works with local repo. no git integrations yet. ui not fully tested due to token limitation but functional. Goodluck to me *****