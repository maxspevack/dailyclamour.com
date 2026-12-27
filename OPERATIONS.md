# Daily Clamour Operations Manual

This is the operator-facing manual for running [dailyclamour.com](https://dailyclamour.com). The site is built daily by a GitHub Actions workflow that runs the [fishwrap](https://github.com/maxspevack/fishwrap) engine against this repository's `config.py`. You should not need to read fishwrap source code at any point — fishwrap is consumed as a pinned OCI image, contracts documented in [its IMAGE_CONTRACT.md](https://github.com/maxspevack/fishwrap/blob/main/docs/IMAGE_CONTRACT.md).

If you're new to the project, read this whole document once. Each subsequent operational task — bumping the engine, debugging a failed run — is a few minutes from the relevant section below.

---

## 1. Daily Operation

Once a day GitHub Actions runs [`.github/workflows/refresh.yml`](.github/workflows/refresh.yml). The cron slot is **02:07 UTC**, 18:07 Pacific the evening before in winter. GitHub starts a scheduled run hours after its slot (5.5 to 12.8 hours over the three weeks to 2026-12-01), so the slot is set for the build to start between midnight and 06:00 Pacific; the aim is a fresh paper at about 06:00. `scripts/cron_fit.py` in fishwrap re-fits the slot from the run history. The workflow:

1. Checks out this repository.
2. Reads `Dockerfile`'s `FROM` line to discover the pinned fishwrap image (single source of truth — see [`docs/VERSION_POLICY.md`](docs/VERSION_POLICY.md)).
3. Pulls the pinned image from GHCR.
4. Runs `make validate-config` — fast schema check on `config.py` (catches typos in ~100 ms instead of failing 4 minutes into a fetch).
5. Runs `make build` — the pinned image's fetcher, editor, enhancer and printer, one container each (an enhancer crash is logged, not fatal), then `publish_about.py` for the about page, then a copy of theme static assets into `output/static/`.
6. Gates the deploy on `output/index.html` being at least 10 KB (catches the all-feeds-404'd-in-bulk failure mode).
7. Adds the `CNAME` file for the custom domain.
8. Uploads `output/` as a Pages artifact. A second job, `deploy`, publishes it via `actions/deploy-pages`. A third, `keepalive`, re-enables the workflow on every run (§4).

If any step fails, the deploy is skipped and the previous successful deploy continues to serve. GitHub emails the workflow owner on failure (no custom alerting needed).

The schedule contract — once-per-day, no infinite refresh — is intentional. See `README.md` ("scarcity and quality").

---

## 2. Bumping the Fishwrap Engine

Bumps come as Dependabot pull requests. Full policy lives in [`docs/VERSION_POLICY.md`](docs/VERSION_POLICY.md); the operator-side procedure is:

1. Wait for Dependabot to open a PR (within ~7 days of a fishwrap release). The PR changes one line in `Dockerfile`.
2. Nothing runs on the PR. `refresh.yml` triggers only on its schedule and on dispatch, and the PR's branch may not deploy to Pages. The test of a bump is a refresh on `main`.
3. Read the [`RELEASE_NOTES.md`](https://github.com/maxspevack/fishwrap/blob/main/docs/RELEASE_NOTES.md) entry for every version after the current pin, through the candidate. The notes do not name every break: 2.0.1's "Externalize basic-theme CSS (#22)" removed the `css_block` template variable this theme inlined its stylesheet through. On 2026-11-28 the 2.0.0 to 2.0.2 bump built an unstyled paper; the structural test stopped the deploy.
4. Merge the PR, then dispatch a refresh: `gh workflow run refresh.yml --ref main`. Config validation, the build, the size gate and the structural test all run before the deploy, so a bump that fails any of the four leaves the current edition live.
5. If it fails, fix the config or theme and dispatch again, or revert the one-line pin.

**Auto-merge is intentionally not configured.** Every bump is reviewed by a human.

### Major bumps

A minor or patch bump usually needs no change here, though 2.0.1 did (step 3). For major bumps (e.g. `2.x.x` → `3.0.0`), fishwrap may have changed config keys or output formats — read the candidate version's [`RELEASE_NOTES.md`](https://github.com/maxspevack/fishwrap/blob/main/docs/RELEASE_NOTES.md) entry for migration steps before merging. You may need to land config changes in a preceding PR.

### Manual override (no Dependabot wait)

To bump fishwrap to a specific version without waiting for Dependabot:

```bash
# Edit Dockerfile, change the tag in the FROM line.
make validate-config && make build   # local sanity check
git add Dockerfile
git commit -m "Bump fishwrap to X.Y.Z"
git push origin main
```

Same end state as a Dependabot PR.

---

## 3. Manual Refresh

To trigger a refresh outside the cron window (e.g., after a `config.py` or theme change you want live before tomorrow):

```bash
gh workflow run refresh.yml --repo maxspevack/dailyclamour.com
```

Watch progress with:

```bash
gh run list --repo maxspevack/dailyclamour.com --workflow=refresh.yml --limit 3
gh run watch <RUN_ID> --repo maxspevack/dailyclamour.com --exit-status
```

Common reasons to manual-trigger:

- Just merged a `config.py` change and want it live before tomorrow's cron.
- Just merged a Dependabot bump and want to verify it deploys cleanly.

A run takes about 3 minutes wall-clock. GitHub stops the build job at 20 minutes (`timeout-minutes` in `refresh.yml`); a build that gets there is stuck, and the edition already published stays up.

---

## 4. Keeping the Schedule Alive

GitHub disables the scheduled workflows of a public repository after 60 days without repository activity ([GitHub's note](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows)). This repository can go longer than that without a commit, so `refresh.yml` has a `keepalive` job that re-enables the workflow through the API on every run. GitHub does not document whether that call counts as activity; other long-idle public repositories rely on it. It is its own job, so a failed build does not skip it.

If the paper stops updating and no run has failed, check the workflow's state:

```bash
gh workflow list --all --repo maxspevack/dailyclamour.com
```

If `refresh` is not `active`, turn it back on and publish at once with a manual refresh (§3):

```bash
gh workflow enable refresh.yml --repo maxspevack/dailyclamour.com
```

---

## 5. Local Development

The only host requirement is a working OCI runtime: `docker` (preferred — what GH Actions provides) or `podman` (Fedora default). No Python venv, no `pip install`, no fishwrap source clone.

```bash
# First time only:
make install-stable          # podman/docker pull <pinned-image>

# Daily dev loop:
make validate-config         # schema-check config.py (~100 ms)
make build                   # full pipeline (~3 min on a typical home connection)
xdg-open output/index.html   # 'open' on macOS
```

The `Makefile` auto-detects `docker` (preferred) or `podman` (fallback) via `command -v`. On Fedora and other SELinux-enabled hosts, the `:z` label on the `/cfg` bind mount handles relabeling automatically — no operator action required. On non-SELinux hosts, the `:z` is a no-op.

### Testing against an unreleased fishwrap

If you have a local checkout of the fishwrap repo and want to test DC against an unreleased version:

```bash
# In the fishwrap repo, build a local image:
docker build -t fishwrap:dev /path/to/fishwrap

# In this repo, override:
FISHWRAP_IMAGE=fishwrap:dev make build
```

`FISHWRAP_IMAGE` is the env var the Makefile reads when set in the environment. This replaces the old `make install-yolo` pattern.

### Cleanup

```bash
make clean        # removes output/ artifacts; preserves data/ engine state
```

To wipe the engine's accumulated state (newsroom DB, articles cache, run sheet history):

```bash
rm -f data/*.json data/*.db data/transparency_fragment.html
```

Useful when bumping fishwrap across a major version with schema changes, or when intentionally forcing a "first-time" build.

---

## 6. Troubleshooting

When something fails, read these in order:

| Symptom | First place to look |
|---|---|
| Workflow fails at "Validate config" | Logs show the offending key. Fix `config.py`, push, retry. |
| Workflow fails at "Pull pinned fishwrap image" | The `FROM` tag in `Dockerfile` may not exist on GHCR. Browse [the package page](https://github.com/maxspevack/fishwrap/pkgs/container/fishwrap) to see published tags. |
| Workflow fails at "Output size gate" | Build succeeded but produced near-empty output. Usually feeds 404'd in bulk. Check the build step's logs for fetcher error counts. |
| Workflow fails at "Deploy to GitHub Pages" | Pages source may have flipped out of "GitHub Actions" mode. Verify with `gh api repos/maxspevack/dailyclamour.com/pages --jq .build_type` (should be `workflow`). If `legacy`, fix with `gh api -X PUT repos/maxspevack/dailyclamour.com/pages -f build_type=workflow`. |
| Live site shows stale content but workflow ran green | GitHub's edge cache holds for ~10 min. Wait, or bypass: `curl -s "https://dailyclamour.com/?$(date +%s)"`. |
| The paper stopped updating and no run failed | GitHub may have disabled the schedule. See §4. |
| Build log shows `fishwrap.enhancer exited 134` as a warning | The scraper's native code crashed. The edition is complete: nothing prints scraped text, and the `Makefile` runs the printer anyway. No action. |
| Local `make build` fails with "Permission denied" reading `/cfg` | SELinux + bind-mount issue. Confirm Makefile has `:z` on the volume mount. On non-SELinux hosts, this is a no-op. |
| Local `make build` says "config file not found: /cfg/config.py" | Same SELinux issue (above) — the bind mount succeeded but the container can't read the directory contents. |

The fishwrap engine logs to stderr inside the container; those logs surface in the workflow's "Build edition" step output. The `Makefile` runs the fetcher, editor, enhancer and printer as four containers. A non-zero exit from the fetcher, editor or printer fails the workflow; the enhancer's does not.

If a problem appears to be in the fishwrap engine itself (rather than DC's config or theme), file an issue at [maxspevack/fishwrap](https://github.com/maxspevack/fishwrap/issues) with:
- Exact image tag (the `FROM` line of `Dockerfile`).
- The relevant section of the workflow log.
- Minimal `config.py` snippet that reproduces.

---

## 7. Feeds

The Vanilla, fishwrap's demo at [fishwrap.org/demo/vanilla](https://fishwrap.org/demo/vanilla/), is this paper's dev edition. It builds fishwrap's `main` branch every day; the Clamour builds a released image. The two carry the same feed list and the same source-to-section routing, so what a feed does there predicts what it does here, and a change is tried there before it reaches this paper.

1. Change `[feeds]` or `[source_sections]` in fishwrap's `demo/masthead.toml` first.
2. Make the same change to `FEEDS` and `SOURCE_SECTIONS` in `config.py`.
3. Run `make feeds-check` once the fishwrap change is on `main`; before that, add `MASTHEAD=../fishwrap/demo/masthead.toml`. It prints every difference and exits 1 if there is one.

The Vanilla's feeds page counts the consecutive editions each feed delivered nothing, which fishwrap 2.0, the engine this paper pins, does not report. Fishwrap's `demo/README.md` has the rule for when a quiet feed is removed.

What differs: the engine version, the theme, and this paper's scoring rules and editorial policies (`MIN_SECTION_SCORES`, `SCORING_PROFILES`, `EDITORIAL_POLICIES`, `VISUAL_THRESHOLDS` in `config.py`).

---

## Cross-References

- [`docs/VERSION_POLICY.md`](docs/VERSION_POLICY.md) — exact-pin reasoning, Dependabot procedure, manual override.
- [`BRAND.md`](BRAND.md) — visual identity ("Scoop the Pearl").
- [Fishwrap IMAGE_CONTRACT.md](https://github.com/maxspevack/fishwrap/blob/main/docs/IMAGE_CONTRACT.md) — the upstream consumer contract DC depends on.
- [Fishwrap RELEASE_NOTES.md](https://github.com/maxspevack/fishwrap/blob/main/docs/RELEASE_NOTES.md) — what's in each fishwrap version.
