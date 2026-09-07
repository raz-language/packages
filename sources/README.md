# Official package sources

This directory contains the editable source trees for the official Raz packages maintained alongside the registry.

The public registry remains canonical under `../packages/<name>/<version>.dpk`. Published `.dpk` versions are immutable. Source changes are developed here, tested with the Raz toolchain, assigned a new semantic version, and then published as a new deterministic archive.

## Workspace

`raz.toml` defines the package source directories as one Raz workspace, so workspace-aware commands can operate across the official packages together.

The maintained package list changes as the registry grows. See [PACKAGES.md](PACKAGES.md) for the current catalog and package versions instead of relying on a duplicated directory listing here.

From this directory, for example:

```text
raz check
raz test
```
