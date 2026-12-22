# CodeWall verification notes

This source snapshot preserves the team credits in the [README](../README.md). The application code, tests and examples are unchanged from the version tested with Python 3.12 on Linux.

## Reproduce the checks

1. Follow the [setup guide](../README.md#setup) with the [tested package versions](../constraints-tested.txt). Run `python -m pip check` in the active virtual environment.
2. Run `python -m unittest discover -s tests -v`. Eight tests run without a database. They cover token normalization, ordering, tokenization call counts, input limits, sign-in redirects, comparison, deletion and PDF generation.
3. For the ninth test, follow the [database guide](../CONTRIBUTING.md#database-check). The test uses two disposable accounts on a fresh local database with TLS. It checks that clearing one account’s history leaves the other account’s PDF accessible.
4. Compare [total.py](../examples/total.py) and [positive.py](../examples/positive.py) in the dashboard. Expect 84.62% Jaccard, 80.00% LCS and 81.85% overall. The extra condition changes the result for lists containing negative numbers.

## Scope

The database workflow was tested on MariaDB 11.8.9. The screenshots use synthetic data. These checks cover local behavior only. Review deployment settings, dependency updates and data handling separately before hosting a public instance.
