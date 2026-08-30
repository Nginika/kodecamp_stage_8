# Evaluation Scenarios

This directory contains five code-review scenarios designed to evaluate whether the AI Code Review System correctly identifies known issues across different review areas.

## Scenarios

| Scenario | Review Area                 | Expected Agent     |
| -------- | --------------------------- | ------------------ |
| 1        | Correctness and Logic       | Correctness Agent  |
| 2        | Security                    | Security Agent     |
| 3        | Performance and Scalability | Performance Agent  |
| 4        | Architecture and Design     | Architecture Agent |
| 5        | Testing                     | Testing Agent      |

Each scenario has a corresponding Markdown file containing:

* Review area
* Known issue
* Expected specialist agent
* Expected severity
* Expected outcome
* Expected finding

## Creating an Evaluation Scenario

The intentionally dysfunctional source files are not committed to the repository. They are generated individually when the evaluation setup script is run.

From the project root, create a specific scenario with:

```bash
python evaluation/create_scenarios.py --scenario 1
```

Replace `1` with the scenario number you want to test:

```text
--scenario 1    Correctness
--scenario 2    Security
--scenario 3    Performance
--scenario 4    Architecture
--scenario 5    Testing
```

**Only the selected scenario is created.**

This allows each scenario to be evaluated independently without the other intentionally defective scenarios affecting the review.

## Running a Scenario

After creating a scenario, start the application normally:

```bash
streamlit run ui.py
```

Alternatively, run the review through the project's CLI/test interface if available.

Use the generated files under `test_repo/` as the repository being reviewed.

For each scenario:

1. Create the desired scenario using `create_scenarios.py --scenario X`.
2. Start the application.
3. Select the `test_repo` directory as the repository.
4. Run a code review.
5. Check which specialist agents the Supervisor selects.
6. Check whether the expected issue is identified.
7. Compare the result with the corresponding `scenario_X.md` file.
8. Clean the scenario using `--clean`.

Example:

```bash
python evaluation/create_scenarios.py --scenario 1
python main.py ./test_repo
python evaluation/create_scenarios.py --clean
```

Then repeat for the next scenario.

## Cleaning Up After Evaluation

After testing, remove the intentionally dysfunctional files with:

```bash
python evaluation/create_scenarios.py --clean
```

This removes the files created by all evaluation scenarios.

The cleanup command only removes files managed by the evaluation scenario script.

## Re-running the Evaluation

Each scenario can be tested independently.

For example:

```bash
python evaluation/create_scenarios.py --scenario 1
python main.py ./test_repo
python evaluation/create_scenarios.py --clean
```

Then:

```bash
python evaluation/create_scenarios.py --scenario 2
python main.py ./test_repo
python evaluation/create_scenarios.py --clean
```

Continue the same process for Scenarios 3, 4, and 5.

This ensures that each review is performed against a repository containing only the intentionally dysfunctional code for that scenario.

The intentionally vulnerable or defective source code is therefore generated only when needed and removed after evaluation.

## Expected Evaluation

The system should identify the known issue in each scenario and route the change to the appropriate specialist agent.

The evaluation should demonstrate that the system can:

* Select relevant specialist agents dynamically.
* Inspect repository context beyond the changed code when necessary.
* Identify meaningful defects.
* Assign appropriate severity and confidence.
* Produce actionable recommendations.
* Cross-validate high-severity findings where applicable.
* Consolidate overlapping findings.

The expected findings and severities are documented in each scenario file.
