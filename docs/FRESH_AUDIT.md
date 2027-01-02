# Fresh audit — 2027-01-02

Repository: `sadeque-lang/GestureVision-Studio`

## Current state

- `main` protected; legacy and clean-room tracks remain isolated.
- Beta is a platform-neutral Python core with early Windows camera/OBS adapters and an optional reaction asset catalog. It is not yet a complete Windows desktop app.
- Legacy Stable Windows binary successfully published as [legacy-v1.0.0](https://github.com/sadeque-lang/GestureVision-Studio/releases/tag/legacy-v1.0.0).
- Clean Beta package workflow now uploads wheel and source archive as separate Actions artifacts, with 90-day retention. Latest package run [53302439282](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53302439282) succeeded; [wheel artifact 18467112645](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53302439282/artifacts/18467112645) and [source artifact 18466549060](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53302439282/artifacts/18466549060) are available until 2027-04-02.
- Final merged Beta CI [run 53302439302](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53302439302) passed 29 tests on both Ubuntu and Windows.
- Tag-based package publication is configured to publish wheel, source archive and checksum as separate Release assets.
- Windows camera/OBS adapter CI [run 53302206794](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53302206794) passed on Ubuntu and Windows.
- Media catalog CI [run 53302364271](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53302364271) passed on Ubuntu and Windows.
- PR #22 (Windows adapters), #24 (package publication) and #25 (media assets) merged to Beta.
- Superseded PR #23 was closed without merge after a shared pyproject conflict; the rebased PR #25 passed CI.
- No clean-room Windows UI/EXE, Android client or product website source exists in this repository.

## What worked

- Repository rename, protected main and separation of legacy and clean-room tracks.
- Beta core tests and Ruff on Ubuntu and Windows; latest merged suite has 29 passing tests on each OS.
- Legacy Windows x64 PyInstaller build, isolated Python 3.12 environment, dependency inventory and license collection.
- Legacy package includes MIT app license, GPL/LGPL notices and texts, pyvirtualcam corresponding source and app corresponding-source archive.
- User approved GPL-compatible publication; permanent release and checksum asset are live.
- OpenCV DirectShow camera adapter and OBS Virtual Camera sink now satisfy the frame contracts and pass CI.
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

1. Add a capture/processing/output lifecycle coordinator with bounded queues, cancellation and fault propagation.
2. Integrate hand inference and temporal gate with camera capture.
3. Connect reaction routing/scheduling to the local asset catalog and frame renderer.
4. Implement UI, tray lifecycle and configuration persistence.
5. Build clean-room Windows Beta only after end-to-end app shell and hardware acceptance.
6. Start Android V1 after Windows pipeline stability.
