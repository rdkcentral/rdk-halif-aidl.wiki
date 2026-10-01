> **Draft.** Requirements marked **Proposed** are not yet agreed.

The requirements the programme holds for versioning, consumption, build, change control,
prioritisation and RAG. Each one is traced to the cases in
[HAL Version Use Cases](https://github.com/rdkcentral/rdk-halif-aidl/wiki/HAL-Version-Use-Cases)
(`UC n`).

**MUST**, **MUST NOT**, **SHOULD** and **MAY** are as defined in RFC 2119 / RFC 8174.

Status: **Met**: the repository does it today. **Gap**: required, not yet done; the issue tracks it.
**Proposed**: a programme position not yet written into the SOP.

```mermaid
flowchart LR
    T["Ticket<br/>Interface Effect · Priority · Milestone"] --> PR["PR<br/>one change-class label"]
    PR --> B{"Breaking?"}
    B -- "no" --> MI["minor bump<br/>0.2.1.0 → 0.2.2.0"]
    B -- "yes" --> MA["major bump<br/>0.2.x.x → 0.3.0.0"]
    MI --> AP["Approved and released"]
    MA --> AP
    AP --> S["Released snapshot<br/>immutable"]
    MA -. "older major stays consumed" .-> PL["Planned move of every party<br/>to the new major"]
    S --> R["RAG<br/>per component"]
    S --> P["MW and vendor pins<br/>per layer manifest"]
    P --> C{"Same major,<br/>vendor ≥ MW?"}
    C -- "yes" --> OK["Runs"]
    C -- "no" --> NO["Rejected at runtime<br/>and at integration"]
```

## Versioning

| ID | Requirement | UC | Status |
|---|---|---|---|
| VER-1 | Each component **MUST** be versioned and released independently, as `0.<major>.<minor>.<bugfix>` before the stable freeze. A component's version **MUST NOT** move because another component changed, except through a declared import (`common@0.2.0.0`). | 1–3 | Met |
| VER-2 | A backwards-compatible pre-release change **MUST** bump **minor**. | 2, 3, 4, 7 | Met |
| VER-3 | A pre-release change **MAY** break compatibility, and **MUST** bump **major**. The new major is developed while clients keep consuming the older released major. | 5, 6, 8–12 | Met |
| VER-4 | A bugfix bump **MUST NOT** change the interface surface. | 3 | Met |
| VER-5 | A released snapshot `<component>/<version>/` **MUST NOT** be modified after release. This applies to pre-release snapshots, not only to stable versions. | 14 | Gap #787, #828 |
| VER-6 | Every service **MUST** report its version and contract hash. A client **MUST** check compatibility with `isCompatible()` before use. A development build (`notfrozen`) **MUST** be rejected in production. | 7–9, 16 | Met |
| VER-7 | A component **MAY** be frozen to stable AIDL once its freeze criteria are met (SOP §7). From then its version is an integer from `V1`, changes are additive only, and every client/server pairing is compatible. A client ahead of the server **MUST** do full version checking and fallback. | 18 | Gap #857 |
| VER-8 | A pre-release side and a stable side of the same component **MUST** be treated as incompatible. | 17 | Met |

## Consumption

| ID | Requirement | UC | Status |
|---|---|---|---|
| CON-1 | Each consumer **MUST** choose, per component, the version it builds against: current, next, or both through a transition. The choice **MUST** stay in effect until that consumer changes it. | 1, 4, 10 | Met |
| CON-2 | The vendor **MUST** deliver, per component, the same major as the MW, at or above the MW's minor. | 1–3, 5, 11 | Met (runtime check) |
| CON-3 | The MW is common across vendor verticals. Its pin per component **MUST** be at or below the lowest minor that every target vertical delivers, on the same major. | 6, 12 | Proposed |
| CON-4 | Alignment **MUST** be per component, not per layer or per vertical. A layer late on one component **MUST NOT** hold back the others. | 5, 11 | Met |
| CON-5 | One process **MUST** hold one version of each component, until symbols are made version-distinct. | 13, 15 | Gap: decision needed |
| CON-6 | A consumer moving to a new major while others stay on the old one **MUST** have a declared outcome: lockstep, or the vendor serves both majors. | 10, 12 | Gap: decision needed |
| CON-7 | Every released major **MUST** stay available for consumption until every party consuming it has moved off it. | 8–12 | Proposed |
| CON-8 | Moving to a later major **MUST** be planned across every party: each MW consumer and each vendor layer in each vertical. The plan states where each party is, the version it needs to reach, and when. | 10–12 | Proposed |

## Build

| ID | Requirement | UC | Status |
|---|---|---|---|
| BLD-1 | Each layer **MUST** build from its own versions manifest. The manifest is identifiable and reproducible: the released cohort at a repo tag. | 14 | Met |
| BLD-2 | The closure **MUST** build every `(component, version)` a dependent links, one `lib<comp>-v<ver>-cpp.so` per version, installed under that layer's mount. | 14, 15 | Met |
| BLD-3 | Client and server **MUST** each be buildable and testable in isolation against a chosen version, without the other side or a full product build. | 1 | Met |
| BLD-4 | A common integration build **MUST** build MW and vendor against one baseline and call every interface over binder. | 4, 5 | Gap #817, #815 |
| BLD-5 | Each layer **MUST** resolve its own libraries at runtime (per-layer `RUNPATH`). | 14 | Gap linux_binder_idl#62 |
| BLD-6 | The integration build **MUST** fail when a vendor manifest is not aligned with the MW manifest per CON-2. Today the mismatch is found only at runtime. | 6, 12 | Gap: new issue |
| BLD-7 | Development builds (CI and merges to `develop`) **MAY** build any revision, pre-release and `current/` included. They are the development cycle and release nothing. | 16 | Met |
| BLD-8 | The tip of the interface repository is not for consumption. A production build **MUST** consume approved, released, versioned component snapshots, chosen per component by that component's release strategy. It **MUST NOT** consume `develop` or `current/`. | 14, 16 | Met |

## Change control

| ID | Requirement | Status |
|---|---|---|
| CHG-1 | Every change **MUST** start as a GitHub issue, on a branch `feature/{issue}-{synopsis}`, merged through a PR. | Met |
| CHG-2 | Every PR **MUST** carry exactly one change-class label. The label determines the version bump. | Met |
| CHG-3 | The project's Interface Effect field (Major, CR-Major, New Interface, Minor, BugFix, Documentation, Infrastructure) **MUST** agree with the labels. One of the two is authoritative for the bump. | Gap #825, #827 |
| CHG-4 | A Major or CR-Major change **MUST** link to the adoption plan for its new major (CON-8). | Proposed |
| CHG-5 | Every programme ticket **MUST** carry its Jira link in the project's Jira field, and its committed date in End date. | Met |

## Prioritisation

| ID | Requirement | Status |
|---|---|---|
| PRI-1 | Every ticket scheduled into a milestone **MUST** carry a Priority (P0–P3) and a T-shirt estimate. | Proposed |
| PRI-2 | Priority **MUST** follow delivery impact. **P0**: blocks a vendor or MW delivery of an aligned major. **P1**: an open breaking change against a GREEN component. **P2**: additive change. **P3**: documentation and infrastructure. | Proposed |
| PRI-3 | A ticket closed or merged **MUST** carry the current milestone, never a future one, on both the PR and its linked issue. | Proposed |

## RAG

| ID | Requirement | Status |
|---|---|---|
| RAG-1 | Every component **MUST** carry RED / AMBER / GREEN in `metadata.yaml` per SOP §4. GREEN means implementable by vendors at its current version. | Met |
| RAG-2 | The RAG report **MUST** show open Major or CR changes against a GREEN component. | Gap #802 |
| RAG-3 | A major bump on a GREEN component **MUST** go through a new review cycle before it merges. | Met (SOP §4) |
| RAG-4 | Every RAG change **MUST** be diffed against the previous snapshot, so each upgrade and downgrade is explicit. | Met (daily snapshots) |
