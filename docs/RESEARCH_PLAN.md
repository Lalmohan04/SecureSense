# Research plan

Question: How do Ascon-AEAD128 and AES-GCM compare in latency, memory use, packet overhead and tamper rejection for small simulated IoT sensor messages in a Python environment?

Independent variables: algorithm/implementation, payload size (16 B, 64 B, 256 B, 1 KiB, 4 KiB), operation, repeated trial.

Measures: median latency and variability, throughput for larger payloads, peak process memory (with limitations documented), encoded packet overhead, rejection of invalid messages.

Controls: same machine/environment, same payload bytes, warm-up runs, multiple repetitions, exact package versions. Document differences between Python and native implementations.

Limitations: laptop results do not establish ESP32 runtime, energy use, RAM footprint, or deployment security.
