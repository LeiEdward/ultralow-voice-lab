# Security Policy

UltraLow Voice focuses on end-to-end encrypted, zero-account voice communication over constrained networks and off-grid links. We welcome responsible vulnerability reports from security researchers and engineers.

## Scope

| Component | Status | Notes |
| :--- | :--- | :--- |
| Open-Source Lab & Datasets (`main` branch: `backend/`, `frontend/`, `scripts/`, `docs/`, `datasets/`) | Supported | Web demo, 11-bit RVQ bit-packer, weak-link and RF simulators, offline emergency numbers dataset & resolvers |
| UltraLow Call iOS App & E2EE Transport Protocol | Supported (Coordinated Disclosure) | Handshake, AEAD framing, identity pinning, and client-side privacy issues |

## Reporting a Vulnerability

Do **not** open a public GitHub Issue for security vulnerabilities.

Use one of these private channels:

1. **GitHub Private Vulnerability Reporting** (preferred): Go to the **Security** tab of `LeiEdward/ultralow-voice-lab` and select **Report a vulnerability** (if enabled).
2. **Direct Email**: Send an email to `liedward0122@gmail.com` with the subject `[Security] UltraLow Voice`.

Please include:
- A clear description of the affected component, version, or commit SHA.
- Concrete reproduction steps or a minimal proof of concept.
- Potential security impact (e.g., authentication bypass, replay, key exposure, memory corruption, or metadata leak).

## Response Timeline

- **Initial acknowledgment**: Within 72 hours.
- **Triage and severity assessment**: Within 7 days.
- **Coordinated disclosure**: We ask reporters to keep details confidential until a fix is shipped or 90 days have elapsed, whichever comes first. We credit reporters in release notes if desired.

## Out of Scope

- Denial-of-service (DoS/DDoS), volumetric traffic flooding, or brute-force tests against hosted demo or relay infrastructure.
- Social engineering, phishing, or physical device theft without a cryptographic or software flaw.
- RF hardware regulatory limits modeled in software simulation (simulation does not replace certified hardware testing under NCC, FCC, or ETSI).
- Automated scanner output without a concrete, reproducible exploit path.
