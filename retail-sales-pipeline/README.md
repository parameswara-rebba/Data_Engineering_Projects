# Retail sales pipeline: a beginner data engineering project

You will build a small pipeline that takes messy shop data in CSV files, cleans it, checks it, loads it into a database, and answers business questions with SQL. It runs entirely on your computer and costs nothing. The data is made up.

```
CSV files  ->  Extract  ->  Transform  ->  Quality checks  ->  Load  ->  SQL reports
(data/raw)     (pandas)     (pandas)       (Python)           (SQLite)  (sql/analysis.sql)
```

## Step 1. Install Python

Install Python 3.11 or newer from [python.org](https://www.python.org/downloads/). On Windows, tick "Add Python to PATH" if the installer offers it. Check that it works:

```
python --version
```

On Mac or Linux, use `python3` for this command and the first command in step 2.

## Step 2. Set up the project

Open a terminal in the `retail-sales-pipeline` folder (the one containing this file). Create a virtual environment, which keeps this project's packages separate from the rest of your computer.

Windows (PowerShell):

```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell says that running scripts is disabled, run `Set-ExecutionPolicy -Scope Process RemoteSigned`, then activate again.

Mac or Linux:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

SQLite comes with Python, so there is no database to install.

## Step 3. Create and look at the raw data

```
python generate_data.py
```

This writes three files to `data/raw`: 50 customers, 8 products and 515 order rows. Open `orders.csv` and `customers.csv` and look for these problems, which were put there on purpose:

| Problem | Where | What the pipeline does |
|---|---|---|
| Duplicate orders | `orders.csv` | Keeps one copy |
| Missing customer | `orders.csv` | Rejects the row |
| Quantity of -1 | `orders.csv` | Rejects the row |
| Two date formats | `orders.csv` | Converts both to `YYYY-MM-DD` |
| Untidy city names | `customers.csv` | Trims spaces and fixes capitals |

## Step 4. Extract

Open `pipeline/extract.py`. It reads each CSV as plain text and changes nothing. Keeping extraction separate means that when a number looks wrong later, you can always compare it with the original.

## Step 5. Transform

Open `pipeline/transform.py`. It fixes the problems above, calculates `amount = quantity x unit_price`, and shapes the data into a **star schema**:

- `fact_sales` holds events: one row for each order.
- `dim_customer` and `dim_product` hold descriptions of who bought and what was bought.

Rejected rows are saved to `data/processed/rejected_orders.csv` with a reason. They are never silently dropped, so somebody can investigate them.

## Step 6. Check quality

Open `pipeline/quality.py`. It checks six rules, such as "order_id is unique". If any rule fails, the pipeline stops before touching the database.

## Step 7. Load

Open `sql/schema.sql` and `pipeline/load.py`. The tables are dropped and rebuilt on every run, so running the pipeline twice gives the same result instead of doubled data. This property is called **idempotency**, and it often comes up in interviews.

## Step 8. Run the whole pipeline

```
python run_pipeline.py
```

You should see `kept 480 orders, rejected 20`, six `PASS` lines, and three `loaded` lines. The 515 raw rows are 480 good orders + 20 rejected + 15 duplicates.

## Step 9. Answer questions with SQL

```
python run_queries.py
```

This runs `sql/analysis.sql`, which covers monthly revenue, revenue by category, and the top customer in each city. The first two use `GROUP BY` and `JOIN`; the third uses a CTE and a window function. You should see Electronics as the top category, with revenue of 596387.

## Step 10. Run the tests

```
python -m pytest
```

You should see `4 passed`. The tests use tiny hand-made tables, so you can work out the right answer in your head.

## Step 11. Make it your own

Try these in order. Each one teaches a new skill.

1. Add a query to `sql/analysis.sql`: the top 3 products by revenue.
2. Add a quality check: no order is dated in the future.
3. Add a `payment_method` column to the orders and carry it through to `fact_sales`.
4. Load only new orders instead of rebuilding the tables (incremental loading).
5. Swap SQLite for PostgreSQL, then schedule the pipeline daily with Apache Airflow.

Then put the project on GitHub so that you can show it to employers.

## If something goes wrong

| Message | Fix |
|---|---|
| `No module named 'pandas'` | Activate the virtual environment, then repeat `pip install -r requirements.txt` |
| `No such file or directory: ...customers.csv` | Run `python generate_data.py` first |
| `warehouse.db not found` | Run `python run_pipeline.py` first |
