# RUSSIA RP Launcher

Android launcher and client packaging for the RUSSIA RP server **Питер**.

## Current client pipeline

The private original Android project is downloaded by GitHub Actions from the repository's `v0.1-client,` release. The workflow applies the RUSSIA RP server endpoint, branding, cache installer, winter launcher theme and native Android build patches before producing a signed APK.

## Winter launcher update

The current launcher update adds:
- a photographic winter city background in a density-neutral Android resource;
- adaptive snowfall budgets for entry-level, mid-range and higher-capacity phones;
- a new original piano, celesta and strings holiday instrumental;
- the existing launcher RecyclerView and image-cache optimizations.

The background and snowfall are launcher visuals, not a replacement for the GTA game's 3D rendering pipeline. In-game photorealistic graphics would require compatible game textures, materials/shaders and testing against the native renderer.

## Android build validation

GitHub Actions builds both `arm64-v8a` and `armeabi-v7a`, checks APK archive structure and signing schemes, publishes the APK release asset and downloads it again to verify its SHA-256 digest.

A successful CI build is not the same as a successful installation or performance test on every phone. Actual device testing is still required across Android versions and hardware.

## Android launcher UI preview

The repository root Android module contains a standalone launcher UI preview with:
- Home dashboard and RUSSIA RP branding
- Sidebar navigation for Home, Profile, Settings, News and Support
- Server selection for Питер
- Character-slot selection screen
- Login form UI that does not transmit or store passwords
- Launcher status and clear notices where production account/game APIs are not connected

The GitHub Actions workflow publishes this separately as `RUSSIA-RP-Launcher-Preview.apk`. The production native game client remains `RUSSIA-RP.apk`. The preview APK is an interface prototype; it does not replace the production client or claim to authenticate accounts or launch the native game.

## Server

- Name: Питер
- Address: `178.130.53.117:1609`
