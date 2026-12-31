# OMP Server Android — Add-ons

Add-on components, legacy plugins and Pawn libraries for [OMP Server Android](https://github.com/U4PLUS/omp-server-android), plus their ARM64 Android build scripts and GitHub Release resource packages.

The Android app's **Resources / 资源市场** downloads `catalog.json` and package zips from this repository's rolling [`packages`](https://github.com/U4PLUS/omp-server-android-addons/releases/tag/packages) Release.

## Repository layout

| Path | Purpose |
|---|---|
| `plugins/` | Source and Android (arm64-v8a) build scripts for each plugin/component |
| `tests/` | Pawn smoke tests and ColAndreas collision test fixture |
| `pawncc-include/` | open.mp Pawn compiler include directory used to compile the smoke tests in CI |
| `build/` | Shared build, packaging and verification scripts |
| `build/packages.json` | Resource registry (ids, versions, binaries, includes, metadata) |
| `build/toolchain-arm64.cmake` | Android NDK arm64 toolchain |
| `.github/workflows/` | Per-package releases and `packages` repackaging |

## Packages

| ID | Kind | Version | Source |
|---|---|---|---|
| `sscanf` | Open.mp component | 2.15.1 | `plugins/sscanf` |
| `streamer` | Open.mp component | 2.9.6 | `plugins/streamer` |
| `sampvoice` | Open.mp component | 3.2.0 | `plugins/sampvoice` |
| `mysql` | Open.mp component | 1.1.0 | `plugins/mysql` |
| `filemanager` | Legacy plugin | 1.4 | `plugins/filemanager` |
| `mapandreas` | Legacy plugin | 1.2 | `plugins/mapandreas` |
| `colandreas` | Legacy plugin | 1.5.0 | `plugins/colandreas` |
| `pawn-requests` | Legacy plugin | 0.8.7 | `plugins/pawn-requests` |
| `pawn-json` | Pawn library | 1.4.1 | upstream release |
| `pawn-errors` | Pawn library | 1.2.3 | upstream release |
| `amx-asm` | Pawn library | 1.0 | upstream release |
| `ysi` | Pawn library | 5.10.0006 | upstream release |

## Related repositories

- **App + core server build (main)**: https://github.com/U4PLUS/omp-server-android
- **open.mp Android fork**: https://github.com/U4PLUS/open.mp (branch `android`)
- **Pawn compiler Android fork** (`open.mp/lib/pawn`): https://github.com/U4PLUS/compiler (branch `android`)

## Releases and CI

### Release policy

- **`packages`** is a rolling pre-release (`prerelease=true`, `make_latest=false`) containing `catalog.json` and one zip per resource. Each zip uses the server directory layout (`components/…`, `plugins/…`, `pawncc/include/…`) so the app can install it directly.
- The Android app's resource market always downloads the index and packages from **this repository's** `packages` Release; the main repository no longer hosts resource packages.
- Only publish verified complete packages: packaging and verification are part of every workflow, and `packages.yml` runs `verify-packages.py --require-all`.

### Workflows

| Workflow | Trigger | Goal |
|---|---|---|
| `plugin-release.yml` | manual: choose a plugin/component, optional `publish` | Build one resource for arm64, merge its entry into `catalog.json` (keeping other entries), verify and optionally update the `packages` Release |
| `packages.yml` | manual | Download current `packages` assets, restore the bundle, repackage everything against `build/packages.json`, verify with `--require-all`, republish `packages` |
| `plugin-mysql.yml` / `plugin-colandreas.yml` | manual | Fast build of one plugin with `llvm-readelf` inspection, Pawn smoke-test compilation using `pawncc-include/`; artifacts uploaded, no release published |

### Adding or updating a resource

1. Update the plugin source under `plugins/<id>/` and/or metadata/version in `build/packages.json`.
2. For a single package: run `plugin-release.yml` and keep `publish=false` first to inspect the artifact; rerun with `publish=true` when ready.
3. For registry-wide changes (new package, metadata/version bump): run `packages.yml` after assets exist, or build the new package first with `plugin-release.yml`.
4. Always check that `catalog.json` contains the expected entries and URLs point to `https://github.com/U4PLUS/omp-server-android-addons/releases/download/packages/...`.

## Build locally (Linux)

```bash
export ANDROID_NDK_HOME=/path/to/android-ndk-r27
bash build/fetch-omp-sdk.sh
export OMP_SDK="$PWD/open.mp"
export OMP_TOOLCHAIN_FILE="$PWD/build/toolchain-arm64.cmake"
bash plugins/sscanf/build-android.sh
```

Install outputs into the server's `components/`, `plugins/` and `pawncc/include/` directories as appropriate; legacy plugins must also be listed in `config.json` under `pawn.legacy_plugins`.
