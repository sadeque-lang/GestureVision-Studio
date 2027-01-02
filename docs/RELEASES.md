# Release channels and promotion policy

## Clean-room product

### Beta

- Branch: `beta`; active implementation and test channel.
- Current deliverable is the platform-neutral Python core plus early camera/output and asset adapters; it is not yet a complete Windows desktop application.
- [Clean Beta package workflow](https://github.com/sadeque-lang/GestureVision-Studio/actions/workflows/clean-beta-package.yml) verifies on Ubuntu and Windows, then builds wheel and source archive.
- Wheel and source archive are uploaded as separate Actions artifacts named `GestureVision-Clean-Beta-Wheel` and `GestureVision-Clean-Beta-Source`, with 90-day retention.
- Latest package run [53305166275](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53305166275) succeeded after expanded wheel-content verification: [Wheel artifact](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53305166275/artifacts/18468453992) and [Source artifact](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53305166275/artifacts/18468802457), both retained until 2027-04-02.
- Latest CI [run 53305166270](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53305166270) passed 52 tests on Ubuntu and Windows.
- [Tag publication workflow](https://github.com/sadeque-lang/GestureVision-Studio/actions/workflows/publish-clean-beta.yml) is configured for `clean-beta-v*` tags. It publishes the wheel, source archive and `SHA256SUMS.txt` as separate GitHub Release assets after cross-platform tests pass.
- Latest pre-separation package run: [run 53299627743](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53299627743), artifact ID `18466421823`.
- Current Beta includes a Windows camera source, OBS virtual-camera sink, threaded capture/output coordinator, calibrated gesture classifier and reaction engine, local reaction asset catalog, animated decoder, RGBA compositor and end-to-end frame processor. A concrete MediaPipe Tasks detector and desktop UI remain outstanding.
- Clean Beta package publication tags use `clean-beta-vX.Y.Z` (for example, `clean-beta-v0.1.0`). The tag-triggered workflow has been configured; no clean Beta public Release tag has been issued yet.

### Stable

- Tags use `vX.Y.Z`.
- Requires explicit user approval of the exact tested Beta tag, platform acceptance, dependency notices and release review.
- A green CI run alone is not approval.

## Separate Legacy Stable track

- Branch: `legacy-stable`.
- Preserves original It's Giving application source under its original MIT notice.
- One-time Windows x64 release: [legacy-v1.0.0](https://github.com/sadeque-lang/GestureVision-Studio/releases/tag/legacy-v1.0.0).
- Publication was explicitly approved by the repository owner.
- Release workflow: `.github/workflows/legacy-stable-windows.yml`; successful [run 53299532220](https://github.com/sadeque-lang/GestureVision-Studio/actions/runs/53299532220).
- Release assets: `ItsGiving-Legacy-Stable-Windows-x64.zip` and `SHA256SUMS.txt`.
- Package includes dependency/version/license inventory, exact pyvirtualcam v0.15.0 source (including submodules), GPL-2.0 text, pystray LGPL-3.0 text and corresponding-source archive.
- `pyvirtualcam 0.15.0` is GPL-2.0; `pystray 0.19.5` is LGPL-3.0. The app source keeps its MIT notice, while the combined binary complies with bundled component licenses.
- PyInstaller's GPL-2.0 license includes a bootloader exception for generated application bundles, subject to dependency license compliance.

## Release safety

- No user reaction media, personal calibration data, local virtualenv or bundled model weights.
- The app downloads MediaPipe task models at first launch; model terms are separate from package licensing.
- Target-PC webcam, tray, inference and OBS behavior still require physical validation.
- The clean-room OBS adapter uses pyvirtualcam (GPL-2.0). Any distributed binary bundling it must satisfy its license and corresponding-source requirements.
- Build permissions are read-only; only the gated publish job gets `contents: write`.
