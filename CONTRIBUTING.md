# Contributing to UltraLow Voice Lab

Thank you for your interest in UltraLow Voice. This guide explains what belongs in this public repository and how to submit improvements.

## Open-Core Boundaries

UltraLow Voice follows an open-core model so researchers can reproduce ultra-low-bitrate voice benchmarks while commercial mobile and hardware products remain sustainable.

| Track | Location | License / Access |
| :--- | :--- | :--- |
| **Open-Source Lab & Datasets** (`backend/`, `frontend/`, `scripts/`, `docs/`, `datasets/`) | This repository (`ultralow-voice-lab`) | MIT License (public) |
| **Commercial On-Device SDK & Mobile Apps** (`UltraLow Call`) | Private repository | Proprietary (App Store / commercial licensing) |
| **Companion Off-Grid Hardware Track** | Private partner track | Available under NDA for OEMs and hardware sponsors |

Please do **not** open Issues or Pull Requests requesting proprietary model compression recipes, commercial model weights, mobile app source code, or unreleased NDA hardware schematics. For commercial SDK evaluation or hardware partnerships, email `liedward0122@gmail.com`.

## What We Welcome Here

- Bug fixes and reproducibility improvements for the weak-network and 920 MHz FHSS lab (`backend/`, `frontend/`).
- New countries, islands, polygon refinements, and verified mountain rescue hotlines in [`datasets/offline-emergency-numbers/`](./datasets/offline-emergency-numbers/).
- Audio quality benchmarks, packet-loss traces, and browser demo usability improvements (`docs/`).
- Documentation clarifications, translations (`README.md`, `README.zh-TW.md`, `README.zh-CN.md`), and RF compliance notes.

## Pull Request Workflow

1. Fork the repository and create a focused branch from `main`.
2. Keep changes scoped to one problem or enhancement.
3. Verify your changes locally:
   - **Backend**: Run the Python lab via `./start.sh` and confirm API endpoints and test flows work cleanly.
   - **Offline Emergency Dataset**: Run `python3 -m unittest discover -s datasets/offline-emergency-numbers -v` and verify all polygon & lookup tests pass.
   - **Frontend / Docs**: Confirm the browser audio demo loads without console errors.
4. Never commit API keys, private credentials, server IPs, or third-party datasets without compatible attribution.
5. Respect MIT licensing and third-party notices listed in [`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md).
6. Open a Pull Request describing the problem, your change, and how you verified it.

## Reporting Bugs & Security Issues

- For normal bugs or benchmark questions in the open-source lab, open a GitHub Issue with reproduction steps and your OS/Python version.
- For security vulnerabilities, follow [`SECURITY.md`](./SECURITY.md) instead of opening a public Issue.
