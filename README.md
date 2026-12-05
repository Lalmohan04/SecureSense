<div align="center">

# 🔐 SecureSense

**Lightweight authenticated encryption for IoT sensor communication — a research prototype**

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Crypto](https://img.shields.io/badge/AEAD-Ascon--AEAD128-6D28D9)](docs/CRYPTO_IMPLEMENTATION.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Status](https://img.shields.io/badge/status-research%20prototype-blue)](#project-status)

*A structured IoT security prototype that encrypts simulated sensor readings with **Ascon-AEAD128**, verifies them through a FastAPI backend, and visualizes the flow in a Streamlit dashboard.*

[Overview](#overview) • [Demo](#demo) • [Architecture](#architecture) • [Quick Start](#quick-start) • [API](#api) • [Security](#security--research-integrity) • [Roadmap](#roadmap)

</div>

---

## Overview

**SecureSense** is a research-oriented Python project for exploring how **lightweight authenticated encryption (AEAD)** can protect small IoT sensor messages.

It models a greenhouse-style sensor device producing temperature/humidity readings, encrypts those readings as authenticated packets, sends them to a backend API for verification/decryption, and displays the result in a dashboard.

The project is intentionally **honest and prototype-scoped**: it demonstrates the real security flow (encrypt → authenticate → validate → accept/reject), while clearly documenting what is measured, what is simulated, and what is not yet production-grade.

### Key features

- **Authenticated encrypted ingestion** — `POST /api/v1/sensor/events/encrypted` verifies Ascon-AEAD128 packets before accepting data.
- **Replay protection** — per-device sequence tracking rejects duplicate/stale packets (`409 Conflict`).
- **Tamper detection** — modified ciphertext/tag/associated data fails authentication (`400 Bad Request`).
- **Live simulation dashboard** — Streamlit UI can generate encrypted readings and send them to the real API.
- **Benchmark tooling** — reproducible local micro-benchmark script + CSV results for Ascon-AEAD128.
- **Clean architecture** — API, services, crypto adapter, domain models, simulation, and dashboard are separated.
- **Hardware-ready plan** — documented ESP32 + DHT11 path for on-device encryption.

> **Important:** This is an academic/research prototype, not production-hardened software. Laptop benchmark numbers do **not** represent ESP32 performance.

## Demo

<p align="center">
  <img src="docs/demo.gif" alt="SecureSense demo walkthrough" width="900" />
</p>

*A short visual walkthrough of the SecureSense concept, encrypted packet flow, and security guardrails.*

## Project Status

| Area | Status |
|---|---|
| FastAPI service + health endpoint | ✅ Implemented |
| Simulation telemetry endpoint (`/api/v1/sensor/events`) | ✅ Implemented |
| Encrypted ingestion endpoint (`/api/v1/sensor/events/encrypted`) | ✅ Implemented |
| Ascon-AEAD128 adapter (reference-based) | ✅ Implemented |
| Associated-data binding (version/device/sequence) | ✅ Implemented |
| Replay protection (per-device sequence, in-memory) | ✅ Implemented (prototype) |
| Streamlit dashboard (live simulation + benchmark view) | ✅ Implemented |
| Benchmark script + sample CSV runs | ✅ Included |
| Automated tests (API, crypto adapter/reference, tamper/replay cases) | ✅ Included |
| Persistent replay/state storage | ⏳ Planned |
| AES-GCM comparison benchmark | ⏳ Planned |
| ESP32 + DHT11 on-device encryption | ⏳ Planned |

## Architecture

```text
Simulation (current)
┌────────────────────┐     ┌──────────────────────────┐     ┌─────────────────────────────┐
│ Sensor simulation  │ --> │ Encrypt (Ascon-AEAD128)  │ --> │ FastAPI encrypted endpoint  │
│ temp/humidity JSON │     │ nonce + ciphertext + tag │     │ /api/v1/sensor/events/enc   │
└────────────────────┘     └──────────────────────────┘     └──────────────┬──────────────┘
                                                                            │
                                                                            v
                                                                 ┌────────────────────────┐
                                                                 │ Authenticate + decrypt │
                                                                 │ Validate payload       │
                                                                 │ Check sequence/replay  │
                                                                 └──────────┬─────────────┘
                                                                            │
                                                              ┌─────────────┴─────────────┐
                                                              v                           v
                                                       202 Accepted                 400 / 409 Rejected
                                                  (verified reading)        (auth fail / invalid / replay)

Planned hardware path
DHT11 -> ESP32 (encrypt on-device with Ascon-AEAD128) -> API verify/decrypt -> dashboard/storage
```

**Design rule:** for real end-to-end protection, encryption must happen on the device before data crosses the network.

## Repository Structure

```text
SecureSense/
├── apps/
│   ├── api/                    # FastAPI app, routes, schemas
│   └── dashboard/              # Streamlit dashboard (UI only)
├── src/securesense/
│   ├── config.py               # Environment settings
│   ├── crypto/                 # AEAD adapter + reference implementation
│   ├── domain/                 # Domain models (packet contract)
│   ├── services/               # Business logic (simulation + encrypted ingest)
│   ├── repositories/           # Persistence boundary (future)
│   └── simulation/             # Sensor reading generator
├── firmware/esp32_dht11/       # Hardware integration plan
├── docs/                       # Architecture, crypto, research plan, workflow
├── scripts/                    # Benchmark / KAT / demo packet / env check
├── results/                    # Sample benchmark CSV outputs
├── tests/                      # Pytest suite
├── .env.example                # Safe configuration template
├── pyproject.toml
├── requirements.txt
├── RUN_SECURESENSE.bat         # Windows convenience launcher
├── CONTRIBUTING.md
├── SECURITY.md
└── LICENSE
```

## Quick Start

### Prerequisites

- **Python 3.11+**
- Windows PowerShell (examples below) or macOS/Linux

### 1. Clone the repository

```powershell
git clone https://github.com/Lalmohan04/SecureSense.git
cd SecureSense
```

### 2. Create a virtual environment and install dependencies

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
Copy-Item .env.example .env
```

<details>
<summary>macOS / Linux</summary>

```bash
git clone https://github.com/Lalmohan04/SecureSense.git
cd SecureSense
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
cp .env.example .env
```
</details>

### 3. Configure the demo key

Set a **16-byte hex key** (32 hex chars) in `.env`:

```env
ASCON_KEY_HEX=00112233445566778899aabbccddeeff
```

> Use a random key for real experiments. Never commit `.env` or real keys.

### 4. Run the API

```powershell
.\.venv\Scripts\python.exe -m uvicorn apps.api.main:app --host 127.0.0.1 --port 8000 --reload
```

- API: http://127.0.0.1:8000  
- Health: http://127.0.0.1:8000/health  
- Swagger docs: http://127.0.0.1:8000/docs

### 5. Run the dashboard (new terminal)

```powershell
.\.venv\Scripts\python.exe -m streamlit run apps/dashboard/app.py --server.headless true
```

- Dashboard: http://localhost:8501

### 6. (Optional) One-click Windows launcher

```powershell
.\RUN_SECURESENSE.bat
```

This creates/uses `.venv`, installs dependencies, starts API + dashboard, and opens the dashboard.

## API

### `GET /health`
Health check.

```json
{ "status": "ok", "service": "securesense-api" }
```

### `POST /api/v1/sensor/events`
Simulation-only telemetry endpoint (development milestone). Accepts plaintext simulation payloads and **does not** provide cryptographic verification.

### `POST /api/v1/sensor/events/encrypted`
Authenticates and validates an encrypted sensor packet.

**Request body**
```json
{
  "protocol_version": 1,
  "device_id": "GREENHOUSE_01",
  "sequence": 42,
  "nonce_hex": "00112233445566778899aabbccddeeff",
  "ciphertext_hex": "a1b2c3d4...",
  "tag_hex": "00112233445566778899aabbccddeeff"
}
```

**Success (`202 Accepted`)**
```json
{
  "accepted": true,
  "device_id": "GREENHOUSE_01",
  "sequence": 42,
  "temperature_c": 27.3,
  "humidity_percent": 55.1,
  "received_at": "2026-01-01T12:00:00Z"
}
```

**Typical rejection cases**
- `400 Bad Request` — authentication failure / invalid encrypted packet / invalid decrypted payload
- `409 Conflict` — duplicate or stale sequence (replay detected)
- `503 Service Unavailable` — `ASCON_KEY_HEX` not configured

### Quick encrypted demo (script)

```powershell
.\.venv\Scripts\python.exe scripts/make_demo_packet.py
```

This prints a ready-to-post encrypted packet JSON (uses your `.env` key).

## Testing & Verification

Run the test suite:

```powershell
pytest
```

Useful checks:

```powershell
# Verify environment imports
python scripts/check_environment.py

# Run Ascon KAT/reference checks (project script)
python scripts/check_ascon_kat.py

# Run local software micro-benchmark
python scripts/benchmark_ascon.py --iterations 200
```

Benchmark CSV outputs are written to `results/` (sample runs are included in this repo).

## Security & Research Integrity

- **AEAD-first:** packets are only accepted after successful authentication and payload validation.
- **Associated data binding:** protocol version, device ID, and sequence are bound to the authenticated packet.
- **Replay protection:** duplicate/stale sequence numbers are rejected per device (in-memory prototype state).
- **No secret leakage:** no keys in source; `.env` is ignored; logs avoid sensitive packet contents.
- **No fake claims:** benchmark results are local Python measurements only; they are not ESP32/energy/RAM proof.
- **Standards caution:** use a vetted NIST SP 800-232 Ascon-AEAD128 implementation and verify official test vectors before making compliance claims.

See:
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CRYPTO_IMPLEMENTATION.md](docs/CRYPTO_IMPLEMENTATION.md)
- [docs/RESEARCH_PLAN.md](docs/RESEARCH_PLAN.md)
- [docs/PROJECT_RULES.md](docs/PROJECT_RULES.md)
- [SECURITY.md](SECURITY.md)

## Roadmap

- [ ] Persist replay/state and accepted events (repository/storage layer)
- [ ] Add AES-GCM comparison implementation + benchmark report
- [ ] Expand negative tests (replay window, malformed metadata, nonce misuse guards)
- [ ] Add reproducible benchmark report generation (tables/plots)
- [ ] Implement ESP32 + DHT11 firmware sender (on-device encryption)
- [ ] Define versioned wire format for device-to-API interoperability

## Tech Stack

- **Language:** Python 3.11+
- **Backend:** FastAPI, Uvicorn, Pydantic / pydantic-settings
- **Dashboard:** Streamlit
- **Crypto:** Ascon-AEAD128 adapter (reference implementation in project)
- **Tooling:** Pytest, Ruff

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).

## Acknowledgements

- NIST Lightweight Cryptography project and the Ascon family (NIST SP 800-232).
- FastAPI, Streamlit, and the Python open-source ecosystem.

---

<div align="center">
<sub>Built as a learning & research prototype — practical, modular, and transparent about security limits.</sub>
</div>
