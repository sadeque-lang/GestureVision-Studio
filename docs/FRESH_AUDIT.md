# Fresh audit — 2027-01-02

Repository: `sadeque-lang/GestureVision-Studio`

## Current state

- `main` protected; legacy and clean-room tracks remain isolated.
- Beta is a platform-neutral Python core with early Windows camera/OBS adapters and an optional reaction asset catalog. It is not yet a complete Windows desktop app.
- Legacy Stable Windows binary successfully published as [legacy-v1.0.0](https://github.com/sadeque-lang/GestureVision-Studio/releases/tag/legacy-v1.0.0).
- Clean Beta package workflow now uploads wheel and source archive as separate Actions artifacts, with 90-day retention. Latest package run [53305166275](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53305166275) succeeded; [wheel artifact 18468453992](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53305166275/artifacts/18468453992) and [source artifact 18468802457](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53305166275/artifacts/18468802457) are available until 2027-04-02.
- Final merged Beta CI [run 53305166270](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53305166270) passed 52 tests on both Ubuntu and Windows.
- PR #34 integrated the gesture reaction engine; PR #35 added compositing; PR #36 added the end-to-end frame processor; PR #37 expanded package-content verification.
- PR #31 added real GIF duration tests and stronger wheel-content checks; PR #32 fixed the package workflow YAML indentation and the corrected build passed.
- PR #27 added the threaded capture/output runtime; PR #28 added the calibrated 21-landmark template matcher. Both are merged to Beta.
- Tag-based package publication is configured to publish wheel, source archive and checksum as separate Release assets.
- Windows camera/OBS adapter CI [run 53302206794](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53302206794) passed on Ubuntu and Windows.
- Media catalog CI [run 53302364271](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53302364271) passed on Ubuntu and Windows.
- PR #22 (Windows adapters), #24 (package publication) and #25 (media assets) merged to Beta.
- Superseded PR #23 was closed without merge after a shared pyproject conflict; the rebased PR #25 passed CI.
- No clean-room Windows UI/EXE, Android client or product website source exists in this repository.

## What worked

- Repository rename, protected main and separation of legacy and clean-room tracks.
- Beta core tests and Ruff on Ubuntu and Windows; latest merged suite has 38 passing tests on each OS.
- Legacy Windows x64 PyInstaller build, isolated Python 3.12 environment, dependency inventory and license collection.
- Legacy package includes MIT app license, GPL/LGPL notices and texts, pyvirtualcam corresponding source and app corresponding-source archive.
- User approved GPL-compatible publication; permanent release and checksum asset are live.
- OpenCV DirectShow camera adapter and OBS Virtual Camera sink satisfy the frame contracts and pass CI.
- Threaded runtime coordinates capture, bounded latest-frame buffering, optional processing and output with failure propagation.
- Baseline custom gesture matcher supports scale/translation-normalized landmarks and deterministic template selection; no accuracy percentage is claimed.
- Gesture engine, asset catalog, animation timing, compositor and frame processor are now connected and tested.
- Wheel verification asserts that all core, Windows adapter, runtime, engine, compositor and media modules are packaged.
- GIF decoder now has CI coverage for frame count and per-frame timing.
- Wheel packaging verification checks that the runtime, classifier, Windows adapters and media catalog are included.
- Reaction asset catalog validates local paths and supported image suffixes; optional Pillow decoder preserves animation frame durations.
- Clean Beta package workflow now uploads wheel and sdist independently rather than one combined artifact.

## What failed and why

- Initial post-PyInstaller scanner rejected dependency-bundled resources; fixed by scanning source inputs before bundling.
- Earlier release job lacked a local checkout; exact triggering commit checkout added.
- Frozen EXE preflight treated `sys.executable` as Python; frozen-mode subprocess preflight disabled.
- pyvirtualcam notice initially mislabeled; corrected to GPL-2.0.
- Initial dependency inventory included runner-global packages; clean isolated venv fixed it.
- First reaction-module lint failed import modernization/order; fixed before latest green run.
- Parallel media and Windows branches both touched `pyproject.toml`; media work was rebased onto the updated Beta branch to avoid a merge conflict.

## What not to repeat

- Do not commit user media, calibration, recordings, model weights or local environments.
- Do not mix legacy source into clean-room Beta.
- Do not treat CI/package success as hardware/OBS acceptance.
- Do not omit corresponding source or dependency notices.
- Do not promise gesture error rates without held-out evaluation.
- Coordinate shared-file changes when developing parallel branches.

## Next actions

1. Implement a concrete MediaPipe Tasks detector behind the existing HandDetector protocol.
2. Implement Windows UI, live preview, tray lifecycle and configuration persistence.
3. Build custom gesture calibration and reaction asset management screens.
4. Run physical Windows camera/OBS acceptance tests and measure latency/frame drops.
5. Build clean-room Windows Beta after the full desktop shell is ready.
6. Start Android V1 after Windows pipeline stability.
