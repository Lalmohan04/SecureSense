# Antigravity workflow based on the supplied guide

The supplied PDF's page 5 recommends a plan -> build -> review workflow:
1. Get Shit Done (GSD): split the goal into phases and tasks.
2. Ralph Loop: iterate over small explicit tasks with a sensible iteration limit.
3. CodeRabbit: review diffs for bugs, security concerns and quality.

Use current official instructions before installing tools. Do not run an autonomous loop against the entire project at once.

Phases:
- 0: scaffold and health check
- 1: select and verify SP 800-232 Ascon implementation
- 2: simulator -> encryption -> API -> authenticated decryption
- 3: tamper and replay tests
- 4: benchmark harness and dashboard
- 5: ESP32/DHT11 sender integration
- 6: report and security review

For each phase: plan -> implement one task -> run tests -> review diff -> document result.
