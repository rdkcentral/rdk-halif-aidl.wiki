There are two kinds of freeze:

| Freeze | Version | What it guarantees |
|---|---|---|
| **Pre-release** (era `0`, today) | `0.<major>.<minor>.<bugfix>` | A fixed released snapshot. Compatible within one major only |
| **Stable AIDL** (era `1`+) | Single integer counting up: `V1`, `V2`, `V3` … | Additive only. Every version stays backwards compatible, so every pairing is compatible |

In era `0` the vendor must be on the **same major** as the MW, **at or above** its minor
([Versioning Guide](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/docs/standards/versioning-guide.md)).
Cases 1–16 are era `0`.

Requirement IDs refer to [HAL Version Requirements](https://github.com/rdkcentral/rdk-halif-aidl/wiki/HAL-Version-Requirements).

Blue = MW. Amber = vendor. Solid arrow = works. Dotted arrow = does not.

---

## Client supports current

### 1. Same version

**OK.**

Requirements: VER-1, CON-1, CON-2, BLD-3

```mermaid
flowchart LR
    MW["MW<br/>videodecoder 0.2.1.0"]:::mw -- "ok" --> V["Vendor<br/>videodecoder 0.2.1.0"]:::ven
    classDef mw fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef ven fill:#fef3c7,stroke:#b45309,color:#000
```

### 2. Vendor higher minor

**OK.**

Requirements: VER-1, VER-2, CON-2

```mermaid
flowchart LR
    MW["MW<br/>videodecoder 0.2.1.0"]:::mw -- "ok — vendor ahead" --> V["Vendor<br/>videodecoder 0.2.3.0"]:::ven
    classDef mw fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef ven fill:#fef3c7,stroke:#b45309,color:#000
```

### 3. Vendor higher bugfix

**OK.**

Requirements: VER-1, VER-2, VER-4, CON-2

```mermaid
flowchart LR
    MW["MW<br/>videodecoder 0.2.1.0"]:::mw -- "ok — interface unchanged" --> V["Vendor<br/>videodecoder 0.2.1.1"]:::ven
    classDef mw fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef ven fill:#fef3c7,stroke:#b45309,color:#000
```

### 4. Several MW consumers on different minors

**OK.** The vendor is at or above every consumer.

Requirements: VER-2, CON-1, BLD-4

```mermaid
flowchart LR
    subgraph MW["MW"]
        P["player<br/>0.2.0.0"]:::mw
        R["recorder<br/>0.2.1.0"]:::mw
        D["diagnostics<br/>0.2.3.0"]:::mw
    end
    P -- "ok" --> V["Vendor<br/>videodecoder 0.2.3.0"]:::ven
    R -- "ok" --> V
    D -- "ok" --> V
    classDef mw fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef ven fill:#fef3c7,stroke:#b45309,color:#000
    style MW fill:#f8fafc,stroke:#94a3b8,color:#000
```

### 5. SoC and OEM layers deliver on different cadences

**OK.** Alignment is per component, not per layer.

Requirements: VER-3, CON-2, CON-4, BLD-4

```mermaid
flowchart LR
    subgraph MW["MW pins"]
        M1["videodecoder 0.2.1.0"]:::mw
        M2["audiodecoder 0.3.0.0"]:::mw
        M3["hdmicec 0.2.0.0"]:::mw
        M4["panel 0.4.1.0"]:::mw
    end
    subgraph VV["Vendor vertical"]
        subgraph SOC["SoC layer"]
            S1["videodecoder 0.2.2.0"]:::ven
            S2["audiodecoder 0.3.0.0"]:::ven
        end
        subgraph OEM["OEM layer"]
            O1["hdmicec 0.2.0.1"]:::ven
            O2["panel 0.4.1.0"]:::ven
        end
    end
    M1 -- "ok" --> S1
    M2 -- "ok" --> S2
    M3 -- "ok" --> O1
    M4 -- "ok" --> O2
    classDef mw fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef ven fill:#fef3c7,stroke:#b45309,color:#000
    style MW fill:#f8fafc,stroke:#94a3b8,color:#000
    style VV fill:#f8fafc,stroke:#94a3b8,color:#000
    style SOC fill:#f8fafc,stroke:#94a3b8,color:#000
    style OEM fill:#f8fafc,stroke:#94a3b8,color:#000
```

### 6. Different vendor verticals, one MW build

**OK.** The MW pins the lowest minor that every platform delivers.

Requirements: VER-3, CON-3, BLD-6

```mermaid
flowchart LR
    MW["Common MW<br/>videodecoder 0.2.1.0"]:::mw
    MW -- "ok" --> A["Platform A vertical<br/>videodecoder 0.2.3.0"]:::ven
    MW -- "ok" --> B["Platform B vertical<br/>videodecoder 0.2.1.0"]:::ven
    classDef mw fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef ven fill:#fef3c7,stroke:#b45309,color:#000
```

---

## Client supports next

### 7. MW higher minor

**Not supported.** The MW may call methods the vendor does not implement. `isCompatible()` rejects it.

Requirements: VER-2, VER-6

```mermaid
flowchart LR
    MW["MW<br/>videodecoder 0.2.3.0"]:::mw -. "rejected — vendor behind" .-> V["Vendor<br/>videodecoder 0.2.1.0"]:::bad
    classDef mw fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef bad fill:#fee2e2,stroke:#b91c1c,color:#000
```

### 8. MW higher major

**Not supported.**

Requirements: VER-3, VER-6, CON-7

```mermaid
flowchart LR
    MW["MW<br/>videodecoder 0.3.0.0"]:::mw -. "rejected — major not aligned" .-> V["Vendor<br/>videodecoder 0.2.3.0"]:::bad
    classDef mw fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef bad fill:#fee2e2,stroke:#b91c1c,color:#000
```

### 9. Vendor higher major

**Not supported.**

Requirements: VER-3, VER-6, CON-7

```mermaid
flowchart LR
    MW["MW<br/>videodecoder 0.2.3.0"]:::mw -. "rejected — major not aligned" .-> V["Vendor<br/>videodecoder 0.3.0.0"]:::bad
    classDef mw fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef bad fill:#fee2e2,stroke:#b91c1c,color:#000
```

---

## Client supports current + next

### 10. One MW consumer moves to the next major

**Undecided.** One vendor server serves one major. Either every consumer moves together, or the vendor serves both majors.

Requirements: VER-3, CON-1, CON-6, CON-7, CON-8

```mermaid
flowchart LR
    subgraph MW["MW"]
        P["player<br/>0.3.0.0"]:::mw
        R["recorder<br/>0.2.1.0"]:::mw
    end
    P -. "rejected" .-> V["Vendor<br/>videodecoder 0.2.3.0"]:::ven
    R -- "ok" --> V
    P -. "option: vendor also serves 0.3.x.x" .-> V3["Vendor<br/>videodecoder 0.3.0.0"]:::ven
    classDef mw fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef ven fill:#fef3c7,stroke:#b45309,color:#000
    style MW fill:#f8fafc,stroke:#94a3b8,color:#000
```

### 11. One vendor layer late on a major bump

**OK.** The MW moves the components that are delivered and holds the rest.

Requirements: VER-3, CON-2, CON-4, CON-7, CON-8

```mermaid
flowchart LR
    subgraph MW["MW pins"]
        M1["audiodecoder 0.4.0.0 — next"]:::mw
        M2["hdmicec 0.2.0.0 — held"]:::mw
    end
    subgraph VV["Vendor vertical"]
        S1["SoC<br/>audiodecoder 0.4.0.0 — delivered"]:::ven
        O1["OEM<br/>hdmicec 0.2.0.1 — 0.3.0.0 late"]:::ven
    end
    M1 -- "ok" --> S1
    M2 -- "ok" --> O1
    classDef mw fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef ven fill:#fef3c7,stroke:#b45309,color:#000
    style MW fill:#f8fafc,stroke:#94a3b8,color:#000
    style VV fill:#f8fafc,stroke:#94a3b8,color:#000
```

### 12. One platform a major behind, common MW

**Undecided.** Either the MW holds `0.2.x.x` everywhere, or it carries both majors and selects one at runtime, or it is built per platform.

Requirements: VER-3, CON-3, CON-6, CON-7, CON-8, BLD-6

```mermaid
flowchart LR
    subgraph MW["Common MW"]
        C["videodecoder 0.2.1.0 — current"]:::mw
        N["videodecoder 0.3.0.0 — next"]:::mw
    end
    N -- "ok" --> A["Platform A vertical<br/>videodecoder 0.3.0.0"]:::ven
    C -- "ok" --> B["Platform B vertical<br/>videodecoder 0.2.3.0"]:::ven
    N -. "rejected" .-> B
    classDef mw fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef ven fill:#fef3c7,stroke:#b45309,color:#000
    style MW fill:#f8fafc,stroke:#94a3b8,color:#000
```

### 13. Two versions of a shared component in one process

**Not supported.** Both libraries export identical symbols. The first one loaded wins, silently.

Requirements: CON-5

```mermaid
flowchart LR
    subgraph PROC["One MW process"]
        H["hdmicec<br/>built against common 0.1.0.0"]:::mw
        AD["audiodecoder<br/>built against common 0.2.0.0"]:::mw
    end
    H --> L1["libcommon-v0.1.0.0-cpp.so"]:::bad
    AD --> L2["libcommon-v0.2.0.0-cpp.so"]:::bad
    L1 -. "same symbols — first loaded wins" .- L2
    classDef mw fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef bad fill:#fee2e2,stroke:#b91c1c,color:#000
    style PROC fill:#f8fafc,stroke:#94a3b8,color:#000
```

---

## Build

### 14. Building one vertical's collection

**OK.** Each layer builds from its own manifest. One library per `(component, version)`, installed to that layer's mount.

Requirements: VER-5, BLD-1, BLD-2, BLD-5, BLD-8

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart LR
    SM["SoC manifest<br/>videodecoder 0.2.2.0<br/>audiodecoder 0.3.0.0"]:::ven --> VB
    OM["OEM manifest<br/>hdmicec 0.2.0.1<br/>panel 0.4.1.0"]:::ven --> VB
    MM["MW manifest<br/>videodecoder 0.2.1.0<br/>audiodecoder 0.3.0.0<br/>hdmicec 0.2.0.0<br/>panel 0.4.1.0"]:::mw --> MB
    VB["vendor build"] --> VL["/vendor/usr/lib<br/>libvideodecoder-v0.2.2.0-cpp.so<br/>libaudiodecoder-v0.3.0.0-cpp.so<br/>libhdmicec-v0.2.0.1-cpp.so<br/>libpanel-v0.4.1.0-cpp.so"]:::ven
    MB["MW build"] --> ML["/mw/usr/lib<br/>libvideodecoder-v0.2.1.0-cpp.so<br/>libaudiodecoder-v0.3.0.0-cpp.so<br/>libhdmicec-v0.2.0.0-cpp.so<br/>libpanel-v0.4.1.0-cpp.so"]:::mw
    classDef mw fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef ven fill:#fef3c7,stroke:#b45309,color:#000
```

### 15. Cross-layer import at a different version

**OK across processes. Not supported in one process** (case 13).

Requirements: CON-5, BLD-2

```mermaid
flowchart LR
    subgraph OEM["OEM layer"]
        VS["videosink<br/>imports videodecoder 0.2.0.0"]:::ven
    end
    subgraph SOC["SoC layer"]
        VD["videodecoder 0.2.0.1"]:::ven
    end
    VS -- "ok over binder — separate processes" --> VD
    VS -. "rejected — same process" .-> VD
    classDef ven fill:#fef3c7,stroke:#b45309,color:#000
    style OEM fill:#f8fafc,stroke:#94a3b8,color:#000
    style SOC fill:#f8fafc,stroke:#94a3b8,color:#000
```

### 16. Development build

**Not supported in production.** A build from `current/` reports hash `notfrozen`. It is accepted only on dev images, with `allowUnfrozen`.

Requirements: VER-6, BLD-7, BLD-8

```mermaid
flowchart LR
    MW["MW<br/>videodecoder 0.2.1.0"]:::mw
    MW -. "rejected — production" .-> V["Vendor<br/>videodecoder current/<br/>hash notfrozen"]:::bad
    MW -- "ok — dev image, allowUnfrozen" --> V
    classDef mw fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef bad fill:#fee2e2,stroke:#b91c1c,color:#000
```

---

## Era change

### 17. One side pre-release, the other stable AIDL

**Not supported.** The era must match.

Requirements: VER-8

```mermaid
flowchart LR
    MW["MW<br/>videodecoder 0.2.3.0"]:::mw -. "rejected — era not aligned" .-> V["Vendor<br/>videodecoder V1"]:::bad
    classDef mw fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef bad fill:#fee2e2,stroke:#b91c1c,color:#000
```

### 18. Both in era 1

**OK, in either direction.** A vendor ahead serves every earlier client. An MW ahead is supported only if it implements the full stable AIDL version check and fallback in [Client Usage of Stable AIDL](https://github.com/rdkcentral/rdk-halif-aidl/blob/develop/docs/whitepapers/client_usage_of_stable_aidl.md).

Requirements: VER-7

```mermaid
flowchart LR
    V["Vendor<br/>videodecoder V2"]:::ven
    M1["MW<br/>V1"]:::mw -- "ok — vendor ahead" --> V
    M2["MW<br/>V2"]:::mw -- "ok — exact" --> V
    M3["MW<br/>V3"]:::mw -- "ok — MW does full AIDL version checks" --> V
    classDef mw fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef ven fill:#fef3c7,stroke:#b45309,color:#000
```
