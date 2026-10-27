Assessment of [rdk-halif-aidl](https://github.com/rdkcentral/rdk-halif-aidl) release **0.23.0** (`develop`) against [Requirements: Development Environment for AIDL-Based HALs](https://github.com/rdkcentral/rdk-halif-aidl/wiki/Requirements:-Development-Environment-for-AIDL%E2%80%90Based-HALs) v1.0-pre.

**Split of responsibility.** rdk-halif-aidl defines, versions and releases the HAL interfaces, and supplies each released version as an immutable, self-contained snapshot. The client's build (vendor and middleware layers) chooses which versions it builds, records them as its build baseline, and builds them through the per-component contract. Where a requirement is met partly by the client's build, the table says so.

## How the layers use a baseline

```mermaid
flowchart LR
    subgraph V["Vendor layer"]
        VB["versions_baseline.yaml<br/>module → exact version<br/>role: implements"] --> VL["Interface libraries<br/>at those versions"]
        VB --> VI["HAL implementations<br/>at those versions"]
        VI --> VS["sysinit installs and<br/>registers each listed module"]
    end
    subgraph M["Middleware"]
        MM["Middleware manifest<br/>same major, minor at or<br/>below the vendor's<br/>role: uses"] --> ML["Interface libraries<br/>and clients"]
    end
    VB -- "baseline" --> MM
    ML -. "binder, checked with<br/>isCompatible()" .-> VS
```

Each layer states, for each module, the interface version it builds and whether it implements that interface (the service side) or uses it (the client side). The vendor layer implements; the middleware uses.

Each layer checks out the interface repository at the highest release tag that contains every version its manifest names. Every release keeps all earlier versions in their own `<module>/<version>/` subdirectories, so the highest tag serves older versions as well as new ones. The manifest together with that tag identifies the baseline.

From V1 the major versions no longer have to match. Every version is backward compatible, so any pairing works, and a client newer than the service checks the service's version before calling newer methods ([VER-7](https://github.com/rdkcentral/rdk-halif-aidl/wiki/HAL-Version-Use-Cases#ver-7); [Client Usage of Stable AIDL](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/docs/whitepapers/client_usage_of_stable_aidl.md)).

### Vendor layer

```mermaid
sequenceDiagram
    participant VB as Vendor build
    participant R as rdk-halif-aidl (release tag)
    participant Img as Vendor image
    participant SI as sysinit
    participant SM as servicemanager
    VB->>R: check out the highest tag holding<br/>every version in versions_baseline.yaml
    VB->>R: build the interface library of each<br/>listed module and its dependencies
    VB->>VB: build the HAL implementation<br/>of each listed module
    VB->>Img: install libraries and services
    Note over Img: a module not listed is not<br/>built, installed or registered
    SI->>Img: start each installed HAL service
    Img->>SM: register the service
```

The vendor layer owns the build baseline. Its `versions_baseline.yaml` names one exact released version for each module the vendor layer implements. The vendor layer builds the interface libraries at those versions, provides the implementation of each, and installs and registers the modules at sysinit. The build reads the baseline through `HALIF_VERSIONS_FILE` and installs to the vendor mount ([Yocto integration](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/docs/standards/yocto_integration.md)). The file need not list every module: a module it does not list is not implemented by that vendor layer and has no service on the device.

### Middleware

```mermaid
sequenceDiagram
    participant MB as Middleware build
    participant VB as Vendor baseline
    participant R as rdk-halif-aidl (release tag)
    participant C as Middleware client
    participant S as Vendor HAL service
    MB->>VB: read versions_baseline.yaml
    MB->>MB: choose each module's version:<br/>same major, minor at or below the vendor's
    MB->>R: check out the highest tag holding<br/>every chosen version
    MB->>R: build the interface library<br/>of each module it uses
    MB->>MB: build the clients
    Note over C,S: at runtime
    C->>S: look up the service
    C->>S: getInterfaceVersion()
    S-->>C: the service's version
    alt isCompatible()
        C->>S: use the interface
    else incompatible, or no service registered
        C->>C: reject and report the mismatch
    end
```

The middleware builds its own manifest from the vendor's baseline. For each module, it uses the same major version as the vendor and a minor version at or below the vendor's, as set out in [HAL Version Use Cases](https://github.com/rdkcentral/rdk-halif-aidl/wiki/HAL-Version-Use-Cases) ([CON-2](https://github.com/rdkcentral/rdk-halif-aidl/wiki/HAL-Version-Use-Cases#con-2); [Versioning Guide](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/docs/standards/versioning-guide.md); [Interface Version Alignment](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/docs/whitepapers/interface_version_alignment.md)). A middleware build shared by several vendor verticals stays at or below the lowest minor version that every vertical delivers. That rule is proposed and not yet agreed ([CON-3](https://github.com/rdkcentral/rdk-halif-aidl/wiki/HAL-Version-Use-Cases#con-3)). At runtime the client checks each pairing with `halcompat::isCompatible()` before use.

### Worked example

A vendor layer that implements three modules, built from release tag `0.23.0`:

```yaml
# versions_baseline.yaml (vendor layer)
components:
  avclock:      0.3.0.0
  deepsleep:    0.1.1.0
  videodecoder: 0.3.0.0
```

`avclock@0.3.0.0` imports `common@0.3.0.0`, so the vendor build also builds `common` at that version without listing it. `hdmicec` is not listed, so this device has no HDMI-CEC service.

A middleware manifest built from that baseline:

```yaml
# middleware manifest
components:
  avclock:      0.3.0.0
  deepsleep:    0.1.0.0
  videodecoder: 0.2.0.1
```

| Module | Vendor implements | Middleware uses | Result |
|---|---|---|---|
| `avclock` | `0.3.0.0` | `0.3.0.0` | Valid: same version |
| `deepsleep` | `0.1.1.0` | `0.1.0.0` | Valid: same major (1), middleware minor 0 is at or below the vendor's 1 |
| `videodecoder` | `0.3.0.0` | `0.2.0.1` | Invalid: major 2 differs from the vendor's 3. The middleware has to move to `0.3.x.x`, and `isCompatible()` rejects the pairing at runtime |
| `hdmicec` | not listed | must not be used | No service is registered, so the client finds nothing to connect to |

## Compliance

| Req | Status | How it is met |
|---|---|---|
| **REQ-LIF-1** Each HAL developed, versioned and released independently | Met | Each component carries its own `metadata.yaml` version and its own `<comp>/<ver>/` snapshots. A release snapshots only the components whose version changed; the others are untouched. |
| **REQ-LIF-2** Quotable `major.minor.bugfix` identifier for every pre-V1 revision | Met | Pre-V1 versions are `0.<generation>.<minor>.<patch>`. `release.sh` sets the number from each PR's change class: Major bumps the generation, Minor bumps minor, documentation bumps the patch. A removal is always released as Major, whatever the label says ([release.sh](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/scripts/release.sh#L4138-L4140)). The number is also encoded into `getInterfaceVersion()`. The [Versioning SOP](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/docs/governance/versioning-sop.md#L137-L146) lets a change remove a method that no client uses yet without a major bump. This is a transitional exception, and it is avoided wherever possible. |
| **REQ-LIF-3** Pre-V1 revisions may break compatibility | Met | It is policy in the [Versioning SOP](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/docs/governance/versioning-sop.md): a breaking change is allowed before V1 and bumps the generation, so consumers can see it from the version. |
| **REQ-LIF-4** From V1, stable AIDL backward compatibility | Met | Frozen snapshots change only through the release architect, by reviewed and approved PRs. `release.sh --audit` rejects any breaking change to a component at V1 or later. The SOP requires a new, separately named interface for any break after V1. At runtime, [halcompat.h](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/common/current/halcompat.h) `isCompatible()` accepts any newer server from V1 onwards, and before V1 only a server of the same major generation and the same or a newer version. |
| **REQ-LIF-5** Reproducible build baseline pinning one version per HAL | Met (with the client's build) | The vendor layer's `versions_baseline.yaml` is the build baseline: one exact released version for each module it implements ([How the layers use a baseline](#how-the-layers-use-a-baseline)). Every released version is committed side by side and never changes, so the same file at the same repository release tag always gives the same definitions. The middleware declares the baseline by building from it. The recipe reads a manifest through `HALIF_VERSIONS_FILE`. |
| **REQ-CMP-1** Component developed in isolation against one chosen version | Met | Each version builds on its own from `<comp>/<ver>/CMakeLists.txt`, into `lib<comp>-v<ver>-cpp.so`, with headers under `include/<comp>/<ver>/`. `build_modules.sh <comp> --version X` builds one component without a product build. The owner chooses the version, and it stays fixed until they change it. |
| **REQ-CMP-2** Component consumable by the common build | Met (with the client's build) | Each snapshot carries its generated C++ and declares its dependencies, so Yocto builds and installs it without manual steps ([Third-Party Build Integration](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/docs/standards/build_integration.md)). CI tests this with real BitBake. The client's build records which client or service revision belongs to each baseline. |
| **REQ-PRD-1** Pre-V1 versions enter an image only by explicit choice | Met (with the client's build) | The version tells pre-V1 apart from V1 and later: a leading `0.` means pre-V1, and `getInterfaceVersion()` carries the same information as the era, read with `era()` in [halcompat.h](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/common/current/halcompat.h) (`1.0.0.0` encodes as 100000, above every `0.x.y.z`). In-development `current/` code can't reach a Yocto build, because the build planner only accepts released snapshots. The explicit choice is the vendor layer's baseline: only the modules and versions it lists are built and installed. |
| **REQ-PRD-2-OUTLOOK** Immutable release baseline per software release | Met (with the client's build) | Frozen snapshots are immutable under the same governance as REQ-LIF-4, so a vendor baseline naming one frozen version per module always denotes the same definitions. The client's release process names that baseline after the software release it belongs to. |
| **REQ-PRD-3-OUTLOOK** Same workflow from one release baseline to the next | Met | The manifest, isolated development and common build used before V1 apply unchanged between release baselines, through as many build baselines as the step needs. From V1 every version is backward compatible, which the audit enforces, so moving between baselines gets easier. |

## References

| Document | What it holds |
|---|---|
| [Requirements: Development Environment for AIDL-Based HALs](https://github.com/rdkcentral/rdk-halif-aidl/wiki/Requirements:-Development-Environment-for-AIDL%E2%80%90Based-HALs) | The requirements assessed here. |
| [HAL Delivery & Versioning SOP](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/docs/governance/versioning-sop.md) | How components are versioned, reviewed, released and frozen. |
| [HAL Version Use Cases](https://github.com/rdkcentral/rdk-halif-aidl/wiki/HAL-Version-Use-Cases) | Every middleware and vendor version pairing, whether it works, and the rules behind it. |
| [Versioning Guide](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/docs/standards/versioning-guide.md) | The version scheme and the compatibility rule between client and service. |
| [Third-Party Build Integration](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/docs/standards/build_integration.md) | The per-module build contract a layer's build system follows. |
| [Yocto integration](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/docs/standards/yocto_integration.md) | The reference recipe: versions manifest, mount points and dependency resolution. |
| [Client Usage of Stable AIDL](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/docs/whitepapers/client_usage_of_stable_aidl.md) | How a client checks the service's version and falls back. |
| [Interface Version Alignment](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/docs/whitepapers/interface_version_alignment.md) | Aligning vendor wrapper versions with the HAL's major version. |
| [halcompat.h](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/common/current/halcompat.h) | The version encoding and the `isCompatible()` runtime check. |
| [Whitepaper: The Brick Model](https://github.com/rdkcentral/rdk-halif-aidl/wiki/Whitepaper:-The-Brick-Model-%E2%80%94-how-the-RDK-stack-is-built,-versioned,-tested-and-released) | The same build, version and release story for product and programme readers. |
