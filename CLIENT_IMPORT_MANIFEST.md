# Client import manifest

Source archive: `лайф раша.zip`
Root directory inside archive: `сурсы/`

## Verified project layout

- Android Gradle project, module: `app`
- Android namespace: `com.multirium.mobile`
- Application ID: `com.axiom.mobile`
- Gradle wrapper: 8.10.2
- Android Gradle Plugin: 8.5.0
- Native CMake project: `app/src/main/cpp/CMakeLists.txt`
- Main native client source: `app/src/main/cpp/multirium/main.cpp`
- Existing native libraries: `app/src/main/jniLibs/`

## Native client libraries found in the archive

Both ABIs contain `libmultirium-client.so`:

- `app/src/main/jniLibs/arm64-v8a/libmultirium-client.so` (about 2.36 MB)
- `app/src/main/jniLibs/armeabi-v7a/libmultirium-client.so` (about 1.72 MB)

The archive also contains GTA SA and support libraries for both ABIs. These are required dependencies and must not be discarded during import.

## Server endpoint change

The original source in `multirium/main.cpp` currently constructs `CNetGame` with `5.182.4.101:4745`.

Target endpoint requested for this launcher:

- Host: `178.130.53.117`
- Port: `1609`

Changing the C++ source alone does not modify the already-built `.so`. The native library must be rebuilt for each supported ABI before the new endpoint is present in the shipped client.

## Import status

This manifest records inspection of the supplied archive. It does not claim that the original project, binary libraries, or game cache have been imported into this repository yet. The archive contains 3,283 files and approximately 150.9 MB of uncompressed data. The complete import must preserve Android resources, assets, native libraries, and Gradle/CMake configuration.
