# Release 0.24.0: Release Notes Action List

What the 0.24.0 release notes must explain that `release.sh` cannot work out for itself. The tooling already writes the component bump table and the CHANGELOG; this list covers what a reader has to *do* when they upgrade. Add to it as PRs merge, and tick each item once it is in `docs/releases/0.24.0.md`.

## Must cover

All from [Feature: Provide proper packaging (#752)](https://github.com/rdkcentral/rdk-halif-aidl/pull/752). They affect anyone who runs CMake directly, such as a Yocto recipe. `build_interfaces.sh` and `build_modules.sh` set these options themselves.

- [ ] **Build from the repository root, not from a component's directory.** `current/` no longer has a `CMakeLists.txt`, so new snapshots will not have one either. Snapshots already released keep theirs.

  | 0.23 | 0.24.0 |
  | --- | --- |
  | `cmake -S <module>/<version> -B build` | `cmake -S . -B build -DINTERFACE_TARGET=<module> -DINTERFACE_VERSION=<version>` |

- [ ] **CMake options that changed** in the root build:

  | 0.23 | 0.24.0 |
  | --- | --- |
  | `-DBINDER_SDK_DIR=<prefix>`, `-DBINDER_SDK_INCLUDE_DIR=<prefix>` | `-DCMAKE_PREFIX_PATH=<prefix>`; not needed when the SDK is on the standard search paths |
  | `-DAIDL_SRC_VERSION=<version>` | `-DINTERFACE_VERSION=<version>` |
  | `-DINTERFACE_TARGET=all` | leave `INTERFACE_TARGET` unset |
  | `-DAIDL_BIN=<path>` | `-DAIDL_EXECUTABLE=<path>`; only needed to build `current` |

- [ ] **The default build is now the released set.** With no options the root build takes the versions in `versions_released.yaml`; in 0.23 it built every component's `current`. For the old behaviour use `-DINTERFACE_RELEASE_FILE=versions_current.yaml`.
- [ ] **Libraries are static by default.** 0.23 built shared libraries. Pass `-DBUILD_SHARED_LIBS=ON` to keep them.
- [ ] **What is installed, and where.** Each interface and version now installs its library, headers, sources, a CMake package and a pkg-config file. A direct CMake build puts libraries in the standard library directory, not `lib/rdk-halif-aidl/`. Point to [Build Integration](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/docs/standards/build_integration.md).
- [ ] **The Binder pkg-config files are a stop-gap.** This repository installs `binder.pc` and `utils.pc` until linux_binder_idl does: [Feature: Install pkg-config files for libbinder and its libraries (linux_binder_idl #106)](https://github.com/rdkcentral/linux_binder_idl/issues/106), then [Task: Remove the stop-gap binder pkg-config files (#1122)](https://github.com/rdkcentral/rdk-halif-aidl/issues/1122). Say which is the case at release.

## Check before the release

Merged since 0.23.1. Each needs a line only if it changes what a vendor or a client must do:

- [ ] [Fix #816: DeviceInfo values, formats and mandatory keys (#979)](https://github.com/rdkcentral/rdk-halif-aidl/pull/979)
- [ ] [Fix #1064: CEC logical address limit, not types (#1065)](https://github.com/rdkcentral/rdk-halif-aidl/pull/1065)
- [ ] [Add #1063: Opus codec-specific data format (#1066)](https://github.com/rdkcentral/rdk-halif-aidl/pull/1066)
