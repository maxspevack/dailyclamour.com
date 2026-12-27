# Daily Clamour Makefile (image-based build)
#
# Pulls a pinned fishwrap OCI image and invokes its documented entrypoints.
# See OPERATIONS.md for the operator workflow, fishwrap docs/IMAGE_CONTRACT.md
# for the consumer contract, docs/VERSION_POLICY.md for the version policy.

.PHONY: install-stable validate-config runtime-check size-check structural-test feeds-check build force-refresh clean distclean help

SHELL := /bin/bash

# --- Image Pin ---
# Single source of truth lives in the repo-root Dockerfile, which Dependabot
# tracks weekly (see docs/VERSION_POLICY.md). Both this Makefile and
# .github/workflows/refresh.yml read the FROM line at build/run time.
# Override for one-off testing against a locally-built image:
#   FISHWRAP_IMAGE=fishwrap:dev make build
FISHWRAP_IMAGE ?= $(shell awk '/^FROM/ {print $$2; exit}' Dockerfile)

# --- Build Metadata ---
DC_VERSION := $(shell date +%Y.%m.%d)-$(shell git rev-parse --short HEAD)

# --- Paths ---
PROJECT_ROOT := $(CURDIR)
OUTPUT_DIR   := $(PROJECT_ROOT)/output
CONFIG_FILE  := $(PROJECT_ROOT)/config.py

ARTIFACT_HTML   := $(OUTPUT_DIR)/index.html
ARTIFACT_ABOUT  := $(OUTPUT_DIR)/about.html
ARTIFACT_STATIC := $(OUTPUT_DIR)/static/.synced
THEME_FILES     := $(shell find themes/vintage -type f)
THEME_STATIC    := $(shell find themes/vintage/static -type f)

# Smallest plausible size for a healthy index.html. Mirrors the gate in
# .github/workflows/refresh.yml so local builds catch the same failure mode
# (build exited 0 but produced near-empty output, e.g. all feeds 404'd).
SIZE_GATE_BYTES := 10240

# --- Container runtime ---
# Auto-detect docker (preferred — what GH Actions provides) or podman
# (Fedora default). Override with CONTAINER_RUNTIME=docker make build
# if you need to force one explicitly.
CONTAINER_RUNTIME ?= $(shell command -v docker 2>/dev/null || command -v podman 2>/dev/null)

# Rootless podman remaps user namespaces by default; --userns=keep-id
# preserves host UID inside the container so bind-mounted writes work.
# Docker doesn't have or need this flag.
ifneq (,$(findstring podman,$(CONTAINER_RUNTIME)))
    USERNS_FLAG := --userns=keep-id
else
    USERNS_FLAG :=
endif

# UID parity with host avoids permission errors on bind-mounted writes.
# -w /cfg ensures publish_about.py's relative paths (themes/, output/)
# resolve under /cfg → host's $(PROJECT_ROOT). Single /cfg mount: DC's
# config.py uses CONFIG_BASE_DIR-relative paths, so outputs land at
# /cfg/output/ → host's $(OUTPUT_DIR). Per fishwrap IMAGE_CONTRACT §2,
# a separate /output mount is unnecessary for this layout.
DOCKER_RUN := $(CONTAINER_RUNTIME) run --rm \
    $(USERNS_FLAG) \
    --user $(shell id -u):$(shell id -g) \
    -v $(PROJECT_ROOT):/cfg:z \
    -w /cfg

# --- Preflight checks ---

# Fail fast and clearly if no container runtime is available, instead of
# letting recipes try to run an empty command and produce cryptic errors.
runtime-check:
	@if [ -z "$(CONTAINER_RUNTIME)" ]; then \
		echo "❌ No container runtime found."; \
		echo "   Install docker or podman, or set CONTAINER_RUNTIME=<path> explicitly."; \
		exit 1; \
	fi

# --- Engine Management ---

install-stable: runtime-check
	@echo "--- Pulling fishwrap engine ($(FISHWRAP_IMAGE)) via $(CONTAINER_RUNTIME) ---"
	@$(CONTAINER_RUNTIME) pull $(FISHWRAP_IMAGE)

# fishwrap-validate-config from the image. Catches schema errors in 100 ms
# instead of failing 4 minutes into a fetch. Run as a workflow gate before
# the heavyweight build step.
validate-config: runtime-check
	@echo "🔎 Validating $(CONFIG_FILE) against the fishwrap schema..."
	$(DOCKER_RUN) $(FISHWRAP_IMAGE) fishwrap-validate-config /cfg/config.py
	@echo "✅ Config valid."

# --- Build Pipeline ---
# The four stages run one container each: fetcher → editor → enhancer →
# printer. This is what the image's `fishwrap-build` does in one shell, except
# that there a crash in any stage ends the build.
#
# The enhancer (the newspaper3k scraper) has a race in its native code that
# aborts the process with a core dump: here on 2026-09-23 and 2026-11-28, and
# in fishwrap's own demo on 2026-11-03 (fishwrap 173656a, which made it
# non-fatal before main deleted it). Nothing prints its text: neither this
# theme nor the 2.0 printer reads it. It writes run_sheet.json only after its
# thread pool finishes, so a crash leaves the editor's run sheet intact. So
# its failure is logged and the build goes on to the printer.
#
# The stages are module names inside the pinned image, not the documented
# CLI. Recheck them at every engine bump; from fishwrap 3 there is no enhancer.
#
# Outputs land in $(OUTPUT_DIR) via the bind mount. `| runtime-check` is
# order-only: ensures runtime-check runs first but doesn't trigger rebuild
# based on its (phony) mtime.
FISHWRAP_STAGE := $(DOCKER_RUN) -e FISHWRAP_CONFIG=/cfg/config.py --entrypoint python $(FISHWRAP_IMAGE) -m

$(ARTIFACT_HTML): $(CONFIG_FILE) $(THEME_FILES) | runtime-check
	@echo "🔄 Running the fishwrap pipeline ($(FISHWRAP_IMAGE))..."
	$(FISHWRAP_STAGE) fishwrap.fetcher
	$(FISHWRAP_STAGE) fishwrap.editor
	@$(FISHWRAP_STAGE) fishwrap.enhancer || echo "::warning::fishwrap.enhancer exited $$? (the scraper crashed); printing without scraped text"
	$(FISHWRAP_STAGE) fishwrap.printer
	@echo "✅ Edition built."

# About page is rendered by DC's own publish_about.py, executed via the
# image's Python entrypoint per IMAGE_CONTRACT §4. FISHWRAP_VERSION is
# captured from the `fishwrap-version` CLI (the documented contract)
# rather than from the Makefile pin — single source of truth is the
# running image, not the variable that asked for it.
$(ARTIFACT_ABOUT): publish_about.py $(THEME_FILES) $(ARTIFACT_HTML) | runtime-check
	@echo "📄 Publishing about page (Build: $(DC_VERSION))..."
	@FISHWRAP_VERSION_ACTUAL=$$($(CONTAINER_RUNTIME) run --rm $(FISHWRAP_IMAGE) fishwrap-version); \
	$(DOCKER_RUN) -e DC_VERSION="$(DC_VERSION)" -e FISHWRAP_VERSION="$$FISHWRAP_VERSION_ACTUAL" --entrypoint python $(FISHWRAP_IMAGE) publish_about.py
	@echo "✅ About page published."

# Theme static assets (icons, textures, favicons) sit alongside the rendered
# HTML. The stylesheet is one of them (static/css/style.css); the pages link it.
# Sentinel file is touched after copy so make's incremental check works.
$(ARTIFACT_STATIC): $(THEME_STATIC)
	@echo "📦 Copying theme static assets..."
	@mkdir -p $(OUTPUT_DIR)/static
	@cp -r themes/vintage/static/. $(OUTPUT_DIR)/static/
	@touch $@

# Mirror of the size gate in .github/workflows/refresh.yml. Catches
# "build exited 0 but produced near-empty output" locally too.
size-check: $(ARTIFACT_HTML)
	@size=$$(wc -c < "$(ARTIFACT_HTML)" | tr -d ' '); \
	if [ "$$size" -lt "$(SIZE_GATE_BYTES)" ]; then \
		echo "❌ $(ARTIFACT_HTML) is $$size bytes, expected at least $(SIZE_GATE_BYTES)."; \
		echo "   Usually means feeds 404'd in bulk."; \
		exit 1; \
	fi; \
	echo "✅ $(ARTIFACT_HTML): $$size bytes (gate: $(SIZE_GATE_BYTES))."

# Structural assertions: section titles present, no Jinja leaks, the
# stylesheet is linked and shipped, run_sheet per-section counts are sane,
# about.html has a version. Catches regressions the size-gate misses.
structural-test: $(ARTIFACT_HTML) $(ARTIFACT_ABOUT) $(ARTIFACT_STATIC)
	@python3 scripts/structural_test.py

build: $(ARTIFACT_HTML) $(ARTIFACT_ABOUT) $(ARTIFACT_STATIC) size-check structural-test

# The Vanilla demo is this paper's dev edition; the two carry the same feeds
# and routing (OPERATIONS.md §7). Exits 1 on any difference. Not part of
# `build`: production must not fail because the dev edition moved first.
#   make feeds-check                                          against fishwrap's main branch
#   make feeds-check MASTHEAD=../fishwrap/demo/masthead.toml  against a local edit
feeds-check:
	@python3 scripts/feeds_parity.py $(if $(MASTHEAD),--masthead $(MASTHEAD),)

# Force a re-pick + re-print using the existing fetcher cache (articles_db.json
# and newsroom.db survive). Wipe run_sheet.json + downstream artifacts so the
# editor + enhancer + printer regenerate. Useful when a config or theme tweak
# warrants a fresh edition without paying the full fetch cost. To wipe the
# fetcher cache too (true cold start), use `make distclean`.
force-refresh:
	@echo "Forcing new edition (re-pick from existing article cache, then re-print)..."
	@rm -f $(ARTIFACT_HTML) $(ARTIFACT_ABOUT) $(ARTIFACT_STATIC)
	@rm -f data/run_sheet.json data/enhanced_issue.json data/transparency_fragment.html
	@$(MAKE) build

# --- Cleanup ---
clean:
	@echo "--- Cleaning Daily Clamour artifacts ---"
	@rm -f $(ARTIFACT_HTML) $(ARTIFACT_ABOUT) $(OUTPUT_DIR)/edition.pdf
	@rm -rf $(OUTPUT_DIR)/static
	@rm -f $(ARTIFACT_STATIC)
	@echo "--- Cleanup Complete ---"

# Wipe everything including engine state. Use after a fishwrap major version
# bump if engine schemas changed, or when you want a guaranteed cold-start.
distclean: clean
	@echo "--- Wiping engine state (articles DB, run sheet, all caches) ---"
	@rm -f data/*.json data/*.db data/transparency_fragment.html
	@echo "--- Distclean complete. Next build is a true cold-start. ---"

.DEFAULT_GOAL := help
help:
	@echo "Usage: make <command>"
	@echo ""
	@echo "Build:"
	@echo "  validate-config    Schema-check config.py against the fishwrap image"
	@echo "  build              Build the edition (runs size + structural gates)"
	@echo "  structural-test    Assert section coverage, no Jinja leaks, version present"
	@echo "  force-refresh      Re-pick + re-print using existing article cache"
	@echo "  feeds-check        Compare feeds and routing with the Vanilla demo (the dev edition)"
	@echo ""
	@echo "Setup:"
	@echo "  install-stable     Pull pinned image ($(FISHWRAP_IMAGE))"
	@echo ""
	@echo "Maintenance:"
	@echo "  clean              Remove built artifacts (preserves engine state)"
	@echo "  distclean          Remove artifacts AND engine state (true cold start)"
	@echo ""
	@echo "Override the image for one-off testing (replaces old install-yolo):"
	@echo "  FISHWRAP_IMAGE=fishwrap:dev make build"
