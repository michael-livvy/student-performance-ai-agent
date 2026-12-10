# Reflection – Lab 4: Semantic Kernel Service Wrapper with Function Chains

**Student:** Olivia Michael | **Registration number:** 24215218
**Course:** B.Sc. Data Science and AI, CHRIST (Deemed to be University), Delhi NCR | **Academic year:** 2026–2027

> **Note to the student:** Answers 1, 2, 3, 4, 5, 6 and 8 describe the project as it was built and can be used as they are. **Answer 7 (challenges) must be rewritten by you** using only what you actually experienced. Read every answer once and change any sentence that does not match your own understanding. Delete this note before submitting.

## 1. Why did I select this application?

I selected a travel budget planner because it is a practical problem that most people understand. It also contains the steps that appear in many data science tasks: loading data, cleaning it, calculating results and reporting them. These steps depend on each other, so the application is a good fit for a function chain. It also works with fictional data and does not need any paid AI service.

## 2. What is the role of Semantic Kernel?

Semantic Kernel is the framework that organises and runs the functions. In this project it creates the `Kernel`, registers the plugin with `add_plugin`, and runs each function with `kernel.invoke`. The functions are normal Python functions made available to Semantic Kernel with the `@kernel_function` decorator. In this lab no AI model is used, so Semantic Kernel acts as a structured way to register and call functions. The same design could later be extended with an AI model.

## 3. Which functions did I develop?

I developed four native functions in `TravelBudgetPlugin`:

- `load_expenses` reads expense records from a JSON file or JSON text.
- `validate_expenses` checks the required columns and the amounts, removes invalid records and records each problem.
- `calculate_budget` finds the total expenses, the category-wise expenses, the highest-cost category and the remaining or exceeded budget.
- `generate_report` turns the results into a readable report.

There is also a small helper, `validate_budget`, which checks that the budget is a sensible number.

## 4. How are the functions connected in the chain?

The functions run in a fixed order: `load_expenses` → `validate_expenses` → `calculate_budget` → `generate_report`. Each function returns text, and most of them return JSON text. The text returned by one function is given directly as the input of the next one. `calculate_budget` also receives the budget value. An automated test checks that each function receives exactly the output of the previous function.

## 5. How does the service wrapper manage execution?

The `TravelBudgetService` class creates the kernel, registers the plugin and has one method for each stage. Every method calls `kernel.invoke`. The `run_chain` method checks the inputs, calls the stages in the correct order, passes each output to the next stage and prints the intermediate results. If something goes wrong, the wrapper stops and raises one clear error that names the stage and the reason, so the user does not see a confusing Semantic Kernel message.

## 6. How does function chaining improve automation?

Without a chain, a user would have to run each step, copy the result and give it to the next step. This is slow and easy to get wrong. With a chain, one call runs the whole workflow, the order is always the same, and every run uses the same checks. It also makes the program easier to test, because each function can be tested alone and the full chain can be tested as well. A new step can be added without changing the other functions.

## 7. What challenges did I face, and how did I solve them?

> **TO BE COMPLETED BY THE STUDENT.** Write only what really happened to you. Do not copy the example points below unless they are true for you.

*Possible things to think about (examples only, not a record of your experience):*

- Did you have trouble installing Semantic Kernel or choosing a Python version? (Semantic Kernel 1.47.0 needs Python 3.11 or newer.)
- Did you find it hard to understand how `@kernel_function`, `add_plugin` and `kernel.invoke` work together?
- Did you see generic error messages from Semantic Kernel and need to find the real reason?
- Did you have trouble with the project folder structure, Git, or uploading to GitHub?

*Your answer:*

[Write 4–6 sentences here about the challenges you actually faced and how you solved them.]

## 8. What future improvements could be added?

- Check that dates are valid and fall inside the trip dates.
- Detect duplicate expenses and unusually large expenses.
- Allow separate budgets for each category.
- Support CSV and Excel input and PDF or CSV report output.
- Add charts of category-wise spending.
- Support several currencies.
- Build a simple web or desktop interface.
- Add an optional AI step through Semantic Kernel that writes a friendly summary or gives saving tips, while keeping the calculations in the normal Python functions.
