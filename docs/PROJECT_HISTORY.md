# GestureVision Studio — project history

Last updated: 2027-01-02

## Goal

Build a reliable Windows gesture-controlled camera/reaction app with OBS Virtual Camera first, followed by Android V1. Preserve the original It's Giving application on an isolated legacy track; develop the new product clean-room.

## Timeline

### 2026-10 to 2026-11 — original requirements

- Configurable camera/output dimensions; resizable UI/preview; fixed virtual-camera output.
- Gesture detection toggle without stopping camera; minimize to tray.
- Custom gesture/image calibration, manual priority, multi-hand support.
- Broad image formats, WebP, preserved GIF timing, compressed assets and universal reaction delay.
- Streaming/recording optimization; no single-file executable requirement.
- Uploaded archive contained local virtualenv and reaction assets and was unsuitable for wholesale GitHub upload.

### 2027-01-01 — repository foundation

- Repository renamed to `sadeque-lang/GestureVision-Studio`; protected `main`.
- Apache-2.0 clean-room governance and release boundaries documented.
- Beta platform-neutral core and cross-platform CI added.
- Original legacy source isolated on `legacy-stable` under its original MIT notice.
- Virtual Hand Clone reviewed as research only.

### 2027-01-02 — implementation and releases

- Re-audited branches, workflows, source archives, dependencies and package contents.
- Fixed legacy source scanning, frozen EXE preflight, dependency license notices and isolated build inventory.
- Added immutable `FramePacket`, source/sink protocols, bounded latest-frame buffer, temporal gesture gate, priority reaction router and delayed scheduler.
- Added validation and regression tests. [CI run 53299627694](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53299627694) passed Ruff and 22 tests on Ubuntu and Windows.
- Legacy workflow [run 53299532220](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53299532220) completed and published [legacy-v1.0.0](https://github.com/sadeque-lang/GestureVision-Studio/releases/tag/legacy-v1.0.0), with Windows x64 ZIP and checksum.
- PR #22 added a lazy OpenCV DirectShow camera source and OBS Virtual Camera sink. It emits monotonic-timestamped RGB24 packets, validates fixed output dimensions and closes resources idempotently. [CI run 53302206794](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53302206794) passed on Ubuntu and Windows.
- PR #24 changed clean Beta package publishing so the wheel and source archive upload as separate Actions artifacts with 90-day retention; added tag-triggered publication of separate wheel, source and checksum Release assets.
- PR #25 added a user-local asset catalog with path traversal protection and optional Pillow decoding for static and animated formats, retaining frame durations. [CI run 53302364271](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53302364271) passed on Ubuntu and Windows.
- Final merged Beta CI [run 53302439302](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53302439302) passed **29 tests on both Ubuntu and Windows**.
- Separate package run [53302439282](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53302439282) succeeded. Wheel artifact [18467112645](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53302439282/artifacts/18467112645) and source artifact [18466549060](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53302439282/artifacts/18466549060) are individually downloadable and retained until 2027-04-02.
- PR #27 added a threaded capture/output coordinator with bounded buffering, optional transforms, orderly shutdown and worker-failure propagation. Its lint/test issue (broad exception catching) was fixed by narrowing the handled exception types; [merged Beta CI run 53303140849](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53303140849) passed 38 tests on Ubuntu and Windows.
- PR #28 added a scale-normalized 21-landmark template classifier for custom gestures, with stable tie-breaking and confidence thresholding. It is not an accuracy guarantee; held-out evaluation remains required.
- PR #31 added an actual GIF decode test that checks frame count, RGBA output and per-frame timing. It also strengthened package verification to assert that runtime, classifier, Windows adapter and media modules are included in the wheel.
- PR #32 corrected YAML indentation after the first expanded package workflow run failed to parse and created no jobs. The corrected workflow succeeded in [run 53303894163](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53303894163); wheel artifact [18468341274](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53303894163/artifacts/18468341274) and source artifact [18468565618](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53303894163/artifacts/18468565618) are separate downloads, retained until 2027-04-02.
- PR #34 connected classifier, per-track temporal gates, manual-priority reaction routing and delayed scheduling. Initial test exposed missing eager validation for gate settings; constructor validation was added.
- PR #35 added RGBA frame compositing with normalized placement and opacity.
- PR #36 connected the detector contract, engine, local asset catalog, GIF frame timing and compositor into an end-to-end frame processor. Detection can be toggled while the camera/output runtime continues; pending scheduled reactions still play.
- PR #37 expanded package verification to check that the engine, compositor and processor are present in the wheel.
- Latest merged Beta CI [run 53305166270](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53305166270) passed 52 tests on both Ubuntu and Windows.
- The clean-room Windows, media, runtime and gesture branches were developed in parallel and merged into `beta`. No legacy app source or user media was copied.

## What worked

- Protected main and separation of legacy / clean-room tracks.
- Cross-platform lint and tests; the latest merged Beta suite passes 38 tests on Ubuntu and Windows.
- Clean Beta wheel and source distribution build.
- Legacy Windows x64 PyInstaller build and gated release publication.
- Dependency inventory, license texts and corresponding-source archive included in Legacy release.
- Windows camera and OBS adapter contracts are implemented and covered by CI.
- A threaded capture-to-output runtime now connects the adapters through a bounded latest-frame buffer.
- A custom gesture template classifier extracts normalized 21-landmark features and matches calibrated templates.
- The gesture reaction engine connects per-hand gates, manual priority and delay scheduling.
- The compositor and frame processor connect decoded assets and GIF timing to RGB24 camera output.
- Asset catalog validates local paths and supported image formats; optional decoder preserves animation timing.
- Package workflow separates wheel and source downloads rather than bundling them into one Actions artifact.

## What failed and why

- Initial post-PyInstaller scanner rejected dependency-bundled resources; fixed by scanning source inputs before bundling.
- Release publish initially lacked a local checkout; checkout of exact triggering commit added.
- Frozen EXE preflight assumed `sys.executable` was Python; frozen mode now skips subprocess preflight.
- Original notice mislabeled pyvirtualcam; corrected to GPL-2.0.
- First dependency inventory included runner-global packages; isolated build venv fixed it.
- Parallel PRs both changed `pyproject.toml`; the media branch was recreated from the updated Beta branch to avoid merge conflict. The superseded PR #23 was closed without merge; rebased PR #25 passed CI and merged.

## What not to repeat

- Never commit entire dev ZIPs, virtualenvs, personal media, calibration data, recordings or model weights.
- Never merge legacy source into clean-room Beta.
- Never treat CI success as hardware/OBS acceptance.
- Never distribute a binary without correct license notices and corresponding source.
- Never promise 1–5% error without held-out evaluation.
- Avoid parallel edits to the same shared config file without synchronizing branch bases.
- Validate workflow YAML indentation before merging changes to multiline shell scripts; the malformed package verification block caused a zero-job workflow failure and was corrected before relying on the new package build.

## Current channel policy

- `main`: protected governance/docs.
- `beta`: active clean-room development.
- `legacy-stable`: one-time original app preservation/build.
- Stable promotion requires explicit approval of an exact tested Beta tag.
- Legacy v1.0.0 is published; target-PC validation is still required.
- The clean Beta core package is not a Windows EXE or complete desktop app.
