# Project status

Last audited: 2027-01-02  
Repository: `sadeque-lang/GestureVision-Studio`  
Default branch: `main` (protected)

## Snapshot

| Area | Current state |
|---|---|
| Main | Governance, architecture, release policy and audit docs |
| Beta | Clean-room core, Windows camera/OBS adapters, runtime, gesture reaction engine, asset compositor, frame processor and package workflows |
| Legacy Stable | Windows x64 binary published as `legacy-v1.0.0` |
| Clean-room Windows UI / EXE | Not implemented |
| Android | Not implemented |
| Product website | Not present in this repository |

## Verified

- Main protected; legacy and clean-room tracks remain isolated.
- Core pipeline includes frame contracts, bounded latest-frame buffering, temporal gesture gating, priority routing and delayed scheduling.
- PR #22 merged: optional Windows OpenCV DirectShow camera source and OBS Virtual Camera sink. RGB24 and fixed output dimensions are validated; cleanup is idempotent.
- PR #24 merged: clean Beta wheel and source archive now upload as separate 90-day Actions artifacts. A tag-based workflow can publish each package and checksums as separate Release assets.
- PR #25 merged: local reaction asset catalog with path traversal protection and optional Pillow static/animated decoding that preserves per-frame duration.
- PR #31 merged: CI now exercises actual GIF decoding and frame-duration preservation; package verification asserts the Windows adapters, runtime, gesture classifier and media catalog are present in the wheel.
- PR #32 fixed a YAML indentation error in the expanded package verification workflow; the corrected workflow now builds and verifies successfully.
- Windows adapter CI [run 53302206794](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53302206794) passed on Ubuntu and Windows.
- PR #27 merged: threaded capture-to-output runtime with bounded latest-frame buffering, optional frame transform, lifecycle handling and worker-failure propagation.
- PR #28 merged: scale-normalized 21-landmark custom gesture template matcher with deterministic tie-breaking; it is a baseline, not an accuracy guarantee.
- PR #34 merged: per-hand temporal gates, custom gesture classification, manual-priority routing and delayed reaction scheduling are connected in a gesture reaction engine.
- PR #35 merged: Pillow-backed RGBA compositor supports normalized placement, scaling and opacity over fixed-size RGB24 frames.
- PR #36 merged: end-to-end frame processor connects an injected hand detector, reaction engine, local assets, GIF playback and compositor; detection can be disabled without stopping camera/output.
- PR #37 merged: wheel-content verification now checks engine, compositor and processor modules are packaged.
- Latest merged Beta CI [run 53305166270](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53305166270): **52 tests passed on Ubuntu and Windows**.
- Latest package run [53305166275](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53305166275) succeeded with expanded wheel-content verification and separate artifacts (available until 2027-04-02): [Wheel artifact 18468453992](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53305166275/artifacts/18468453992) and [Source artifact 18468802457](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53305166275/artifacts/18468802457).
- Legacy release [`legacy-v1.0.0`](https://github.com/sadeque-lang/GestureVision-Studio/releases/tag/legacy-v1.0.0) remains published with the Windows x64 ZIP and SHA256SUMS.
- Legacy release workflow [run 53299532220](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53299532220) succeeded.

## Still outstanding

- Physical Windows acceptance of Legacy EXE and clean-room camera/OBS adapters.
- Clean-room Windows UI, preview/renderer, tray lifecycle, configuration persistence and EXE.
- Runtime integration of gesture recognition, reaction routing, asset loading and output frames.
- Android client/APK.
- Held-out gesture accuracy and latency benchmarks.
- Product website source/deployment.
- Review and prune 17 obsolete remote topic branches.

## Lessons / do not repeat

- Scan source inputs for private media; do not scan dependency-bundled resources after PyInstaller.
- Use isolated build environments and pinned dependencies.
- Include accurate third-party licenses and corresponding source.
- A successful build/release is not physical hardware acceptance.
- Keep legacy source separate from clean-room implementation.
- Never claim a numerical gesture error rate without held-out evaluation.
- Keep Pillow and Windows capture/output dependencies optional; the portable core remains dependency-light.
- The clean-room OBS adapter uses pyvirtualcam (GPL-2.0); any distributed binary bundling it must satisfy its license and corresponding-source requirements.

## Next actions

1. Integrate the custom template classifier and temporal gate into the runtime's processing stage.
2. Add a frame renderer that composites scheduled assets at the fixed OBS output resolution.
3. Implement the Windows UI, preview, tray lifecycle and configuration persistence.
4. Add end-to-end camera/OBS tests on physical Windows hardware.
5. Build clean-room Windows Beta only after end-to-end app shell and hardware acceptance.
6. Start Android V1 after Windows pipeline stability.
