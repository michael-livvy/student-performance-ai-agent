# Smart Travel Budget Planner Using Semantic Kernel

**Lab 4: Building a Semantic Kernel Service Wrapper with Function Chains**

A Python project that loads travel expenses, checks the data, calculates the budget position and prints a readable report. The work is done by four native Python functions that are registered as a **Microsoft Semantic Kernel plugin** and run one after another by a **service wrapper**. It needs **no AI model, no API key and no internet connection** to run.

## Student details

| | |
|---|---|
| **Student name** | Olivia Michael |
| **Registration number** | 24215218 |
| **University** | CHRIST (Deemed to be University), Delhi NCR |
| **Course** | B.Sc. Data Science and AI |
| **Academic year** | 2026–2027 |

## Table of contents

1. [Problem statement](#problem-statement)
2. [Objectives](#objectives)
3. [Technologies used](#technologies-used)
4. [Repository structure](#repository-structure)
5. [Installation](#installation)
6. [How to run](#how-to-run)
7. [Function explanations](#function-explanations)
8. [Service wrapper](#service-wrapper)
9. [Function-chain workflow](#function-chain-workflow)
10. [Sample input and output](#sample-input-and-output)
11. [Validation and error handling](#validation-and-error-handling)
12. [Testing](#testing)
13. [Learning outcomes](#learning-outcomes)
14. [Adding screenshots](#adding-screenshots)
15. [References](#references)

## Problem statement

A traveller spends money on hotels, food, transport, sightseeing, shopping and other items. At the end of a trip it is hard to see quickly how much was spent in total, which category cost the most, and whether the trip stayed within budget. Expense records may also contain mistakes such as missing, negative or non-numeric amounts. This project automates the checking, calculation and reporting steps and handles bad data in a clear and safe way.

## Objectives

- Initialise Semantic Kernel in Python.
- Write at least three reusable native Python functions (this project has four).
- Register the functions as Semantic Kernel plugin functions using the `@kernel_function` decorator.
- Build a service wrapper that manages the execution of the functions.
- Create a sequential function chain in which each function's output becomes the next function's input.
- Add input validation and error handling.
- Display intermediate outputs and the final report.
- Test the workflow with different inputs, including invalid ones.
- Make sure the whole workflow works without a paid API key or commercial AI service.

## Technologies used

| Technology | Purpose |
|---|---|
| Python 3.11 or newer | Programming language (Semantic Kernel 1.47.0 requires Python 3.11+) |
| Microsoft Semantic Kernel 1.47.0 | Kernel, plugin registration (`@kernel_function`, `add_plugin`) and function invocation (`kernel.invoke`) |
| `json`, `math`, `pathlib`, `argparse`, `asyncio` | Python standard library |
| pytest | Automated tests |
| Jupyter / Google Colab | Notebook version of the lab |
| Git and GitHub | Version control and submission |

## Repository structure

```text
Lab04-SemanticKernel-FunctionChains/
│
├── README.md                 Project documentation (this file)
├── main.py                   Command-line program: runs the chain
├── service_wrapper.py        TravelBudgetService: kernel, plugin registration, chain execution
├── requirements.txt          Python dependencies
├── .gitignore                Files that Git should not track
├── LICENSE                   MIT licence
├── reflection.md             Reflection answers
│
├── plugins/
│   ├── __init__.py
│   └── travel_budget_plugin.py   The four Semantic Kernel native functions
│
├── data/
│   └── sample_expenses.json      Fictional sample expenses (12 records)
│
├── outputs/
│   └── README.md                 Notes about generated output files
│
├── screenshots/
│   └── README.md                 Which screenshots to add
│
├── notebooks/
│   └── Lab04_Smart_Travel_Budget_Planner.ipynb   Self-contained notebook version
│
└── tests/                        Automated tests (added because the lab asks for testing)
    ├── conftest.py
    └── test_travel_budget.py
```

## Installation

You need **Python 3.11 or newer**. Check with `python --version` (on some systems the command is `python3`).

```bash
# 1. Get the project (after you have uploaded it to GitHub, use your own username)
git clone https://github.com/<your-username>/Lab04-SemanticKernel-FunctionChains.git
cd Lab04-SemanticKernel-FunctionChains

# 2. Create a virtual environment
python -m venv venv

# 3. Activate it
#    Windows (Command Prompt):   venv\Scripts\activate
#    Windows (PowerShell):       venv\Scripts\Activate.ps1
#    macOS / Linux:              source venv/bin/activate

# 4. Install the dependencies
pip install -r requirements.txt
```

### Dependencies

| Package | Version | Needed for |
|---|---|---|
| `semantic-kernel` | 1.47.0 | The project itself |
| `pytest` | 8.0 or newer | Running the automated tests only |

No API keys, `.env` file or cloud account is needed.

## How to run

Run these commands from the project folder with the virtual environment active.

| Command | What it does |
|---|---|
| `python main.py` | Runs the chain on `data/sample_expenses.json` with a budget of Rs. 15,000 and prints every stage |
| `python main.py --budget 10000` | Same data with a different budget (this one is exceeded) |
| `python main.py --quiet` | Prints only the final report |
| `python main.py --data path/to/file.json --budget 20000` | Uses your own JSON expense file |
| `python main.py --quiet --save outputs/sample_report.txt` | Also saves the report to a file |
| `python main.py --demo` | Shows different budgets, invalid inputs and messy data |
| `python -m pytest -v` | Runs all automated tests |

To run the notebook, open `notebooks/Lab04_Smart_Travel_Budget_Planner.ipynb` in Jupyter or upload it to Google Colab and choose **Run all**. The notebook installs Semantic Kernel in its first code cell.

## Function explanations

All four functions are in `plugins/travel_budget_plugin.py`, inside the class `TravelBudgetPlugin`. Each method has the `@kernel_function` decorator, which is what makes it a Semantic Kernel native function. Each function receives simple values (text or a number) and returns text.

| # | Function | Input | Output | What it does |
|---|---|---|---|---|
| 1 | `load_expenses` | A JSON file path **or** JSON text | JSON text: `source`, `record_count`, `records` | Reads the expense records. Fails with a clear message if the file is missing, the JSON is broken, or the data is not a list of records. |
| 2 | `validate_expenses` | Output of function 1 | JSON text: `clean_records`, `valid_count`, `excluded_count`, `issues` | Checks that the five required columns exist. Excludes records with a missing, non-numeric or negative amount and logs each one. Converts numeric text such as `"2500"` to a number. Tidies category names; a blank category becomes `Other`; an unknown category is kept but flagged. |
| 3 | `calculate_budget` | Output of function 2 **and** a budget number | JSON text: `total_expenses`, `category_totals`, `highest_cost_category`, `remaining_balance`, `overspending`, `budget_status`, `percent_of_budget_used`, … | Adds up all expenses and each category, finds the highest-cost category and compares the total with the budget. |
| 4 | `generate_report` | Output of function 3 | Plain text | Builds the readable report, including data-quality notes when records were excluded or flagged. |

There is also a helper function, `validate_budget`, which accepts a budget only if it is a finite number greater than zero. It rejects text such as `"a lot"` and the values `True`/`False`.

## Service wrapper

`TravelBudgetService` (in `service_wrapper.py`) controls the whole run:

1. **Initialises Semantic Kernel:** `self.kernel = Kernel()`.
2. **Registers the plugin:** `self.kernel.add_plugin(TravelBudgetPlugin(), plugin_name="travel_budget")`.
3. **Invokes each function through Semantic Kernel:** the private method `_invoke` calls `kernel.invoke(plugin_name=..., function_name=..., **arguments)`.
4. **Runs the chain in the correct order** in `run_chain`: load → validate → calculate → report. The *actual output text* of each call is passed as the argument of the next call.
5. **Prints** every intermediate output and the final report (`show_steps=True`).
6. **Handles errors:** every failure is turned into a `TravelBudgetServiceError` that names the stage (`input`, `load`, `validate`, `calculate`, `report`) and gives the real reason.

Two things were discovered while testing and are handled in the wrapper:

- Semantic Kernel wraps every error from a plugin function in a generic `KernelInvokeException` ("Error occurred while invoking function…"). The real message is stored in `__cause__`, so the wrapper reads it from there.
- Semantic Kernel silently converts `True` to `1.0` for a `float` argument. For this reason the budget is checked **before** the chain starts.

The wrapper can also be used stage by stage: `await service.load(...)`, `await service.validate(...)`, `await service.calculate(..., budget)` and `await service.report(...)`.

## Function-chain workflow

```text
  Expense file / JSON text / list of records          Budget (number)
              |                                              |
              |        [ run_chain checks the budget first ] |
              v                                              |
   +---------------------+                                   |
   |   load_expenses     |                                   |
   +---------------------+                                   |
              |  JSON text (records)                         |
              v                                              |
   +---------------------+                                   |
   |  validate_expenses  |                                   |
   +---------------------+                                   |
              |  JSON text (clean records + issue log)       |
              v                                              v
   +---------------------------------------------------------------+
   |                       calculate_budget                        |
   +---------------------------------------------------------------+
              |  JSON text (totals, balance, status)
              v
   +---------------------+
   |   generate_report   |
   +---------------------+
              |  Text
              v
        Final report
```

The same flow in Mermaid format (GitHub draws this as a diagram):

```mermaid
flowchart TD
    A[Expense file / records] --> B[load_expenses]
    B -->|JSON| C[validate_expenses]
    C -->|JSON| D[calculate_budget]
    E[Budget value] --> D
    D -->|JSON| F[generate_report]
    F --> G[Final report]
```

## Sample input and output

### Sample input (`data/sample_expenses.json`, first 3 of 12 records)

```json
[
  {"expense_id": 1, "date": "2026-11-10", "category": "Hotel", "description": "Two nights accommodation", "amount": 4200},
  {"expense_id": 2, "date": "2026-11-10", "category": "Food", "description": "Lunch and dinner", "amount": 950},
  {"expense_id": 3, "date": "2026-11-11", "category": "Transportation", "description": "Local cab and metro", "amount": 1250}
]
```

All data in this project is fictional.

### Output of `python main.py --quiet` (budget Rs. 15,000)

This output was produced by actually running the project (`python main.py --quiet`):

```text
SMART TRAVEL BUDGET REPORT
========================================
Budget          : Rs. 15,000.00
Total expenses  : Rs. 14,100.00
Budget status   : Within budget
Remaining       : Rs. 900.00
Budget used     : 94.0%

Category-wise expenses (highest first):
  - Hotel: Rs. 6,300.00
  - Transportation: Rs. 2,650.00
  - Food: Rs. 2,000.00
  - Sightseeing: Rs. 1,500.00
  - Shopping: Rs. 1,100.00
  - Other: Rs. 550.00

Highest-cost category : Hotel
Records used          : 12
Records excluded      : 0
```

With `python main.py --budget 10000` the status becomes **Over budget** and the report shows `Overspent by    : Rs. 4,100.00`.

Without `--quiet`, the program also prints the output of Stage 1 (`load_expenses`), Stage 2 (`validate_expenses`) and Stage 3 (`calculate_budget`) before the final report.

## Validation and error handling

There are two kinds of problems, and they are treated differently.

**Bad individual records are excluded and reported.** The chain continues with the good records. Nothing is silently changed to zero.

| Problem in a record | What happens |
|---|---|
| Missing amount (`null`, empty text) | Record excluded, issue logged |
| Non-numeric amount (`"many"`, `"nan"`, `true`) | Record excluded, issue logged |
| Negative amount | Record excluded, issue logged |
| Numeric text (`"2500"`) | Converted to the number 2500 |
| Blank category | Changed to `Other`, issue logged |
| Unknown category (for example `Local Guide`) | Kept, issue logged |

**Problems that make the whole run meaningless stop the chain with a clear error.** The program prints the stage and the reason and exits with code 1.

| Problem | Example message |
|---|---|
| Empty dataset | `[validate] The expense dataset is empty.` |
| Missing required column | `[validate] Missing required columns: amount` |
| No valid record left | `[validate] No valid expense records remain after validation.` |
| File not found | `[load] Expense file not found: data/does_not_exist.json` |
| Broken JSON | `[load] Expense data is not valid JSON (…)` |
| Budget is zero, negative, text, `True`/`False`, `nan` or `inf` | `[input] Budget must be a finite number greater than zero.` |
| Wrong source type | `[input] Source must be a file path, JSON text or a list of records, not int.` |

The required columns are `expense_id`, `date`, `category`, `description` and `amount`.

## Testing

### Test status

| Test method | Status |
|---|---|
| Automated tests, `python -m pytest -v` | **69 passed** when run during the preparation of this repository, in a Linux environment with Python 3.12.3, Semantic Kernel 1.47.0 and pytest 9.2.0. |
| Notebook, all 14 code cells run top to bottom | **Ran without errors** in the same environment (Jupyter kernel, executed programmatically). |
| `python main.py`, `--quiet`, `--save` and `--demo` | **Ran successfully** in the same environment. |
| Same tests on Windows, macOS, Google Colab or your own computer | **Not yet run. You must run them yourself** and add your own screenshot. |

> Update this table with your own result after you run the tests on your computer (for example: "69 passed on Windows 11, Python 3.12").

### What the automated tests cover

The tests are in `tests/test_travel_budget.py` and need no API key or internet.

- Plugin registration: four functions, each with a description.
- Loading from a file and from JSON text; missing file, broken JSON, wrong data type.
- Valid dataset: all 12 records pass.
- Empty data, missing columns, missing amount, non-numeric amount, negative amount, numeric text.
- Invalid budgets: `0`, negative, `"a lot"`, `None`, `True`, `nan`, `inf`.
- Correct calculations: total Rs. 14,100, category totals, remaining budget Rs. 900 for a Rs. 15,000 budget, overspending Rs. 4,100 for a Rs. 10,000 budget, and the exact-budget case.
- Different budgets: 20000, 14100, 10000, 7000.
- The complete chain and the final report text.
- A "spy" test that proves each stage receives exactly the text returned by the previous stage.
- Service-wrapper error messages and the stage that failed.
- The command-line program, including the error exit code and `--save`.

### Run the tests

```bash
python -m pytest -v
```

A successful run ends with a line like `69 passed in 1.5s` (the time will differ).

### Manual test with different inputs

```bash
python main.py --demo
```

This shows the same data with three budgets, five invalid inputs that are handled with clear messages, and a messy dataset in which bad rows are excluded.

## Learning outcomes

After completing this lab I should be able to:

1. Create and initialise a Semantic Kernel `Kernel` in Python.
2. Write native Python functions and expose them with the `@kernel_function` decorator.
3. Register a plugin with `kernel.add_plugin` and run its functions with `kernel.invoke`.
4. Build a service wrapper class that manages the execution order of several functions.
5. Create a sequential function chain in which one function's output becomes the next function's input.
6. Validate data and handle errors in a way that gives clear messages.
7. Write automated tests with pytest, including tests for invalid input.
8. Organise a project as a GitHub repository with documentation.

## Adding screenshots

Screenshots are **not** created automatically. Run the project and capture your own (see `screenshots/README.md` for the full list and file names).

1. Run `python main.py` and take screenshots of the plugin registration, the intermediate stages and the final report.
2. Run `python main.py --demo` and `python -m pytest -v` and capture those results too.
3. Save the images in the `screenshots/` folder using the names listed in `screenshots/README.md`.
4. Remove the `<!--` and `-->` lines below so the images appear on the GitHub page.

<!--
![Plugin registration](screenshots/01_plugin_registration.png)
![Intermediate stages](screenshots/02_intermediate_stages.png)
![Final report](screenshots/03_final_report.png)
![Different budgets and error handling](screenshots/04_different_budgets_and_errors.png)
![Tests passed](screenshots/05_tests_passed.png)
-->

## References

- Semantic Kernel documentation (overview): https://learn.microsoft.com/en-us/semantic-kernel/overview/
- Semantic Kernel plugins: https://learn.microsoft.com/en-us/semantic-kernel/concepts/plugins/
- Adding native code as a plugin: https://learn.microsoft.com/en-us/semantic-kernel/concepts/plugins/adding-native-plugins
- Python API reference for `semantic_kernel.functions` (includes `kernel_function`): https://learn.microsoft.com/en-us/python/api/semantic-kernel/semantic_kernel.functions
- Semantic Kernel GitHub repository: https://github.com/microsoft/semantic-kernel
- Semantic Kernel on PyPI: https://pypi.org/project/semantic-kernel/
- pytest documentation: https://docs.pytest.org/
- GitHub Docs, "Quickstart for repositories": https://docs.github.com/en/repositories/creating-and-managing-repositories/quickstart-for-repositories
