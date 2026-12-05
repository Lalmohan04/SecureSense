# Contributing to SecureSense

Thanks for your interest in improving SecureSense. This is a research prototype, so **correctness, reproducibility, and security discipline** matter more than feature count.

## Ground rules

- **No misleading security claims.** Do not add fabricated benchmarks or claim standards compliance without verified test vectors.
- **Keep architecture boundaries clean.** API (transport), services (logic), crypto, domain, and dashboard (UI) should stay separated.
- **No secrets in git.** Never commit `.env`, keys, tokens, or real device data.
- **Prefer small, reviewable PRs.** Include tests/docs for behavior changes.

## Development setup

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
Copy-Item .env.example .env
```

Set a local demo key in `.env` (16-byte hex):

```env
ASCON_KEY_HEX=00112233445566778899aabbccddeeff
```

## Run locally

```powershell
# API
.\.venv\Scripts\python.exe -m uvicorn apps.api.main:app --host 127.0.0.1 --port 8000 --reload

# Dashboard (separate terminal)
.\.venv\Scripts\python.exe -m streamlit run apps/dashboard/app.py --server.headless true
```

## Tests and checks

```powershell
pytest
ruff check .
python scripts/check_environment.py
python scripts/check_ascon_kat.py
```

## Pull request checklist

- [ ] Change is scoped and documented.
- [ ] Tests added/updated (and passing).
- [ ] No secrets, keys, or sensitive logs added.
- [ ] Docs/README updated if setup or behavior changed.
- [ ] No fake measurements or unsupported crypto claims.

## Reporting bugs

Please include:
- Expected vs. actual behavior
- Reproduction steps
- OS, Python version, and logs (with secrets removed)
