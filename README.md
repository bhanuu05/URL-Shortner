# Minimal Python URL Shortener

A compact URL shortener using **Flask + SQLite** in the backend and **HTML/CSS/JS** in the frontend.

## Files

- `app.py` — Flask app, SQLite setup, short-code generator, and routes
- `templates/index.html` — Frontend form and links table
- `static/style.css` — Styling
- `static/script.js` — `fetch()` API calls and copy button
- `tests/test_app.py` — Automated tests

## Run

```powershell
.venv\Scripts\python.exe app.py
```

Open <http://127.0.0.1:5000> in your browser.

## Test

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
```
