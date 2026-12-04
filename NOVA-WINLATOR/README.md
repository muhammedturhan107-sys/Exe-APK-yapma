# NOVA WINLATOR

NOVA-branded Android build based on the upstream Winlator project.

## Build

The GitHub Actions workflow `.github/workflows/nova-winlator.yml` checks out the upstream Winlator source (including its submodules), applies the NOVA app label and sets the default Box64 preset to Performance for newly created containers, then builds a debug APK and uploads it as an Actions artifact.

## Important hardware note

The RTX 5090 / flagship CPU entries are presentation presets only. They do not emulate or add desktop hardware to a phone. The actual rendering and performance remain limited by the Android device's CPU, GPU, memory, thermal limits, and driver support.

## Upstream and licensing

This build uses the upstream [Winlator](https://github.com/brunodev85/winlator) source. The upstream repository identifies its license as LGPL-2.1 and credits Wine, Box86/Box64, Mesa, DXVK, VKD3D, and other third-party projects. Their notices and licenses must remain with any distributed build.

## Current build scope

This first CI build establishes a reproducible APK build from the real Winlator engine. Automatic first-run container creation and a device-specific Redmi 14C profile still require source-level integration and device testing; this workflow does not claim those features are complete.
