# CodeWall

Compare two source files in a browser, inspect token overlap and order, and download a PDF summary. CodeWall helps reviewers decide where to look more closely.

![CodeWall comparison results for two Python programs with an overall score of 81.85%](docs/results.png)

## Try a comparison

After [setup](#setup), register a test account and sign in. Select [total.py](examples/total.py) and [positive.py](examples/positive.py), then choose **Analyze Source Code**.

| Measure | Sample result | Calculation |
| --- | ---: | --- |
| Jaccard | 84.62% | Shared distinct tokens divided by all distinct tokens |
| Longest common subsequence | 80.00% | Longest ordered match divided by the longer token count |
| Overall | **81.85%** | 40% Jaccard + 60% LCS, using unrounded scores |

Try reasoning through the input `[-3, 5]`. The first function returns 2. The second skips negative numbers and returns 5. Even a **High** score can hide a meaningful difference in behavior. Similarity alone cannot establish plagiarism.

Use **Download PDF Report** to save a summary or open **Comparison History** to revisit a report. History also lets you delete one record or clear your own records.

<details>
<summary>View the upload dashboard</summary>

![Dashboard with total.py and positive.py selected](docs/dashboard.png)

</details>

Both screenshots show the local app with a demo account and simulated database calls. The scores come from the comparison engine.

## How it works

```mermaid
flowchart TD
    A["Browser uploads two files"] --> B["Flask checks session, CSRF and input"]
    B --> C["Pygments normalizes tokens"]
    C --> D["Jaccard overlap"]
    C --> E["LCS order"]
    D --> F["Weighted score and level"]
    E --> F
    F --> G["MySQL comparison record"]
    F --> H["Result page"]
    G --> I["Account history"]
    G --> J["ReportLab PDF"]
```

- **Input** accepts UTF-8 files ending in .py, .java, .c, .cpp, .js, .h or .hpp. The entire request must fit within 2 MiB, including multipart overhead. Each file must yield 1–3,000 tokens.
- **Normalization** in [similarity.py](similarity.py) skips comments and whitespace and replaces names, numbers and strings with category labels. This can hide changes to constants and identifiers. LCS takes time proportional to the product of the two token counts.
- **Levels** use the unrounded score. High starts at 80%, Moderate at 50%, and Low covers the rest.
- **Storage** in [database.py](database.py) records filenames, scores, level, user ID and timestamp. Source text is processed in memory. The comparison table has no source text column.

## Setup

Use Python 3.12 for the tested local workflow. From a checkout of this branch, run the following in PowerShell on Windows.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c constraints-tested.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

On macOS or Linux use `python3 -m venv .venv` and substitute `.venv/bin/python` for the Windows interpreter path. The default run uses simulated database calls and skips the optional [two-account database check](CONTRIBUTING.md#database-check). The constraints file records the versions tested on Linux with Python 3.12.

### Run the web app

1. Create an empty MySQL-compatible development database with a trusted TLS certificate matching its hostname. Run [schema.sql](schema.sql) once in that database using a schema owner. The starter schema was tested locally on MariaDB 11.8.9 over TLS. Other MySQL-compatible servers may differ. Keep it separate from existing deployments.
2. Give the app account SELECT and INSERT on users and SELECT, INSERT and DELETE on comparisons. Use the provider's actual port. The configuration defaults to 4000.
3. Run the commands below once. Skip the copy if you already have a local .env file.

```powershell
Copy-Item .env.example .env -NoClobber
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```

4. Paste the generated value into SECRET_KEY in your local .env. Fill in DB_HOST, DB_PORT, DB_USER, DB_PASSWORD and DB_NAME. Leave PRODUCTION=false for local HTTP. Keep this file private.
5. Run `.\.venv\Scripts\python.exe app.py` and open [the local dashboard](http://127.0.0.1:5000/). Registration and history require the database. For a certificate error, check the hostname and trust chain before retrying.

## Project information

Built by Shaikh Kaif, Tahoor Afnan and Krushnayya N.P. as a team project at Verappa Nisty Engineering College.

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Verification notes](docs/release.md)

**License pending.** The team has not granted an open-source license in this repository.
