# Contributing to CodeWall

Start with a small example that someone else can reproduce. For a scoring change, include both input files, their expected relationship and the old and new Jaccard, LCS and combined scores. A useful example has one change at a time, such as reordering two statements.

1. Follow the [setup instructions](README.md#setup) and create a branch from the current default branch.
2. Use synthetic code you wrote or have permission to share. Leave student submissions, identifying filenames, credentials, reports and database exports out of commits.
3. Add a regression test in `tests/`. Run `python -m unittest discover -s tests -v` and describe any checks you could not run.
4. For UI changes, check the dashboard, result page and history with a disposable account. Show before and after screenshots with sample data.
5. Open a focused pull request describing the change, test results and effects on existing scores or saved records. Flag new dependencies and any schema changes.

For sensitive issues, contact a maintainer privately. Avoid placing personal data or security details in public issues. See [security guidance](SECURITY.md).

## Database check

This opt-in test writes two disposable accounts and sample comparisons. It requires a fresh local database named `cwtest` and refuses to run against remote hosts or a populated users table. It leaves test records in place. Use a new disposable instance for every run.

1. Follow [setup](README.md#setup) with DB_HOST set to 127.0.0.1 or localhost and DB_NAME set to cwtest. Load schema.sql and use the restricted app account. Use a certificate valid for the selected hostname.
2. From the project root, run the following in PowerShell. Set CW_TEST_CA to the public CA certificate file if using a local CA. This setting applies only to the database test.

```powershell
$env:CW_RUN_DB_TEST = "1"
try {
    .\.venv\Scripts\python.exe -m unittest discover -s tests -v
} finally {
    Remove-Item Env:CW_RUN_DB_TEST
}
```

The test checks the negotiated TLS connection, registration, login, comparison, account-specific history, report access, deletion and clearing. It passed locally on MariaDB 11.8.9 with Python 3.12. The production deployment was outside the scope of this check.
