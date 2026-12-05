
import json
import random
import secrets
import sys
from datetime import datetime

# Make the project's src package available to Streamlit.


from securesense.config import get_settings
from securesense.crypto.ascon_adapter import AsconAead128Backend
from securesense.services.encrypted_sensor_service import (
    EncryptedSensorService,
)

import os
from pathlib import Path

import httpx
import pandas as pd
import streamlit as st

API_URL = os.getenv(
    "DASHBOARD_API_URL",
    "http://127.0.0.1:8000",
).rstrip("/")

ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = ROOT / "results"

st.set_page_config(
    page_title="SecureSense | IoT Security Lab",
    page_icon="🔐",
    layout="wide",
)

st.title("🔐 SecureSense")
st.caption(
    "Ascon-AEAD128 lightweight cryptography evaluation "
    "for resource-constrained IoT systems"
)

st.info(
    "Demonstration mode: sensor packets are generated in software. "
    "No physical ESP32 or DHT11 is currently connected."
)

# -------------------- API STATUS --------------------

api_online = False
api_status = "Unreachable"

try:
    response = httpx.get(f"{API_URL}/health", timeout=3.0)
    response.raise_for_status()
    api_status = response.json().get("status", "unknown")
    api_online = True
except (httpx.HTTPError, ValueError):
    pass

# -------------------- BENCHMARK DATA --------------------

@st.cache_data
def load_benchmarks():
    frames = []

    if not RESULTS_DIR.exists():
        return pd.DataFrame()

    files = sorted(RESULTS_DIR.glob("ascon_benchmark*.csv"))

    for file in files:
        try:
            frame = pd.read_csv(file)
            required = {
                "payload_bytes",
                "encryption_mean_ms",
                "decryption_mean_ms",
                "encryption_throughput_bytes_s",
                "decryption_throughput_bytes_s",
            }
            if required.issubset(frame.columns):
                frame["run"] = file.stem
                frames.append(frame)
        except (OSError, pd.errors.ParserError):
            continue

    if not frames:
        return pd.DataFrame()

    return pd.concat(frames, ignore_index=True)


benchmark_data = load_benchmarks()

# Prefer the three specifically repeated runs for the overview.
repeated_names = {
    "ascon_benchmark_run1",
    "ascon_benchmark_run2",
    "ascon_benchmark_run3",
}

if not benchmark_data.empty:
    repeated_data = benchmark_data[
        benchmark_data["run"].isin(repeated_names)
    ]
    if not repeated_data.empty:
        display_data = repeated_data
    else:
        display_data = benchmark_data
else:
    display_data = pd.DataFrame()

# -------------------- OVERVIEW --------------------

st.subheader("System overview")

m1, m2, m3, m4 = st.columns(4)

m1.metric(
    "API status",
    "Online" if api_online else "Offline",
)
m2.metric("Cryptographic algorithm", "Ascon-AEAD128")
m3.metric(
    "Benchmark payload sizes",
    str(display_data["payload_bytes"].nunique())
    if not display_data.empty
    else "No data",
)
m4.metric("Device mode", "Simulation")

if api_online:
    st.success(f"FastAPI is reachable: {api_status}")
else:
    st.error(
        "FastAPI is unreachable. Start it in a terminal with: "
        "uvicorn apps.api.main:app --reload"
    )

overview_tab, live_tab, performance_tab, architecture_tab, guide_tab = st.tabs(
    [
        "Overview",
        "Live Simulation",
        "Performance",
        "Architecture & Flow",
        "Demo Guide",
    ]
)


# -------------------- LIVE SENSOR SIMULATION --------------------

if "live_running" not in st.session_state:
    st.session_state.live_running = False

if "live_sequence" not in st.session_state:
    st.session_state.live_sequence = 0

if "live_history" not in st.session_state:
    st.session_state.live_history = []

if "live_last_result" not in st.session_state:
    st.session_state.live_last_result = "Waiting to start"

if "live_last_error" not in st.session_state:
    st.session_state.live_last_error = ""

DEVICE_ID = "GREENHOUSE_01"


def send_simulated_reading():
    """Encrypt one simulated reading and send it to the real API."""
    settings = get_settings()

    if not settings.crypto_key_hex:
        raise RuntimeError(
            "ASCON_KEY_HEX is missing. Configure the project .env file."
        )

    key = bytes.fromhex(settings.crypto_key_hex)

    if len(key) != 16:
        raise RuntimeError("ASCON_KEY_HEX must encode 16 bytes.")

    sequence = st.session_state.live_sequence + 1

    # Simulated greenhouse environmental conditions.
    temperature = round(random.uniform(22.0, 32.0), 2)
    humidity = round(random.uniform(40.0, 75.0), 2)

    plaintext = json.dumps(
        {
            "temperature_c": temperature,
            "humidity_percent": humidity,
        },
        separators=(",", ":"),
    ).encode("utf-8")

    nonce = secrets.token_bytes(16)

    associated_data = EncryptedSensorService.associated_data(
        1, DEVICE_ID, sequence
    )

    ciphertext, tag = AsconAead128Backend().encrypt(
        key, nonce, plaintext, associated_data
    )

    packet = {
        "protocol_version": 1,
        "device_id": DEVICE_ID,
        "sequence": sequence,
        "nonce_hex": nonce.hex(),
        "ciphertext_hex": ciphertext.hex(),
        "tag_hex": tag.hex(),
    }

    # Reserve the sequence number locally so every transmission uses a
    # different sequence, even if a request fails.
    st.session_state.live_sequence = sequence

    response = httpx.post(
    f"{API_URL}/api/v1/sensor/events/encrypted",
    json=packet,
    headers={"X-SecureSense-Source": "live_simulator"},
    timeout=5.0,

    )

    try:
        body = response.json()
    except ValueError:
        body = {"detail": response.text}

    event = {
        "time": datetime.now().strftime("%H:%M:%S"),
        "device_id": DEVICE_ID,
        "sequence": sequence,
        "temperature_c": temperature,
        "humidity_percent": humidity,
        "http_status": response.status_code,
        "result": (
            "Accepted" if response.status_code == 202
            else "Rejected"
        ),
        "detail": body.get("detail", ""),
    }

    st.session_state.live_history.append(event)
    st.session_state.live_history = st.session_state.live_history[-100:]
    st.session_state.live_last_result = (
        f"HTTP {response.status_code}: {event['result']}"
    )
    st.session_state.live_last_error = ""

    return event


@st.fragment(run_every="2s")
def live_sensor_panel():
    st.subheader("Live greenhouse sensor simulation")

    st.caption(
        "A new simulated reading is encrypted and sent to FastAPI "
        "every two seconds while the simulation is running."
    )

    start_col, stop_col, state_col = st.columns([1, 1, 2])

    with start_col:
        if st.button(
            "▶ Start simulation",
            disabled=st.session_state.live_running,
            key="live_start",
        ):
            st.session_state.live_running = True
            st.rerun()

    with stop_col:
        if st.button(
            "⏹ Stop simulation",
            disabled=not st.session_state.live_running,
            key="live_stop",
        ):
            st.session_state.live_running = False
            st.rerun()

    with state_col:
        if st.session_state.live_running:
            st.success("Simulation running")
        else:
            st.info("Simulation stopped")

    # Generate and transmit only while explicitly running.
    if st.session_state.live_running:
        try:
            event = send_simulated_reading()

            if event["http_status"] == 202:
                st.session_state.live_last_result = (
                    f"HTTP 202 — Reading {event['sequence']} accepted"
                )
            else:
                st.session_state.live_last_result = (
                    f"HTTP {event['http_status']} — "
                    f"{event['detail'] or 'Packet rejected'}"
                )

        except (
            httpx.HTTPError,
            RuntimeError,
            ValueError,
        ) as exc:
            st.session_state.live_last_error = str(exc)
            st.session_state.live_last_result = "Transmission failed"

    if st.session_state.live_last_error:
        st.error(st.session_state.live_last_error)
    else:
        st.write(f"Latest transmission: {st.session_state.live_last_result}")

    history = st.session_state.live_history

    if history:
        latest = history[-1]

        metric1, metric2, metric3 = st.columns(3)

        metric1.metric(
            "Temperature",
            f"{latest['temperature_c']:.2f} °C",
        )
        metric2.metric(
            "Humidity",
            f"{latest['humidity_percent']:.2f} %",
        )
        metric3.metric(
            "Last HTTP status",
            str(latest["http_status"]),
        )

        df = pd.DataFrame(history)

        st.markdown("#### Sensor readings over time")
        st.line_chart(
            df.set_index("time")[
                ["temperature_c", "humidity_percent"]
            ]
        )

        st.markdown("#### Recent packet transmissions")
        st.dataframe(
            df.iloc[::-1],
            use_container_width=True,
            hide_index=True,
        )

        if st.button("Clear displayed history", key="clear_live_history"):
            st.session_state.live_history = []
            st.rerun()
    else:
        st.info("Start the simulation to generate the first sensor reading.")


with live_tab:
    live_sensor_panel()


with overview_tab:
    st.subheader("What SecureSense demonstrates")

    a, b, c = st.columns(3)

    with a:
        st.markdown("### 🔒 Confidentiality")
        st.write(
            "Sensor payloads are encrypted using the "
            "Ascon-AEAD128 backend before transmission."
        )

    with b:
        st.markdown("### 🛡️ Integrity")
        st.write(
            "Authenticated encryption detects modified ciphertext "
            "or invalid authentication tags."
        )

    with c:
        st.markdown("### 🔁 Replay protection")
        st.write(
            "The API tracks per-device sequence numbers and rejects "
            "duplicate or stale packets."
        )

    st.warning(
        "These are implemented and manually tested API behaviours. "
        "This overview does not count live security events."
    )

    st.subheader("Benchmark files detected")

    if benchmark_data.empty:
        st.info(
            "No valid benchmark CSV files were found in the results folder. "
            "Run scripts/benchmark_ascon.py to generate results."
        )
    else:
        st.write(
            f"Loaded {len(benchmark_data)} measurement rows "
            f"from {benchmark_data['run'].nunique()} CSV run files."
        )
        st.dataframe(
            benchmark_data[
                ["run", "payload_bytes", "encryption_mean_ms",
                 "decryption_mean_ms"]
            ],
            use_container_width=True,
            hide_index=True,
        )

with performance_tab:
    st.subheader("Ascon-AEAD128 software benchmark")

    st.caption(
        "Measurements from the local Python implementation. "
        "These are not native ESP32 performance measurements."
    )

    if display_data.empty:
        st.warning(
            "No benchmark results are available. Generate CSV files "
            "with scripts/benchmark_ascon.py."
        )
    else:
        # Average the three repeated runs for each payload size.
        summary = (
            display_data.groupby("payload_bytes", as_index=False)
            .agg(
                encryption_mean_ms=("encryption_mean_ms", "mean"),
                decryption_mean_ms=("decryption_mean_ms", "mean"),
                encryption_throughput_bytes_s=(
                    "encryption_throughput_bytes_s", "mean"
                ),
                decryption_throughput_bytes_s=(
                    "decryption_throughput_bytes_s", "mean"
                ),
                encryption_run_stddev_ms=("encryption_mean_ms", "std"),
                decryption_run_stddev_ms=("decryption_mean_ms", "std"),
            )
            .fillna(0)
        )

        st.markdown("#### Mean latency by payload size")

        latency_chart = summary.set_index("payload_bytes")[
            ["encryption_mean_ms", "decryption_mean_ms"]
        ]
        st.line_chart(latency_chart)

        st.markdown("#### Throughput by payload size")

        throughput_chart = summary.set_index("payload_bytes")[
            [
                "encryption_throughput_bytes_s",
                "decryption_throughput_bytes_s",
            ]
        ]
        st.line_chart(throughput_chart)

        st.markdown("#### Repeated-run summary")

        st.dataframe(
            summary.round(4),
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "Download displayed benchmark summary",
            data=summary.to_csv(index=False),
            file_name="securesense_benchmark_summary.csv",
            mime="text/csv",
        )

        st.caption(
            "Run-to-run standard deviation describes variability between "
            "the available CSV runs, not variation within every operation."
        )

with architecture_tab:
    st.subheader("System architecture")

    st.code(
        """
Sensor simulator
      |
      v
JSON sensor payload
      |
      v
Ascon-AEAD128 encryption
      |
      v
Ciphertext + nonce + tag + metadata
      |
      v
FastAPI encrypted endpoint
      |
      v
Authenticate and decrypt
      |
      v
Validate sensor payload
      |
      v
Check per-device sequence
      |
      v
Accept reading or reject packet
        """.strip(),
        language="text",
    )

    st.markdown("#### Packet processing flow")

    st.code(
        """
START
  |
Generate sensor reading
  |
Encrypt payload and authenticate metadata
  |
Submit encrypted packet
  |
Authentication successful?
  | No -> HTTP 400
  |
 Yes
  |
Sensor payload valid?
  | No -> Reject
  |
 Yes
  |
Sequence number fresh?
  | No -> HTTP 409
  |
 Yes
  |
HTTP 202 Accepted
  |
Display verified result
        """.strip(),
        language="text",
    )

    st.info(
        "The API replay state is currently in memory. Restarting the API "
        "resets it. Persistent storage and distributed replay protection "
        "are outside the current prototype."
    )

with guide_tab:
    st.subheader("Guide demonstration checklist")

    st.markdown(
        """
        1. Show the API health status.
        2. Generate an encrypted packet with `python scripts/make_demo_packet.py`.
        3. Submit it to `POST /api/v1/sensor/events/encrypted`.
        4. Show HTTP 202 for a valid packet.
        5. Resubmit the exact packet and show HTTP 409.
        6. Modify ciphertext and show HTTP 400.
        7. Open the Performance tab and explain the measured results.
        """
    )

    st.markdown(
        f"[Open FastAPI Swagger documentation]({API_URL}/docs)"
    )

st.divider()
st.caption(
    "SecureSense research prototype | Software simulation | "
    "No physical sensor connected"
)
