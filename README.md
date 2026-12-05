# Online Bookstore - Software Testing Project

## 1. Project Overview

This project demonstrates software testing techniques
through a Python-based online bookstore application.

The application includes pricing, discount calculation,
shipping fees, inventory management, order placement,
shipping, and cancellation operations.

The main objective is to evaluate software correctness,
identify and repair defects, improve test effectiveness,
and demonstrate automated regression testing.

## 2. Technologies

- Python 3.12
- Pytest
- Pytest-cov
- Git
- GitHub
- GitHub Actions

## 3. Testing Techniques

The following testing techniques were applied:

- Equivalence Partitioning (EP)
- Boundary Value Analysis (BVA)
- Decision Table Testing
- State Transition Testing
- Regression Testing
- Statement Coverage
- Branch Coverage
- Mutation Testing
- Continuous Integration (CI)
- Order-Dependent Testing and Test Isolation

## 4. Project Structure

```text
bookstore_project/
|-- .github/
|   `-- workflows/
|       `-- tests.yml
|-- bookstore/
|   |-- __init__.py
|   |-- pricing.py
|   `-- orders.py
|-- tests/
|   |-- test_starter.py
|   |-- test_pricing.py
|   |-- test_orders.py
|   `-- test_mutation_regression.py
|-- mutation_testing/
|   |-- mutants.py
|   `-- mutation_experiment.py
|-- flaky_testing/
|   |-- flaky_examples.py
|   `-- flaky_experiment.py
|-- .gitignore
|-- requirements.txt
`-- README.md
```

## 5. Installation

Python 3.12 is required.

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

## 6. Running the Tests

Run the complete regression test suite:

```bash
python -m pytest -v
```

Run statement and branch coverage analysis:

```bash
python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml
```

## 7. Defect Detection and Correction

Three application defects were identified and repaired:

| ID | Defect |
|---|---|
| DEF-01 | Incorrect premium discount threshold |
| DEF-02 | Rejection of orders matching available stock |
| DEF-03 | Incorrect cancellation of shipped orders |

Each defect was reproduced through automated tests
and repaired in a separate Git commit.

## 8. Coverage Results

| Metric | Starter Suite | Final Suite |
|---|---:|---:|
| Number of tests | 2 | 71 |
| Statement coverage | 60% | 100% |
| Branch coverage | 42.31% | 100% |

The final regression suite contains 71 passing tests.

## 9. Mutation Testing

Eight controlled mutants were evaluated against the
starter and expanded test suites.

Run the mutation testing experiment:

```bash
python mutation_testing/mutation_experiment.py
```

| Test Suite | Killed | Survived | Mutation Score |
|---|---:|---:|---:|
| Starter | 2 | 6 | 25% |
| Initial Expanded | 7 | 1 | 87.5% |
| Improved Expanded | 8 | 0 | 100% |

An additional regression test was introduced to detect
the surviving mutant.

All application mutations were removed after testing.

The final mutation score applies only to the eight
selected mutants.

## 10. Continuous Integration

GitHub Actions automatically executes the test suite
on push and pull request events.

The workflow uses Python 3.12 on Ubuntu, installs the
required dependencies, executes the tests, measures
coverage, and uploads the coverage XML artifact.

The CI experiment produced the following results:

| Execution | Passed | Failed | Status |
|---|---:|---:|---|
| Corrected application | 71 | 0 | Success |
| Temporary shipping fault | 58 | 13 | Failure |
| Restored application | 71 | 0 | Success |

The temporary fault was removed using Git revert,
preserving the complete experiment history.

## 11. Flaky and Order-Dependent Testing

An order-dependent test example was created to
demonstrate the risks of shared mutable test state.

The problem was repaired using a function-scoped
pytest fixture that provides an independent
Bookstore instance for each test.

Run the experiment:

```bash
python flaky_testing/flaky_experiment.py
```

| Metric | Before Repair | After Repair |
|---|---:|---:|
| Total runs | 10 | 10 |
| Passed runs | 5 | 10 |
| Failed runs | 5 | 0 |
| Pass rate | 50% | 100% |

Both test orders were deliberately evaluated.

The unstable demonstration is isolated from the
final regression test suite.

## 12. Final Results

- 71 passing automated tests
- 3 identified and repaired application defects
- 100% statement coverage
- 100% branch coverage
- 100% mutation score for the eight selected mutants
- Successful CI fault detection and recovery
- Successful repair of order-dependent tests

## 13. Limitations

Complete statement and branch coverage do not
guarantee the absence of software defects.

Mutation testing results are limited to the selected
mutants, and reliability results are limited to the
executed test orders and repetitions.

## 14. Repository

https://github.com/gktgkayac/bookstore-software-testing