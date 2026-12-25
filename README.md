# NeedWise — Person 1 starter

Person 1's catalog and FairPrice work for the simplified NeedWise project. The starter includes a small sample catalog, product filters and a price-history view. Sample prices are illustrative and are labeled in the app.

## Suggested language and tools

- Python with FastAPI for the API and local server
- SQLite for the local project database
- HTML, CSS and browser JavaScript for the catalog page

This keeps the team on one Python backend and avoids setting up a separate frontend build step. No model is trained or used. NeedCart belongs to Person 3 and can use the product API described in `docs/team-api-contract.md`.

## Windows setup

Install Python 3.12 or later. From PowerShell, move into this project folder, then run:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.\.venv\Scripts\uvicorn.exe app.main:app --app-dir backend --reload
```

Open the app at `http://127.0.0.1:8000`. FastAPI's interactive API reference is at `http://127.0.0.1:8000/docs`.

If `py` isn't available, use `python -m venv .venv` in the first command. On macOS or Linux, activate the environment with `source .venv/bin/activate`, then use the same pip install and Uvicorn commands.

The database file is created at `backend/data/needwise.sqlite3` on first run. It is ignored by Git. The app seeds eight illustrative listings with three sample price observations each.

## Person 1 scope

- Search the product catalog.
- Filter by category, price range, rating and stock.
- Sort by price or rating.
- Open a listing's recent price observations and see its 30-day median and observation count.
- Show a clear sample-data label.

The API intentionally leaves seller listing changes to Person 2. Its shared response shape and route prefixes are in `docs/team-api-contract.md`.

## Push Person 1's work to GitHub

1. Create an empty repository on GitHub. If your team already has a repository, clone it and copy these project files into a new `NeedWise` folder in that clone.
2. If the GitHub repository is empty, open PowerShell in this folder and push Person 1's work to its `main` branch:

```powershell
git init -b main
git add .
git commit -m "Add catalog and FairPrice feature"
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Replace the placeholder repository address with the one shown by GitHub. The other members can create their own branches from `main`, follow the route prefixes in the shared contract, and open pull requests.

If the team already has a GitHub repository, clone it first, copy these files into its `NeedWise` folder, and use a feature branch:

```powershell
git switch main
git pull
git switch -c person1/catalog-fairprice
git add NeedWise
git commit -m "Add catalog and FairPrice feature"
git push -u origin person1/catalog-fairprice
```

Then open a pull request from `person1/catalog-fairprice` into `main`.
