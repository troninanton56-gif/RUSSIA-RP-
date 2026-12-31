# Third-party native components

## MonetLoader

The arm64 runtime is rebuilt from MonetLoader 3.8.0 source at the pinned upstream revision:

- Source: https://github.com/xefinity/MonetLoaderOSS/tree/9fa9fdb305634e6012734e7e10c38bb9bff2a9cd
- License: GNU GPL v3.0 (see the upstream `LICENSE` file).
- Build adjustment: the Android workflow links the upstream static LuaJIT archive into `libmonetloader.so` and applies 16 KB ELF page-size linker flags. The workflow contains the exact source transformation and build commands.

The 32-bit runtime remains unchanged.

## BASS for Android

The arm64 `libbass.so` is taken from the BASS maintainer's dedicated 16 KB Android test build:

- Official maintainer post and download: https://www.un4seen.com/forum/?topic=20417.0
- Direct package: https://www.un4seen.com/stuff/bass-android-16k.zip

The 32-bit BASS library remains unchanged because Android's 16 KB page-size support requirement applies to 64-bit ABIs.

## Android NDK

The arm64 C++ shared runtime replacement is taken from Android NDK r28 (28.0.13004108), which uses 16 KB ELF alignment by default.
