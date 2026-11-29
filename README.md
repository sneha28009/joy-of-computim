# AU-QUASAR Optoelectronic Calibrator

Locally hosted FastAPI + Jinja2 scientific analysis platform for Alliance University Physics 1.

## Run on Windows

Run `run.bat` or `.\run.ps1`. The launcher creates `.venv` if needed, installs
or refreshes dependencies when `requirements.txt` changes, and starts the
development server with automatic reload. The first run needs an internet
connection to download dependencies.

Open http://127.0.0.1:8040. Press `Ctrl+C` in the launcher window to stop.

## Manual setup

```powershell
cd D:\college\fastapi_projects
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

```powershell
.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8040
```

To listen on all interfaces:
```powershell
.venv\Scripts\python -m uvicorn app.main:app --host 0.0.0.0 --port 8040
```

Run tests:
```powershell
.venv\Scripts\python -m pytest -q
```

Scientific controls:
- Raw observations remain separate and are not overwritten by derived fields.
- Demo and reference data are explicitly labelled.
- The copper Fermi-energy formula is disabled unless instructor confirmation is selected.
- MATLAB, if installed, is detected; unavailable MATLAB requests fall back to Python.
