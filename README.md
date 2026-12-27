# The Daily Clamour 🗞️

**"Often Wrong, Never in Doubt!"**

This is the source code for **The Daily Clamour**, a digital newspaper printed daily for the curious and the weary.

🌐 **Live Site:** [dailyclamour.com](https://dailyclamour.com)

---

## 🏛️ The Mission

Established in 2025, *The Daily Clamour* is an experiment in "Anti-Feed" technology. We believe news should be finite, curated, and beautiful.

We scan thousands of stories every morning so you don't have to. We print the best 80, and then we stop. No infinite scroll. No refreshing. Just the news.

---

## ⚙️ Engineering

This repository contains the **Product Configuration** and **Theme** for the newspaper. It consumes the core logic from the **Fishwrap Engine**.

### Technical Stack
*   **Engine:** [Fishwrap](https://github.com/maxspevack/fishwrap), pinned via repo-root `Dockerfile`, tracked by Dependabot.
*   **Theme:** "The Ledger" (Vintage Cream & Ink).
*   **Build:** `Makefile` invoking the pinned fishwrap OCI image.
*   **Schedule:** GitHub Actions workflow on a daily cron.
*   **Hosting:** GitHub Pages, deploy via `actions/deploy-pages`.

### Automation
The publication runs on a strict schedule to ensure scarcity and quality.
*   **The Dawn Edition:** The presses roll exactly once per day, overnight Pacific, for a paper that is waiting at about **6:00 AM**. GitHub picks the exact hour ([`OPERATIONS.md`](OPERATIONS.md) §1).

---

## 📚 Documentation

*   [**Operations Manual:**](OPERATIONS.md) Daily operation, bumping fishwrap, manual refresh, troubleshooting.
*   [**Version Policy:**](docs/VERSION_POLICY.md) Exact-pin policy, Dependabot procedure, manual override.
*   [**Brand Bible:**](BRAND.md) The visual identity of Scoop the Pearl.

---

## 📂 Repository Structure

*   **`config.py`**: The Editorial Board. Defines sources (`FEEDS`), sections (`SECTIONS`), and scoring rules (`SCORING_PROFILES`).
*   **`themes/vintage/`**: The visual presentation (Jinja2 templates + CSS).
*   **`data/`**: Local state (Newsroom DB, Run Sheet). *Not committed.*
*   **`output/`**: Generated artifacts (HTML/PDF). *Not committed.*

---

## ⚖️ License

Apache License 2.0. See [`LICENSE`](LICENSE).
