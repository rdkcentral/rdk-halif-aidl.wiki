This document specifies the requirements for a development environment that enables several different stakeholders to consume and to implement a number of Hardware Abstraction Layers (HALs) defined in the Android Interface Definition Language (AIDL).

| Version | Comment |
|---|---|
| 1.0-pre | Initial version |

Compliance of rdk-halif-aidl with these requirements is assessed in [Requirements Compliance: Development Environment for AIDL-Based HALs](https://github.com/rdkcentral/rdk-halif-aidl/wiki/Requirements-Compliance:-Development-Environment-for-AIDL%E2%80%90Based-HALs).

## 1 Scope and Purpose

This document defines the requirements for the development environment around a set of Hardware Abstraction Layers that are specified in the Android Interface Definition Language. The development environment covers everything that is needed to define, version, distribute, implement, and consume these interfaces, from the first draft of a definition up to its use in a product image.

Several groups of stakeholders work with this environment. The owners of a HAL definition specify and evolve the interface itself. The owners of a service implementation provide the functionality behind such a definition, and the owners of a client implementation use that functionality. Product integration assembles the resulting components into images. Each group has to be able to work at its own pace, and the results still have to fit together.

The requirements that follow address four concerns that arise from this setup. The first is the lifecycle of a HAL definition, which separates the pre-V1 phase, in which a definition can still change incompatibly, from the frozen versions from V1 onwards, which are bound by the Android compatibility rules. The second is the identification of interface versions, so that stakeholders can state precisely what they develop against, including the pinning of a baseline that fixes one version per definition. The third is component development, which has to be possible in isolation and has to be followed by integration into a common build. The fourth is the protection of product images against interface versions that are not yet stable, together with the role that a software release consisting of frozen versions only plays as the starting point of the next development cycle.

The requirements describe properties of the development environment, not of any individual product. Each requirement is stated in a single, testable form, so that an implementation of the development environment can be checked against it. The choice of concrete tooling, the internal design of the individual HAL definitions, the functional content of the client and service implementations, and the decision which HAL definitions a software release covers are out of scope.

## 2 Requirements

This section translates the scope described above into numbered, testable requirements, grouped by concern. The keywords used to express the strength of each requirement are defined first.

### 2.1 Requirement Keywords

The key words **MUST**, **MUST NOT**, **REQUIRED**, **SHALL**, **SHALL NOT**, **SHOULD**, **SHOULD NOT**, **RECOMMENDED**, **MAY**, and **OPTIONAL** in this document are to be interpreted as described in RFC 2119 (Bradner 1997) and RFC 8174 (Leiba 2017) when, and only when, they appear in all capitals, as shown here.

### 2.2 HAL Definition Lifecycle

The requirements in this group describe how the individual HAL definitions evolve over time and how their lifecycles relate to each other.

#### REQ-LIF-1

Each HAL definition **MUST** be developed, versioned, and released independently of every other HAL definition. Progressing one HAL definition **MUST NOT** require that unrelated HAL definitions are modified, re-released, or held at a common version. Consequently, the individual HAL definitions **MUST** be able to advance at different speeds and to reach different maturity levels at any point in time.

#### REQ-LIF-2

Every pre-V1 revision of a HAL definition **MUST** carry an explicit version identifier. That identifier **MUST** be short, unambiguous, and directly quotable, so that it can be communicated to stakeholders in plain text, for example in release notes, issue trackers, or e-mail. Referring to such a revision only by a source-control commit identifier or only by the AIDL version `current` does not satisfy this requirement.

The identifier **MUST** carry semantics and **MUST** therefore consist of a major, a minor, and a bugfix number. The major number **MUST** be incremented when a revision changes the definition in a way that is not backward compatible, so that component owners know that they have to adapt their implementation when they move to that revision. The minor number **MUST** be incremented when a revision only extends the definition in a backward compatible manner, so that existing implementations keep working unchanged. The bugfix number **MUST** be incremented when a revision requires no change in a consumer at all, for example when it only updates the documentation of the definition without altering the semantics that the definition guarantees. This three-number scheme is inspired by semantic versioning (Preston-Werner 2013).

#### REQ-LIF-3

Pre-V1 revisions of a HAL definition **MAY** break backward compatibility. Neither source nor binary compatibility between two consecutive pre-V1 revisions is **REQUIRED**, so existing methods, types, and constants **MAY** be changed or removed. Consumers of a pre-V1 revision therefore have to expect that they need to adapt their code when they move to a later revision.

Although the rule above permits a breaking change, the owner of a HAL definition avoids one wherever a backward compatible alternative achieves the same result. Every break forces each client and service implementation that already uses the definition to be adapted, and that effort grows with the number of consumers and with the age of the revision they work against. Extending a definition instead of altering it, and collecting several intended breaks into a single revision, keep that effort low. The permission above exists so that a definition can still be corrected while it is pre-V1, not so that it is changed without need.

#### REQ-LIF-4

From the first frozen version, that is from V1 onwards, a HAL definition **MUST** follow the backward compatibility rules that Android defines for stable AIDL interfaces (Android Open Source Project n.d.). A version that has been frozen **MUST NOT** be modified afterwards. Every subsequent version **MUST** stay backward compatible with all preceding versions, which restricts changes to those that AIDL permits, such as appending new methods with new transaction identifiers or appending new fields to existing parcelables. A change that cannot be expressed in a backward compatible way **MUST** be introduced as a separate, newly named interface instead of by altering an existing one.

#### REQ-LIF-5

As long as HAL definitions are still pre-V1, the development environment **MUST** provide a mechanism that pins a set of HAL definitions to a fixed combination of their versions, called a build baseline. A build baseline **MUST** be identifiable and reproducible, so that every stakeholder who refers to the same one obtains exactly the same HAL definitions. Client and service implementations **MUST** be able to declare the build baseline they are built against. This allows compatible client and service implementations to be developed and integrated while the definitions themselves are still changing.

A build baseline fixes the versions for the common build, but it does not tie the component owners to a common pace between two of them. When the development environment moves from one build baseline to the next, the owner of a client or service implementation still selects, on its own and at its own point in time, the version of the HAL definition that the component is developed against in isolation, as described in REQ-CMP-1. Only the integration into the common build of REQ-CMP-2 uses the versions that the baseline pins, so the independent progression of the individual HAL definitions stated in REQ-LIF-1 is retained.

Fixing the definitions does not fix the implementations. Within one build baseline the layers that carry the client and service implementations, for example the vendor layer and the middleware layer, can be released as often as their owners need. Every one of those releases is built against the same pinned definition versions, so the interfaces stay identical while the code behind them keeps evolving in the usual iterative manner. A build baseline is a fixed point of reference for the interfaces, not a stop to the development around them.

### 2.3 Component Development

The requirements in this group describe how the owner of a client or service implementation works with the HAL definitions that the component depends on.

#### REQ-CMP-1

The owner of a client or service implementation of a HAL definition **MUST** be able to develop that component in isolation against one selected version of that definition. Building, running, and testing the component **MUST** be possible without a full product build and without the presence of the components on the other side of the interface or of components belonging to unrelated HAL definitions. The selected version **MUST** be chosen by the component owner and **MUST** remain in effect until the component owner selects a different one.

#### REQ-CMP-2

The owner of a client or service implementation **MUST** make that component consumable by the common build that the development environment runs for a build baseline. Consumable means that three conditions hold at the same time. First, the component owner **MUST** designate the revision of the component that belongs to that build baseline, and that revision **MUST** be observable to every stakeholder who uses the baseline, including after the development of the component has progressed beyond it. Second, the designated revision **MUST** build against the HAL definition versions that the build baseline pins, without any change that exists only in the environment of the component owner. Third, the component **MUST** be described and packaged such that the build system that assembles the product images, for example a Yocto-based build, can fetch, build (if needed), and install it without manual intervention.

A component owner **SHOULD** contribute the component to a build baseline as early as the state of the component permits, and **SHOULD** contribute it to as many build baselines as possible from that point on. Only a complete image shows whether the client and service implementations of all involved HAL definitions work together, so every build baseline that a component is missing from is a build baseline in which that evidence cannot be obtained. Developing in isolation as described in REQ-CMP-1 stays available at any time and prepares this step; the designated revision and the current state of development do not have to be identical.

### 2.4 Product Builds

The requirements in this group describe which versions of the HAL definitions may enter the builds that produce product images.

#### REQ-PRD-1

Including pre-V1 HAL definitions in an image **MUST** be an explicit choice of the person who starts the build. The development environment **MUST** offer an option for that choice, and that option **MUST** be disabled by default, so that an image built from the mainline branch, for example `develop`, without any further argument contains no pre-V1 definition. A build that nobody starts by hand, for example one triggered by a continuous integration system, therefore never makes that choice.

As long as the option is disabled, the image **MUST NOT** contain any pre-V1 version of a HAL definition, and it **MUST NOT** contain any component that needs such a version in order to be built or to run. Components that depend only on V1 or later versions are not affected by this exclusion.

When the option is enabled, the build **MUST** default to a fixed build baseline, so that the resulting image is reproducible, and that image **MUST** be used for component development purposes only. This keeps pre-V1 versions, which can change incompatibly at any time, out of every image whose creator did not ask for them.

#### Outlook on Software Releases

The two requirements in this subsection are not relevant yet. They take effect only once the HAL definitions have reached their first frozen version and a software release has been published that contains them, so nothing in the development environment has to satisfy them today. They are stated here to show that the preceding requirements do not have to be replaced at that point. The same build baselines, the same development in isolation, and the same common build carry over; what changes is which versions are pinned and who may use the resulting images.

**REQ-PRD-2-OUTLOOK** Once every HAL definition that is in the scope of a software release has reached a frozen version and these versions are published together as part of that release, for example RDK 10, the development environment **MUST** record the resulting combination as a release baseline. A release baseline **MUST** pin exactly one frozen version of each HAL definition in that scope, **MUST** carry the identifier of the software release it belongs to, and **MUST** be immutable, so that it denotes the same set of definitions whenever it is referred to later.

Builds that produce production images **MUST** be based on a release baseline. Because a release baseline contains frozen versions only, such builds meet the exclusion of REQ-PRD-1 without anyone having to make a choice.

**REQ-PRD-3-OUTLOOK** The development environment **MUST** support the step from one release baseline to the next, for example from RDK 10 to RDK 11, with the same workflow that it provides while definitions are still pre-V1. In this phase the HAL definitions **MUST** be developed through a sequence of build baselines as described in REQ-LIF-5, and component owners **MUST** be able to work against those build baselines as described in REQ-CMP-1 and REQ-CMP-2. The number of build baselines that the step takes **MUST NOT** be fixed in advance, because more than one of them is normally needed before the next release baseline is reached.

A revision that is still under development **MUST** carry an explicit version identifier as required by REQ-LIF-2, and **MUST NOT** enter an image whose build has not explicitly enabled it, under the same exclusion that REQ-PRD-1 states for pre-V1 versions. For a HAL definition that has already reached V1, such a revision **MUST** observe the backward compatibility rules of REQ-LIF-4. The freedom to break compatibility that REQ-LIF-3 grants applies only to a HAL definition that is introduced in this phase and has not reached V1 yet.

## 3 Appendix

### 3.1 Glossary

| Term | Definition |
|---|---|
| **AIDL** (Android Interface Definition Language) | The interface definition language used by Android to declare the programming interface that a client and a service agree upon in order to communicate with each other via inter-process communication. |
| **HAL** (Hardware Abstraction Layer) | A layer that defines a standard interface between hardware-specific implementations and the software that uses them, so that the software does not depend on the details of a particular hardware implementation. |
| **Frozen Version** | A released, immutable revision of an AIDL interface, that is V1 or later. Once frozen, the interface of that version can no longer be changed; further changes have to go into a new version. Work in progress that has not reached this state is addressed by the AIDL version `current`. This document uses the term only in this AIDL-specific sense and calls every revision before V1 pre-V1 instead. |
| **Baseline** | A named, reproducible combination that pins one specific version of each HAL definition. Stakeholders refer to a baseline in order to develop against an identical set of interface definitions. Every baseline is either a build baseline or a release baseline. |
| **Build Baseline** | A baseline that pins pre-V1 revisions, so that client and service implementations can be developed and integrated while the definitions are still changing. It is the working unit before the first release baseline and between two of them. |
| **Release Baseline** | A baseline in which every HAL definition in the scope of a software release is pinned to a frozen version, and which is published as part of that release, for example RDK 10. It is the basis for production images and the starting point of the next development cycle. |

### 3.2 Open Questions

- Should REQ-PRD-1 be generalised from pre-V1 versions to every revision that is still under development? Between two release baselines the in-progress revisions of a definition that has already reached V1 raise the same concern, which REQ-PRD-3-OUTLOOK currently has to state separately.

### Bibliography

- Android Open Source Project. n.d. "AIDL Backward Compatibility." Accessed September 30, 2026. <https://source.android.com/docs/core/architecture/aidl/aidl-backed-interfaces>.
- Bradner, S. 1997. *Key Words for Use in RFCs to Indicate Requirement Levels.* <https://doi.org/10.17487/RFC2119>.
- Leiba, B. 2017. *Ambiguity of Uppercase vs. Lowercase in RFC 2119 Key Words.* <https://doi.org/10.17487/RFC8174>.
- Preston-Werner, T. 2013. "Semantic Versioning 2.0.0." <https://semver.org/spec/v2.0.0.html>.
