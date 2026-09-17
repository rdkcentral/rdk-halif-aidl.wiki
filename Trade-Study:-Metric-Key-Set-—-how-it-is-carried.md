# Trade Study: Metric Key Set — how it is carried

- **Type**: Trade Study
- **Audience**: Architecture and engineering. Product and programme readers welcome
- **Purpose**: To set out the ways a metric key set can be carried by an interface that will be
  frozen, what each one costs once it is, and the decisions the group is asked to take before the
  metrics surface lands

A metrics interface carries a **vocabulary** — the list of figures a component measures — rather
than a capability. A capability set is settled once the hardware is understood. A vocabulary keeps
moving for as long as anything downstream asks new questions of the data, and that difference is
what decides where the vocabulary should live.

---

**Decision required.** Whether `getMetrics()` freezes taking a generated enum array or an
identifier array. AIDL has no method overloading and no parameter-type evolution, so whichever type
is frozen is the type for the life of the interface. The surface is unmerged and no released
version carries it, so the decision is open until the branch lands.

---

## What the interface carries today

The metrics types module carries no service, no manager and no vocabulary. Every figure crosses as
a derived identifier with a status beside it, inside a fixed envelope.

```mermaid
flowchart LR
    SNAP["<b>MetricSnapshot</b><br/>timestampNs — one latching instant"]
    GRP["<b>MetricGroup</b><br/>id — which element"]
    ATT["attributes<br/>which thing was measured"]
    VAL["values<br/>what was measured"]
    MV["<b>MetricValue</b><br/>id · value · status"]
    EV["<b>MetricEvent</b><br/>timestampNs · eventId"]
    SNAP --> GRP
    GRP --> ATT
    GRP --> VAL
    ATT --> MV
    VAL --> MV
    EV --> MV
    style SNAP fill:#FCF3CF,color:#1a1a1a,stroke:#8a6d1f
    style GRP fill:#FCF3CF,color:#1a1a1a,stroke:#8a6d1f
    style EV fill:#FCF3CF,color:#1a1a1a,stroke:#8a6d1f
    style ATT fill:#EAECEE,color:#1a1a1a,stroke:#7b7d7d
    style VAL fill:#EAECEE,color:#1a1a1a,stroke:#7b7d7d
    style MV fill:#ABEBC6,color:#1a1a1a,stroke:#1e7a4d
```

Four consequences follow.

- **Adding a figure adds no member to any parcelable.** The envelope is fixed so the contents can
  be free, and a consumer walks a group without code written for that particular element.
- **Identity is derived, not allocated.** The identifier is a truncated hash over the composed path
  with the unit and, for a value, the kind. Nothing consults a registry, so two layers reach the
  same identifier for the same figure without co-ordinating, and a product serving microseconds
  where the declaration says milliseconds yields a different identifier rather than a figure
  quietly wrong by a factor of a thousand.
- **Capability is answered per value.** `NOT_SUPPORTED` is a property of the implementation,
  `NOT_AVAILABLE` a property of the moment, and both ride the value rather than needing a separate
  query.
- **Ownership follows production.** Each component declares the keys for the values it measures and
  the metrics module declares none, so a new decoder figure is a change to the decoder's own
  vocabulary.

**One place in the interface still names a vocabulary.** Five interfaces declare
`getMetrics(in @nullable Metric[] metrics)`, where `Metric` is an enum the generator writes into the
component's own AIDL source directory. A vocabulary revision therefore changes the interface's
source set, and nothing measures that only because the working version carries no frozen hash.

**The recommended call does not use it.** Passing null asks for everything the resource serves, and
the contract names that as the call a consumer polling at a cadence should use: one round trip, one
sampling instant, figures the product cannot measure simply absent. The enum exists so a caller can
name a subset instead, and the reason to name rather than filter client-side is that a named key the
product cannot measure comes back `NOT_SUPPORTED`. An identifier array preserves that exactly.

The coupling is **formal rather than functional** — a selector on one method, optional at the call
site, consumed by nothing in the data path. At the freeze it becomes permanent.

---

## Options

**A — Freeze with the selector enum.** `getMetrics()` keeps `Metric[]`. A new key regenerates a file
inside the interface's source set, so once the version freezes the vocabulary and the interface move
together. This is the default if nothing is decided.

**B — The Android atom pattern.** One generic `oneway` carrier, the vocabulary in `.proto` files
outside every interface, and a field's identity given by its position in the message. Selection,
aggregation and bucketing are decided downstream by configuration pushed to the collector at
runtime.

**C — Freeze with an identifier array.** `getMetrics()` takes `long[]`. Callers name keys with the
generated `static const int64_t` constants, exactly as they name them with enumerators today. Once
no signature names the enum, the generator stops emitting it and a vocabulary revision touches no
interface file.

---

## How a figure reaches a product

What decides the cost is how many parties must act before the figure exists on a product that needs
it, and whether any of them is electing an interface migration to deliver it.

**Under A, a figure lands in a new interface version and a vendor picks it up by migrating.**
Migration is all or nothing: taking one counter means taking every other change in that version, on
that vendor's schedule and against that vendor's risk appetite. The platform can require the figure.
It cannot require the migration. Availability across the estate is the union of several independent
decisions with no date attached, and the middleware carries a mixed estate for as long as that
takes.

**Under C, the vocabulary is published and a vendor adopts a published revision.** A revision
releases on its own cadence as a directory carrying the declaration and its generated header,
committed. A vendor runs no generator: it selects the revision it builds against and compiles
against the header as published, so every implementation of that revision compiles against the same
bytes. Implementing the counter is an internal change inside a release the vendor was shipping
anyway.

**Producer and consumer select independently, which is what the floor is for.**

```mermaid
flowchart TB
    ARCH["<b>Published vocabulary</b><br/>revisions, each carrying its<br/>declaration and generated header"]
    R11["revision 1.1.0"]
    R13["revision 1.3.0"]
    ARCH --> R11
    ARCH --> R13
    VEN["<b>Vendor</b> builds against 1.1.0<br/>no generator run<br/>interface version unchanged"]
    CON["<b>Consumer</b> builds against 1.3.0<br/>names identifiers from 1.3.0"]
    R11 --> VEN
    R13 --> CON
    CON -->|"names a 1.3.0 key"| ANS
    VEN -->|"serves 1.1.0"| ANS
    ANS["<b>answered per value</b><br/>SUPPORTED where served<br/>NOT_SUPPORTED where not"]
    style ARCH fill:#FCF3CF,color:#1a1a1a,stroke:#8a6d1f
    style R11 fill:#EAECEE,color:#1a1a1a,stroke:#7b7d7d
    style R13 fill:#EAECEE,color:#1a1a1a,stroke:#7b7d7d
    style VEN fill:#FDEBD0,color:#1a1a1a,stroke:#b9770e
    style CON fill:#D6EAF8,color:#1a1a1a,stroke:#1f618d
    style ANS fill:#ABEBC6,color:#1a1a1a,stroke:#1e7a4d
```

Neither side waits for the other and neither side needs a toolchain, because the interface names a
vocabulary floor rather than a pin. Availability is bounded by whether the vendor implemented the
counter.

**Backwards compatibility answers disruption, not availability.** A version bump breaks nobody,
which is true and is a different problem. A figure required by a date is needed on that date. The
property that makes adoption safe — a vendor moves when it chooses — is the property that makes
availability unpredictable.

### What the Android history measures

**The interface went from ten methods to one.** The HIDL `android.frameworks.stats@1.0::IStats`
declared ten `oneway` methods — nine named for particular events, plus a generic carrier:

```
reportSpeakerImpedance      reportBatteryHealthSnapshot    reportUsbPortOverheatEvent
reportHardwareFailed        reportSlowIo                   reportSpeechDspStat
reportPhysicalDropDetected  reportBatteryCausedShutdown    reportChargeCycles
                            reportVendorAtom
```

Each of the nine pulled its own parcelable and its own enumerations into an interface every device
implements, so a device with no speaker still implemented `reportSpeakerImpedance`. The AIDL
rewrite kept one method:

```aidl
@VintfStability
interface IStats {
    oneway void reportVendorAtom(in VendorAtom vendorAtom);
}
```

The nine typed methods were dropped and the events they carried became ordinary atoms in a
vocabulary outside the interface.

**The vocabulary lives in one directory per producing module.** Three units carry across, and the
rest of this section uses them.

| Unit | In Android | In a key-value declaration |
|---|---|---|
| **Event kind** — a declared kind of occurrence | a pushed atom | an `events:` entry |
| **Field** — one datum an occurrence carries | a field in that atom's message | an attribute or value on the event |
| **Key** — a polled value | a field on a pulled atom | a `keys:` entry |

Six Android modules cover the ground an A/V HAL covers, so they are the set to hold against an A/V
declaration rather than the platform total.

| Android module | Event kinds 2023 | Event kinds 2026 | Fields 2023 | Fields 2026 |
|---|---|---|---|---|
| `media` | 5 | 19 | 73 | 233 |
| `audioproxy` | 0 | 7 | 0 | 17 |
| `display` | 1 | 9 | 5 | 85 |
| `hdmi` | 2 | 3 | 8 | 13 |
| `tv` | 2 | 2 | 12 | 12 |
| `camera` | 0 | 1 | 0 | 5 |
| **Total** | **10** | **41** | **98** | **365** |

Those six declare no pulled atoms at all, so they carry no keys. Android's A/V vocabulary is
entirely event-driven and holds state as fields inside events. An A/V declaration of six components
currently holds 51 keys, 10 event kinds and 16 fields on those events — the same domain modelled the
other way up, and 77 declared items against Android's 406.

Android's set went from 108 declared items to 406 across twenty-seven months while the interface
carrying it did not change. Its module boundaries are not drawn where ours are, so this is an
analogue rather than a forecast.

### How often the vocabulary moves

**The unit that matters is the declared item.** Under A the selector enums are generated from the
declaration — one for keys, one for event kinds, one for event attributes — and all of them land in
the interface's source set, so adding a key, an event kind or a field alike regenerates a file the
interface compiles.

Distinct occasions on which those six modules changed, counted as commits touching those
directories:

| Year | Occasions the vocabulary moved | Distinct months in which it moved |
|---|---|---|
| 2023 | 26 | 8 |
| 2024 | 9 | 4 |
| 2025 | 37 | 10 |

Read against a tolerance for delay, that gives:

| If a required figure may wait | Interface releases a year under A | Under C |
|---|---|---|
| not at all | 24 | 0 |
| up to a month | 7 | 0 |
| up to a quarter | 4 — the cap | 0 |

Under A each occasion that cannot wait is an interface release, and each release is then a migration
decision for every vendor carrying the requirement. Under C the count is zero on every row, because
a vocabulary revision is not an interface release.

The middle row is the one that does not collapse. The vocabulary moved in eight, four and ten
distinct months of those three years, so even a month of tolerance leaves roughly seven interface
releases a year, each carrying whatever else is in the version.

Two things bound the measurement rather than extend it. Android's set is five times the size of an
A/V declaration, so its absolute rate does not transfer. And it grew 3.8 times across the window,
which is build-out rather than steady state.

---

## The same mechanism above the HAL

A field is a name, a type, a unit, a kind and an identifier derived from those, none of which is
specific to a vendor boundary. The identifier is derived from the composed path rather than
allocated by whoever declares it, so the same figure carries the same identifier at every layer
that handles it.

```mermaid
flowchart LR
    DRV["<b>Driver</b><br/>declares and measures"]
    HAL["<b>Vendor HAL</b><br/>getMetrics"]
    MW["<b>Middleware</b><br/>session state, denominators"]
    AGG["<b>Aggregation</b><br/>derives reportable events"]
    EXP["<b>Export</b><br/>telemetry, diagnostics, test"]
    DRV --> HAL --> MW --> AGG --> EXP
    ID["one derived identifier<br/>name · unit · kind<br/>unchanged at every crossing"]
    ID -.-> HAL
    ID -.-> MW
    ID -.-> AGG
    style DRV fill:#FDEBD0,color:#1a1a1a,stroke:#b9770e
    style HAL fill:#FCF3CF,color:#1a1a1a,stroke:#8a6d1f
    style MW fill:#D5F5E3,color:#1a1a1a,stroke:#1e7a4d
    style AGG fill:#D5F5E3,color:#1a1a1a,stroke:#1e7a4d
    style EXP fill:#D6EAF8,color:#1a1a1a,stroke:#1f618d
    style ID fill:#ABEBC6,color:#1a1a1a,stroke:#1e7a4d
```

A reportable event is usually assembled above the HAL rather than at it, so a figure crosses at
least two boundaries before it becomes a payload. A figure that changes name or unit at a boundary
has its provenance re-established at every release.

Whether an ingestion layer takes the same declaration as its input belongs to whoever owns one. The
claim here does not depend on any particular one existing: a declared, discoverable field set is
what any ingestion layer needs of its sources, because a wildcard read over a path space only works
where the namespace is declared.

---

## Criteria

1. **Getting a figure onto the products that need it.** How many parties must act, and whether any
   of them is choosing an interface migration to deliver it.
2. **Cost to change now.** One-off, and the window closes at the freeze.
3. **Cross-layer identity and capability variance.** Does a figure mean the same at each layer, and
   can a product say it does not serve one?
4. **Hot-path cost.** The first ground on which enums were chosen.
5. **Compile-time safety and testability.** The second.
6. **Runtime capture control.** Can a product carry more during a development cycle without an
   interface change?

Criteria 1 and 2 are the trade. Criteria 4 and 5 are the stated objection. Criterion 3 is where an
estate with several silicon vendors differs from Android's. Criterion 6 is where option C is
weakest.

---

## Effort

| Option | Effort | What the estimate includes and excludes |
|---|---|---|
| **A** | None now | Excludes every later addition. Once frozen, each one regenerates a file the interface compiles. |
| **B** | Large, not scoped here | A carrier method, a proto toolchain, a collector with runtime config push, and a per-vendor identifier range. Excludes cross-layer identity, which the model does not provide. |
| **C step 1 — before merge** | **An edit to the unmerged branch** | `Metric[]` to `long[]` on the five interfaces that carry it. No frozen version carries `getMetrics` or any generated `Metric` enum: the whole surface sits in `current/`, which holds no hash. The wire format is unchanged because the enum is already long-backed, so callers keep naming keys by generated constant. |
| **C step 2 — same branch** | Delete a generator branch | Stop emitting the selector enum. Nothing in the data path consumes it. |
| **C step 3 — later** | Medium, deferrable | Read the vocabulary floor in tooling, run the generator in continuous integration, scoped subscription, declared delivery, batched push. |

---

## Comparison

| | **A — selector enum frozen** | **B — Android atoms** | **C — identifier array** |
|---|---|---|---|
| **Getting a figure onto the products that need it** | A file the interface compiles regenerates, so a frozen version cannot absorb it. Each vendor then elects whether to migrate, and migration carries every other change in that version. | A proto edit. No interface file moves, no hash, no version cut. | A revision publishes with its header committed. A vendor selects it and implements the counter inside a release it was already shipping, with no interface migration and no generator to run. Consumers select their revision separately. |
| **Cost to change now** | None. | Large. | An edit to a branch that has not merged. Nothing is frozen and nothing has shipped, so there is no compatibility cost. After the freeze the same outcome needs a second method beside the first, permanently. |
| **Cross-layer identity and capability variance** | Derived and per-value. | **Fails.** Identity is positional and meaning lives only in the producer's proto, which is why vendor atoms are opaque to any tool without that file. An atom never reported is indistinguishable from one that does not exist. | Derived and per-value. |
| **Hot-path cost** | Identical. The polling call passes null and names nothing. | A positional index. | Identical. |
| **Compile-time safety and testability** | A generated enumerator per key, committed inside the frozen interface version. Comparing two vocabulary states means comparing two interface versions, so a vocabulary change and an ABI change diff as one thing. | None in the payload. No unit, no scale, no range, and summability asserted by the registrant and checked by nobody. | A generated constant per key, and a frozen revision commits its header as a frozen interface version commits its bindings. Compatibility between two revisions is a diff of committed bytes, scoped to the vocabulary. |
| **Runtime capture control** | Selection at read time and a declared per-element cadence. | **Strongest.** Matchers, predicates, metric kinds, bucketing and alerts, all pushed as configuration. | The same as A. Filtering before serialisation is designed, not built. |

Four rows do not separate A from C. The identity model, the hot path and the capability answer are
what a declared vocabulary asks for under either signature, and neither option carries a
compatibility cost today because neither has shipped. Two rows separate them. One is the ongoing
cost of getting a figure onto products. The other is testability, which differs in kind rather than
degree: both commit their generated output, and what differs is whether a vocabulary comparison is
scoped to the vocabulary or arrives inside an interface version.

---

## What the choice turns on

**Neither ground on which enums were chosen separates the options.** The polling call names nothing,
so the hot path is byte-identical under either signature. A generated constant and a generated
enumerator are both compile-time artefacts, and both fail the build on a name the pinned revision
does not carry.

**The case for A, as its proponents put it.** The interface maintains backwards compatibility and
runs on its own cadence, so a version bump breaks nobody and a vendor adopts only when a product
requires it. An enumerator is the natural way to express a closed set in an interface language, it
reads better at a call site than a hashed constant, and it lets a reviewer see the vocabulary in the
interface rather than having to find the file beside it. The existing entries are stable, are
declared across nine components and anchor imminent test-suite work. A declared vocabulary is itself
a normative artefact whose additions are reviewed, so the alternative is not free. And single
responsibility argues that a module's contract should state what that module serves, in its own
interface, rather than deferring it to a file alongside.

**The case for C, as its proponents put it.** The selector is the last thing in the interface that
names a vocabulary, it is optional at the call site, and nothing in the data path consumes it, so
freezing it fixes a coupling that carries no function. A vocabulary revision then releases on its
own cadence with its header committed, a vendor adopts by selecting a revision rather than migrating
an interface, and a consumer selects independently against the floor. A figure required by a date
then reaches a product through a counter added to a release the vendor was shipping anyway, rather
than through that vendor's decision to migrate.

**What is fixed regardless of the choice.** AIDL has no method overloading and no parameter-type
evolution, so the parameter type frozen is the type for the life of the interface. The surface is not
frozen: no released version carries `getMetrics`. Both options are therefore available now, one as no
edit and the other as an edit to an unmerged branch. After the freeze the second becomes a second
method beside the first, permanently. The asymmetry is a property of AIDL rather than a judgement
about the data.

---

## Decisions requested

1. **Decide what the read parameter freezes as** — a generated enum or an identifier array. The
   window closes when the surface freezes, and after that the same outcome costs a second method
   living beside the first for the life of the interface.
2. **If the identifier array is chosen, agree that the generator stops emitting the enum.** Moving
   the signature and continuing to emit it pays the cost without delivering the property.
3. **Agree a tolerance for how long a required figure may wait.** That tolerance, not the rate of
   change, is what sets the interface release count under option A.
4. **Decide whether the selector has a job the identifier does not do.** A generated switch a vendor
   must exhaust would be one. If it has one, option A is right.

---

## Open items

| # | Item |
|---|---|
| 1 | The capture control available today is selection at read time and a declared cadence. Filtering before serialisation is designed, not built. |
| 2 | The vocabulary floor each component declares is configuration no tool reads, and the generator runs in no continuous-integration job. |
| 3 | A feature profile names the vocabulary revision it was written against but is not validated against it. |
| 4 | A frozen interface version carries `interface.yaml` but no `kvc` block, so it does not record which vocabulary revision it requires. The floor is declared in `current/` only. |
| 5 | The pull-request body and the module documentation name four accessors where the interfaces carry one. |
| 6 | The declarations and the floor carry two positions today rather than three, so the patch position has nowhere to record a documentation-only revision. |

---

## Appendix A — adding a figure, step by step

A requirement calls for a new figure at the sink, counting frames dropped because their presentation
deadline had passed.

**Common to both options.** The figure is specified, typed, given its unit and kind, and traced to
its requirement. A key is added to the component's vocabulary and the identifier is derived from the
composed path with the unit and kind. No parcelable gains a member. The vendor that measures it
implements the counter. A product that does not measure it answers `NOT_SUPPORTED` on that value if a
caller names it, and omits it if the caller passed null.

**Under A, once the version is frozen.**

1. The selector enum regenerates into the path the interface declares as its sources, so the
   interface has changed.
2. A frozen version cannot absorb it, so a new interface version directory is cut and the interface
   copied forward.
3. The change goes through interface governance.
4. Each vendor decides whether to migrate. The decision sits on that vendor's release train rather
   than on the date the figure is needed, and migration is all or nothing, so taking this figure
   means taking every other change in the version.
5. The middleware carries code for both versions while products on the old one remain in the field.
6. The test suite gains a version-scoped increment.
7. Every layer above tracks which product carries which interface version.

```mermaid
flowchart TB
    DECL["figure declared<br/>key added to the vocabulary"]
    GEN["selector enum regenerates<br/>into the interface source set"]
    NEWV["<b>new interface version</b><br/>frozen one cannot absorb it<br/>interface copied forward"]
    GOV["interface governance"]
    VA["Vendor A — migrate?<br/>takes the whole version"]
    VB["Vendor B — migrate?<br/>takes the whole version"]
    VC["Vendor C — migrate?<br/>takes the whole version"]
    MW["middleware carries<br/>both versions"]
    TS["test suite gains a<br/>version increment"]
    TRK["layers above track<br/>a version per product"]
    PROD["figure on a product"]
    DECL --> GEN --> NEWV --> GOV
    GOV --> VA --> PROD
    GOV --> VB --> PROD
    GOV --> VC --> PROD
    GOV --> MW
    GOV --> TS
    GOV --> TRK
    style DECL fill:#FCF3CF,color:#1a1a1a,stroke:#8a6d1f
    style GEN fill:#FADBD8,color:#1a1a1a,stroke:#922b21
    style NEWV fill:#F5B7B1,color:#1a1a1a,stroke:#922b21
    style GOV fill:#F5B7B1,color:#1a1a1a,stroke:#922b21
    style VA fill:#FDEBD0,color:#1a1a1a,stroke:#b9770e
    style VB fill:#FDEBD0,color:#1a1a1a,stroke:#b9770e
    style VC fill:#FDEBD0,color:#1a1a1a,stroke:#b9770e
    style MW fill:#D6EAF8,color:#1a1a1a,stroke:#1f618d
    style TS fill:#D6EAF8,color:#1a1a1a,stroke:#1f618d
    style TRK fill:#D6EAF8,color:#1a1a1a,stroke:#1f618d
    style PROD fill:#ABEBC6,color:#1a1a1a,stroke:#1e7a4d
```

**Under C.**

1. The vocabulary revision publishes as a directory beside the interface versions, carrying the
   declaration and its generated header. No interface file changes, no frozen hash moves, no
   interface version is cut.
2. The change goes through vocabulary review.
3. The vendor that measures the figure selects that revision, compiles against the published header,
   implements the counter and ships a driver build. It runs no generator, its interface version does
   not change, and no other vendor does anything.
4. The consumer selects the revision it wants, independently of what any vendor has adopted, and
   names the identifier from the same published header.
5. The test suite binds to the revision the product declares.

```mermaid
flowchart TB
    DECL["figure declared<br/>key added to the vocabulary"]
    REV["<b>vocabulary revision published</b><br/>declaration + generated header, committed<br/>no interface file touched"]
    GOV["vocabulary review"]
    VEN["the vendor that measures it<br/>selects the revision, implements,<br/>ships a build it was already shipping"]
    CON["the consumer<br/>selects its own revision"]
    READ["names the identifier"]
    ANS["answered per value<br/>NOT_SUPPORTED where not served"]
    PROD["figure on a product"]
    NOOP["other vendors: nothing<br/>interface version: unchanged<br/>test suite: binds to the declared revision"]
    DECL --> REV --> GOV
    GOV --> VEN --> PROD
    GOV --> CON --> READ --> ANS
    REV -.-> NOOP
    style DECL fill:#FCF3CF,color:#1a1a1a,stroke:#8a6d1f
    style REV fill:#ABEBC6,color:#1a1a1a,stroke:#1e7a4d
    style GOV fill:#D5F5E3,color:#1a1a1a,stroke:#1e7a4d
    style VEN fill:#FDEBD0,color:#1a1a1a,stroke:#b9770e
    style CON fill:#D6EAF8,color:#1a1a1a,stroke:#1f618d
    style READ fill:#D6EAF8,color:#1a1a1a,stroke:#1f618d
    style ANS fill:#ABEBC6,color:#1a1a1a,stroke:#1e7a4d
    style PROD fill:#ABEBC6,color:#1a1a1a,stroke:#1e7a4d
    style NOOP fill:#EAECEE,color:#1a1a1a,stroke:#7b7d7d
```

The declaration step is shared. What follows it differs: one path reaches a product through a new
interface version and a migration decision per vendor, the other through a build the vendor was
already shipping.

---

## Appendix B — one versioning system, or two

**The objection.** One number answers everything today. A product states its interface version and
that settles what it implements. Separate the key set and there are two numbers, the compatibility
matrix gains a dimension, and every consumer reasons about both.

**The second number already exists.** Each vocabulary carries a version and each component declares
a minimum it requires. What is being decided is whether the interface signature continues to
duplicate what that number states.

**The placement is the mechanism.** A vocabulary sits beside the frozen interface versions, never
inside one.

```text
videosink/
├── metadata.yaml                      component name, current version
│
├── 0.1.0.0/                           an interface release — ABI fixed here
│   ├── .hash                          the frozen hash. this file is what "frozen" means
│   ├── interface.yaml                 imports pinned exactly
│   ├── com/rdk/hal/videosink/*.aidl   the interface
│   ├── include/  src/                 generated bindings, committed
│   ├── hfp-videosink.yaml             what a product declares against it
│   └── docs/
├── 0.2.0.0/                           a second interface release. 0.1.0.0 keeps serving
├── current/                           unfrozen. no .hash, generated output not committed
│   ├── interface.yaml                 imports pinned, and the vocabulary floor named here
│   └── com/rdk/hal/videosink/*.aidl
│
└── kvc/                               the vocabulary. beside the versions, never inside one
    ├── 1.0.0/                         a vocabulary release
    │   ├── videosink.kvc              the declaration
    │   └── include/VideoSinkKeys.h    generated header, committed
    ├── 1.1.0/                         a second vocabulary release. 1.0.0 keeps serving
    │   ├── videosink.kvc
    │   └── include/VideoSinkKeys.h
    └── current/                       unfrozen. header regenerated on build, not committed
        └── videosink.kvc
```

**An interface release** cuts a new `a.b.c.d/` directory, copies the interface forward and writes a
`.hash`. Everything inside is fixed from that moment, and a consumer names it exactly:
`imports: videosink@0.2.0.0`.

**A vocabulary release** creates a new `kvc/x.y.z/` directory holding the declaration and its
generated header. No `a.b.c.d/` directory is touched and no `.hash` moves. A consumer names it as a
floor: `minimum: 1.1.0`.

The two therefore release independently, by construction rather than by process. Today only
`kvc/current/` exists — no vocabulary revision has been published yet, so the mechanism is
described and not exercised.

**The version has three positions**, each defined by the compatibility rule it corresponds to.

| Position | Moves when | Effect on a consumer built against an earlier version in the same major |
|---|---|---|
| **Major** — `2.0.0` | a key is removed, a key's meaning or type changes, or a closed-vocabulary member's meaning or number changes | an identifier it computed may no longer be served, or may now mean something else |
| **Minor** — `1.2.0` | a key, an event kind or a closed-vocabulary member is added | none. Every existing identifier is unchanged, and a key it does not know about it does not name |
| **Patch** — `1.1.3` | documentation only, such as a description or a population rule reworded | none. No identifier moves |

Because an identifier is derived from the composed path together with the unit and the kind,
changing any of those three yields a different identifier rather than the same identifier meaning
something new. That is why a unit change sits in the major position: the old identifier does not
change meaning, it stops being served.

**A floor holds within a major.** `minimum: 1.1.0` is satisfied by 1.1.0, by 1.2.0 and by 1.3.4,
and not by 2.0.0. The major position is therefore where a vocabulary is permitted to break, and an
interface frozen against a `1.x.y` floor needs a new floor to follow the vocabulary past it.

```mermaid
flowchart LR
    subgraph MOD["videosink/"]
        direction TB
        subgraph KVC["kvc/ — the vocabulary"]
            direction TB
            K10["1.0.0<br/>videosink.kvc<br/>include/VideoSinkKeys.h"]
            K11["1.1.0<br/>videosink.kvc<br/>include/VideoSinkKeys.h"]
            KC["current<br/>regenerated on build<br/>not committed"]
        end
        subgraph IFC["interface versions"]
            direction TB
            I1["0.1.0.0<br/>kvc: videosink >= 1.0.0"]
            I2["0.2.0.0<br/>kvc: videosink >= 1.1.0"]
            IC["current"]
        end
    end
    I1 -.->|"floor"| K10
    I2 -.->|"floor"| K11
    style K10 fill:#ABEBC6,color:#1a1a1a,stroke:#1e7a4d
    style K11 fill:#ABEBC6,color:#1a1a1a,stroke:#1e7a4d
    style KC fill:#EAECEE,color:#1a1a1a,stroke:#7b7d7d
    style I1 fill:#FCF3CF,color:#1a1a1a,stroke:#8a6d1f
    style I2 fill:#FCF3CF,color:#1a1a1a,stroke:#8a6d1f
    style IC fill:#EAECEE,color:#1a1a1a,stroke:#7b7d7d
    style KVC fill:#F4FBF6,color:#1a1a1a,stroke:#1e7a4d
    style IFC fill:#FFFDF3,color:#1a1a1a,stroke:#8a6d1f
    style MOD fill:#FFFFFF,color:#1a1a1a,stroke:#7b7d7d
```

Publishing revision 1.2.0 creates `kvc/1.2.0/` and touches no interface directory, so a vocabulary
revision cannot release an interface even by accident. A frozen revision commits its generated
header, so a consumer pinned to it reads the bytes the generator produced rather than a claim about
them.

**The two are not the same kind of statement**, and the declarations say so. Imports pin exactly,
because ABI compatibility is exact:

```yaml
imports:
  - avclock@0.2.0.1
  - videodecoder@0.2.0.1
```

A vocabulary is named as a floor, because adding a key is compatible by construction:

```yaml
kvc:
  vocabulary: videosink
  minimum: 1.1.0
```

A floor does not multiply the matrix. An interface frozen against 1.1.0 keeps serving when the
vocabulary reaches 1.3.4, and a caller built from 1.3.0 names a key the older platform lacks and is told
so on that value.

**The capability question sits on the value, not the version.** A consumer names a key, or passes
null, and reads `SUPPORTED`, `NOT_SUPPORTED` or `NOT_AVAILABLE` per figure. `instance` is an
attribute rather than part of an element's identifier for the same reason: how many decoders are live
is a property of the moment, not of the contract. For an estate holding one contract across several
silicon vendors with real capability variance, the per-value answer is what a version number was
standing in for.

**A feature profile binds a product to a revision.** It is an instance of a vocabulary and names the
revision it was written against, so it is the artefact a test suite binds to.

| | States | Varies by | Owner |
|---|---|---|---|
| Vocabulary (`.kvc`) | that `supportsAVSync` is a key, its type, and what it means | vocabulary revision | the module |
| Feature profile (`hfp-*.yaml`) | that *this* product's video sink has `supportsAVSync: true` at 2 ms | product | the integration |

Holding both in one file would couple a per-product value to a cross-product definition and force one
release cadence on two owners who change for different reasons.

---

## Document History

| Date | Author | Comments |
| --- | --- | --- |
| 17th September 2026 | G. Weatherup | Initial revision |
