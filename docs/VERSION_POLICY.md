# Daily Clamour Version Policy

Daily Clamour pins to **exact tags** of the fishwrap OCI image. Bumps arrive as Dependabot pull requests. Nothing runs on the pull request; the test of a bump is a refresh dispatched on `main` after the merge ([`OPERATIONS.md`](../OPERATIONS.md) §2).

## The Pin Lives in One Place

The repo-root [`Dockerfile`](../Dockerfile) contains a single `FROM` line:

```
FROM ghcr.io/maxspevack/fishwrap:X.Y.Z
```

The `Makefile` and `.github/workflows/refresh.yml` both read this `FROM` line at build/run time. There is no other place the version appears in this repository. To bump fishwrap, merge a Dependabot PR that changes one line in this file.

## How a Bump Happens

1. Fishwrap publishes a new release (e.g., `2.0.0` → `2.0.1`).
2. Within the next ~7 days (per [`dependabot.yml`](../.github/dependabot.yml)'s weekly cadence), Dependabot opens a PR titled roughly *"Bump ghcr.io/maxspevack/fishwrap from 2.0.0 to 2.0.1"*. The PR changes one line in `Dockerfile`.
3. A human reads the release notes and merges. `refresh.yml` does not run on pull requests.
4. A refresh dispatched on `main` is the test: pull the new image, validate-config, the four build stages, publish_about.py, size gate, structural test, then deploy. A failure before the deploy leaves the current edition live; fix forward or revert the pin.

The PR is **not** auto-merged. Every bump gets a human review.

## Why Dependabot, Not Renovate

Both Dependabot and Renovate can track Docker image pins. Dependabot was chosen for:

- **GitHub-native.** No third-party app, no separate auth surface, no extra vendor in the supply chain.
- **Sufficient for one image dependency.** Renovate's strength is fine-grained policy across hundreds of deps; DC has one.
- **Less to configure, less to break.** `dependabot.yml` is 5 lines.

If DC ever grows to need patterns Dependabot doesn't support (auto-merge of certain dependency classes, custom regex managers, multi-line version constraints), revisit. For one image, Dependabot is sufficient.

## Manual Override Path

To bump fishwrap to a specific version without waiting for Dependabot:

1. Edit `Dockerfile`: change the tag in the `FROM` line.
2. Locally: `make validate-config && make build` to confirm the new image works against the current config.
3. Commit and push.
4. The next scheduled refresh (or `workflow_dispatch`) uses the new tag.

Same end state as a Dependabot PR; you've just done the bot's work.

## Why Exact Tags, Not Floating Minors

Floating tags (`2.0`) republish on every patch release. That breaks the property that *the same git SHA produces the same deployed image*.

Exact pinning means:

- Yesterday's deploy and today's deploy of the same SHA produce identical output.
- Bumps are visible in `git log`, not silent reruns.
- Rollback is `git revert` on the bump PR.

The cost is bump cadence — patches don't auto-adopt; you adopt them by merging Dependabot PRs. Worth it for the reproducibility.

See also: [fishwrap IMAGE_CONTRACT.md §6](https://github.com/maxspevack/fishwrap/blob/main/docs/IMAGE_CONTRACT.md) (Pinning Recommendation), which advocates the same policy from the upstream side.
