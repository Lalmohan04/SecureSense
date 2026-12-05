import sys

print(f"Python: {sys.version}")
try:
    import fastapi, streamlit, httpx, pydantic_settings
    print("FastAPI, Streamlit, HTTPX and pydantic-settings imports: OK")
except ImportError as exc:
    print(f"Missing dependency: {exc}")
    raise SystemExit(1)
