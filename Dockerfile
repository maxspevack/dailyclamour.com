# This file exists solely as a Dependabot-tracked pin for the fishwrap engine.
# The Makefile and .github/workflows/refresh.yml both read this FROM line at
# build/run time and pass it to `docker run` (or `podman run`) — there is
# nothing to `docker build` here.
#
# To bump fishwrap, merge the Dependabot PR that changes the line below;
# the bump propagates to the Makefile and refresh.yml automatically. See
# docs/VERSION_POLICY.md for the full policy.
FROM ghcr.io/maxspevack/fishwrap:2.0.2
