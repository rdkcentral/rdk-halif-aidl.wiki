# RDK HAL AIDL Interface

RDK-HALIF-AIDL is an open-source framework that standardises hardware abstraction layers using
Android AIDL. It provides a structured, IPC-driven interface for communication between system
components and hardware devices.

Designed for embedded platforms, RDK-HALIF-AIDL supports efficient hardware interaction, modular
development, and interoperability with Android-based ecosystems.

## Documentation

| | |
|---|---|
| [Documentation site](https://rdkcentral.github.io/rdk-halif-aidl/) | The published documentation set. The link always resolves to the latest released version. |
| [`docs/` on `develop`](https://github.com/rdkcentral/rdk-halif-aidl/tree/develop/docs) | The source of truth. Use this when the published site is behind the repository. |
| [Building the interfaces](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/docs/introduction/interface_generation.md) | How to generate and build the interfaces. |

Where the published site and the repository disagree, the repository is correct.

## Start here

| | |
|---|---|
| [Whitepaper: The Brick Model](https://github.com/rdkcentral/rdk-halif-aidl/wiki/Whitepaper:-The-Brick-Model-%E2%80%94-how-the-RDK-stack-is-built,-versioned,-tested-and-released) | How the stack is built, versioned, tested and released, told in pictures. Written for product and programme readers — no engineering background assumed. |
| [Whitepaper: Backwards Compatibility](https://github.com/rdkcentral/rdk-halif-aidl/wiki/Whitepaper:-Backwards-Compatibility-%E2%80%94-the-promise,-the-cost,-and-the-platform-decision) | What our interface contracts promise and what that costs. Written for product and programme readers — no engineering background assumed. |
| [HAL Delivery & Versioning SOP](https://rdkcentral.github.io/rdk-halif-aidl/governance/versioning-sop/) | How components are structured, versioned and released. |
| [Release 0.24.0: Release Notes Action List](https://github.com/rdkcentral/rdk-halif-aidl/wiki/Release-0.24.0:-Release-Notes-Action-List) | What the 0.24.0 release notes must tell people who upgrade. Add to it as PRs merge. |
| [HAL Version Use Cases](https://github.com/rdkcentral/rdk-halif-aidl/wiki/HAL-Version-Use-Cases) | Every MW/vendor version pairing, per layer and per platform, and whether it works, and the requirements behind them. One diagram per case. |
| [Requirements: Development Environment for AIDL-Based HALs](https://github.com/rdkcentral/rdk-halif-aidl/wiki/Requirements:-Development-Environment-for-AIDL%E2%80%90Based-HALs) | What the environment for defining, versioning, implementing and consuming the HALs must provide. |
| [Requirements Compliance](https://github.com/rdkcentral/rdk-halif-aidl/wiki/Requirements-Compliance:-Development-Environment-for-AIDL%E2%80%90Based-HALs) | How rdk-halif-aidl meets each requirement, and which parts the client's build delivers. |

Every page on this wiki is listed in the sidebar.

## Copyright and License

RDK-HALIF-AIDL is Copyright 2024 RDK Management and licensed under the Apache License, Version
2.0. See the LICENSE and NOTICE files in the top-level directory for further details.
