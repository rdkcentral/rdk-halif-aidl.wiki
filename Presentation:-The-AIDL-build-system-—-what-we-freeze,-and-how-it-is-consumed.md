---
marp: true
paginate: true
title: The AIDL build system — what we freeze, and how it is consumed
description: Walkthrough deck for the 11 September 2026 meeting
---

<!--
Editable source for the meeting deck. One slide per `---`.

Generate the PPT from this file:
    npx @marp-team/marp-cli 2026-09-11-slides.md --pptx
    npx @marp-team/marp-cli 2026-09-11-slides.md --pdf

Detail behind each slide is in the agenda (2026-09-11-aidl-build-system.md),
the chair's running sheet (2026-09-11-chair-notes.md) and the shared facts
(../reference/aidl-build-system-background.md).
-->

# The AIDL build system

## What we freeze, and how it is consumed

**Friday 11 September 2026 · 110 minutes · discussion**

| | |
|---|---|
| Chair | Gerald Weatherup |
| Attending | Lucien Kennedy-Lamb, Jan Pedersen, Bijal Shah, Peter Stieglitz |
| Optional | Rajeev Balakrishnan |

**The point of today is to agree the requirements** — what a release has to provide, and
what a consumer is entitled to rely on. The four items are how we close the gaps.

---

## How this runs

| # | Item | Time |
|---|---|---|
| **1** | **What are the requirements?** Do the six stand, and is anything missing | 25 min |
| **2** | **Packaging for consumers.** The CMake files upgraded to ship proper packages | 25 min |
| **3** | **Generated code in the release directories.** Three premises justified it; all three are now open | 25 min |
| **4** | **Build files in the release directories.** Freeze the contract, not the recipe | 20 min |

First we state the requirements and walk through how they are used in practice —
*presented, not discussed*. Then the four items, and five minutes to close.

**I hold a settled view on item 4 and will speak last on it.** Open on 1 to 3.

---

## Background — what a consumer has to be able to do

A consumer **chooses a version to write code against**. You cannot implement or call an
interface without picking one.

| | What it means |
|---|---|
| **Builds against** | One chosen version. The code is written to that interface, so the choice is fixed at build time and changing it is a decision someone makes. |
| **Runs against** | That version, or a later minor or patch of it. Within one major the protocol is backwards-compatible. |

The build choice is fixed. The runtime match is a range.

---

## What the release has to provide

| | Requirement | Today |
|---|---|---|
| **1** | A consumer builds against a version **it** chooses, whatever anyone else chooses | ✅ each build configuration pins its own versions manifest |
| **2** | Two consumers in one integration build against **different** versions of the same component | ✅ across separately built layers — see the limit on one process |
| **3** | A consumer **names the version it wants**, and the build resolves where that version lives | 🟡 today the consumer spells out the paths too |
| **4** | Client and vendor are **isolated at runtime** — each resolves its own libraries from its own rootfs location | ❌ install half works, load half does not |
| **5** | A released `<component>/<version>/` is **immutable** after release | ❌ five commits since June edited build files inside frozen snapshots |
| **6** | The surface an engineer implements is **documented**, per released version | ❌ ships undocumented |

A client or a server implements against one specific version. **The consumer states that
version; the build resolves the location** — sysroot, mount, directory nesting.

Integration cost, as promised to integrators: **one line in a recipe, two in CMake.**

---

## One client, one vendor

`Requirement 1` — a consumer builds against a version it chooses.

```mermaid
flowchart LR
    subgraph MW["Middleware process"]
        MWP["Bp — proxy for IVideoDecoder"]
        MWS["Bn — stub for its listeners"]
    end
    subgraph VEN["Vendor HAL component"]
        VENS["Bn — stub for IVideoDecoder"]
        VENP["Bp — proxy for the listeners"]
    end
    MWP -- "calls the HAL" --> VENS
    VENP -- "calls back" --> MWS
```

Both compiled from the same released snapshot — `videodecoder/0.2.0.0`.

Each side is a client of some interfaces and a server of others, so a binding set cannot be
shipped in halves. A single HAL server exists **per interface** — and both layers run
servers.

---

## Many clients, one server

`Requirement 2` — and the reason the client side has to be shared.

```mermaid
flowchart LR
    P["player<br/>Bp copy"] --> S
    R["recorder<br/>Bp copy"] --> S
    D["diagnostics<br/>Bp copy"] --> S
    S["Vendor HAL component<br/>Bn — one server<br/>self-contained binary"]
```

| Server side | Client side |
|---|---|
| One component, one server process. Nothing to share with anyone. | The proxy links into **every process that calls the HAL**. Static would mean a copy in each, and no central patching. |

Shared is the right answer on the client side, and it costs the server nothing — which is why
one `.so` per component version serves both.

---

## AIDL backwards compatibility — the model we are heading for

Frozen interfaces, additive only. A version is never broken, so a newer server keeps
serving every client built before it.

```mermaid
flowchart LR
    C1["client built against V1"] -- "ok" --> S["vendor at V3<br/>V1 + V2 + V3 methods"]
    C2["client built against V2"] -- "ok" --> S
    C3["client built against V3"] -- "ok" --> S
```

**The rule is ordering alone:** `server >= client`.

There is no major to align, because nothing is ever removed or changed — only added. A client
never sees a method disappear, so it never has to care how far ahead the vendor has gone.

---

## Alignment — what we have today

Breaking changes are permitted, so the major has to match on both sides.

```mermaid
flowchart LR
    C["client built against 0.2.2"]
    C -. "unsupported — major not aligned" .-> A["vendor 0.1.x"]
    C -. "unsupported — vendor behind client" .-> B["vendor 0.2.1"]
    C -- "ok — exact" --> D["vendor 0.2.2"]
    C -- "ok — vendor ahead" --> E["vendor 0.2.3"]
    C -. "unsupported — major not aligned" .-> F["vendor 0.3.x"]
```

**The rule is alignment plus ordering:** `same major` **and** `vendor >= client`.

| | |
|---|---|
| **Vendor ahead within the major** | Supported. The client's methods are all still there. |
| **Vendor behind the client** | Unsupported. The client may call what the vendor does not implement. |
| **Major not aligned, either direction** | Unsupported runtime configuration. Rejected, not degraded. |

`halcompat::isCompatible()` applies whichever rule the era calls for, so a mismatch is
reported rather than discovered by crashing.

---

## Why the requirements are shaped this way

Ours today, against the model we are heading for.

| | Ours today — era 0 | Android stable AIDL |
|---|---|---|
| **Breaking change** | Allowed, with a major bump | Never, once frozen — additive only |
| **Client ÷ vendor** | Must share a major | Independent — any frozen version coexists |
| **Versions built** | Those the cohort links | Every frozen version, always |
| **Supported range** | Implied by the cohort | Declared in the VINTF compatibility matrix |

Android buys coexistence by **giving up the right to break**. We have not paid that price
yet — every component is still `0.x` and breaking changes are the expected output of the
review cycle. Alignment is the cost of still being able to change the interfaces.

---

## What the build has to produce

`Requirements 1, 2 and 4` — the artefacts that make them true.

**One shared library per component version, carrying both roles.**
`add_library(... SHARED ...)` is what the snapshots build today, so
`lib<comp>-v<ver>-cpp.so` already is the default.

| | |
|---|---|
| **`Bp` and `Bn` are one translation unit** | A binding set is not separable, so one library serves the client and the server sides alike. |
| **A static `.a` for the server** | Possible, and not required. The `.so` is fine for both, and it is what already gets built. |
| **The version is in the library name** | Which is how several versions occupy one directory, and how the loader tells them apart. |

Android reaches the same place — `libbinder_ndk` is shared, and stub libraries carry the
version in the name.

---

## Is one process with two versions a problem?

**Not today.** The released cohort is uniform — every importer of a shared component agrees
on its version:

| Importers of `common` | All on |
|---|---|
| audiodecoder, audiomixer, audiosink, avclock, compositeinput, hdmicec, hdmiinput, hdmioutput, panel, planecontrol, videodecoder, videosink | `common@0.2.0.0` |
| avbuffer, panel, planecontrol, videosink → `videodecoder` | `videodecoder@0.2.0.1` |

One version of each component exists in the cohort, so no process can hold two.

**Neither of our isolation mechanisms is what protects this.** Separate rootfs locations
divide middleware from vendor, and major alignment governs client against server — both are
*across* processes. This case is two components **inside one process** sharing a dependency.

---

## What it would cost if the cohort stopped being uniform

Two versions of a component export **identical symbols** — the C++ namespace carries no
version, and nothing is compiled hidden:

```text
libvideodecoder-v0.2.0.0-cpp.so   _ZN3com...12videodecoder13IVideoDecoder19getInterfaceVersionEv
libvideodecoder-v0.2.0.1-cpp.so   _ZN3com...12videodecoder13IVideoDecoder19getInterfaceVersionEv
```

Load both and the first one wins, for everybody — no error:

| Link order | Caller asked for | Got |
|---|---|---|
| `0.2.0.1` first | 0.2.0.1 | **0.2.0.1** |
| `0.2.0.0` first | 0.2.0.1 | **0.2.0.0** |

**This is the tension in requirement 2.** What is delivered today is different versions
across separately built layers. Different versions *within one process* is a further step,
and the symbol model does not support it.

> **Ask the room:** do we commit to a uniform cohort and state it as a constraint — or make
> symbols version-distinct, and pay for it in the generator?

---

## Isolation between the layers

`Requirement 4` — and the one not yet met.

```mermaid
flowchart TB
    subgraph NOW["Today — no RUNPATH"]
        A1["MW binary"] --> X["one libbinder.so<br/>whichever the loader finds"]
        A2["vendor binary"] --> X
    end
    subgraph FIX["With RUNPATH per artifact"]
        B1["MW binary"] --> Y1["/mw/usr/lib<br/>its own libbinder"]
        B2["vendor binary"] --> Y2["/vendor/usr/lib<br/>its own libbinder"]
    end
```

Two builds of the same source, same library name, same symbols — separated by **where they
are installed and where they look**.

- **The install half already works.** Setting the prefix gives two complete trees — library,
  headers and `servicemanager` — under `/mw/usr` and `/vendor/usr`.
- **The load half does not.** No `RUNPATH` is emitted anywhere, so resolution falls to the
  loader's default path.

---

## Isolation — what it takes

`Requirement 4`, continued.

`DT_RUNPATH` is **not transitively inherited.** A middleware service carrying
`RUNPATH=/mw/usr/lib` does not help `libbinder.so` find its own `liblog`, `libbase`,
`libcutils` and `libutils` — each of those needs its own.

| Why not `DT_RPATH` | And a standing rule |
|---|---|
| It *is* inherited — but `LD_LIBRARY_PATH` overrides it, which with two libbinders present is worse than the problem it solves. | Neither prefix may go in `/etc/ld.so.conf.d/`. If it does, the ldconfig cache order decides — unstable across images. |

**Without this the failure is silent:** both stacks load the same library, and nothing
reports an error.

`linux_binder_idl#62` is open; PR #63 implements it and has been waiting since 3 September.
A prerequisite for the client `.so`, not a tidy-up.

---

## Item 1 · The requirements — 25 min

**Do the six stand as stated — and is anything missing?**

| Say this first | What needs settling |
|---|---|
| Jan's team hit the integration-cost requirement word for word — *one line in a recipe, two in CMake.* They built to what we asked for. | Requirement **4** is the one to add. Requirement **3** is the one #752 is aimed at, and the one where the shape matters. |

> **Ask the room:** do these six stand as the requirements — and does anyone want one added,
> removed or reworded?

---

## Item 1 · What a version pin is for

The vendor pins for its implementation, the middleware for its clients. Moving up is a
**conscious decision** about what to implement and when.

| | Era 0 — today | Era 1 — after the freeze |
|---|---|---|
| **Vendor** | Pins a major | Freezes on a major revision |
| **Middleware** | Must be aligned with it | Versions independently, keeps evolving |
| **Cadence** | Coupled — a major bump is a joint move | Decoupled |

Today a vendor major bump obliges the middleware to move with it. After the freeze it does
not. **That decoupling is what the freeze buys** — so AIDL versioning is sequenced after the
baseline, not rejected.

---

## Item 2 · Packaging for consumers — 25 min

**Philipp and Thomas present first.** The problem is ours: generated sources land where no
build system can discover them, so every consumer hard-codes a sysroot path and globs it.

> The consumer side of our own recipe is hand-written `-I` / `-L` flags — and the layer
> generates no `.pc` and no CMake package config anywhere.

The **version** in those flags is correct and stays — that is the version the client is
writing code against. What a consumer should not have to spell out is the **layout**: the
sysroot, the mount, the directory nesting.

---

## Item 2 · One contract, not two tiers

The layout contract lives in BitBake variables today; #752 expresses it in CMake. Keeping
both means the same knowledge written twice and free to drift.

| Must survive the move | The one thing to change |
|---|---|
| A version the consumer *states* · the version in the header path · role separation between the two mounts. | #752 installs to unversioned FHS paths. Parameterise the prefix, add the version segment. |

*Headers have no version in their filename — `BnPropertyValue.h` is identical in every
version — so for them the version has to live in the path.* (`rdk-halif-aidl.bb`)

> **Ask the room:** the layout contract moves into CMake once, carrying versioned discovery
> with it. Agreed?

---

## Item 3 · Generated code in the release directories — 25 min

**Three premises justified it. All three are now open or unmet.**

| | The premise | Where it stands |
|---|---|---|
| **a** | No codegen on a consumer build host | Open — the HLA calls it *closer to a decision than a hard constraint* |
| **b** | Byte-identical bindings per release | Open — pinning the generator retires the argument outright |
| **c** | A documented implementation surface | **Unmet** — ships undocumented, every IDE tooltip blank |

The alternative was rejected *contingent on the first two open issues*. Neither has
resolved.

> **Ask the room:** if we pinned a `linux-binder-native` recipe onto every build host, would
> "no codegen on a build host" still be a requirement — or just a convenience?

---

## Item 3 · On a generator defect — refreeze, or absorb?

Not a technical question — a risk preference. And it is no longer hypothetical.

| Refreeze | Regenerate at build |
|---|---|
| Touches released artefacts across a release cycle. Deliberate, visible, expensive. | Fixes every consumer on their next build — but changes a certified ABI without anyone deciding to. |

The HLA predicted *"a generator defect baked into every released snapshot"*.
`linux_binder_idl#60` is that, realised.

Cost of the model as it stands: roughly **twice the AIDL volume**, permanently, per version.

---

## Item 4 · Build files in the release directories — 20 min

**Freeze the contract, not the recipe.**

```
videodecoder/0.2.0.1/
├── com/                  ← the AIDL. The contract.
├── include/  src/        ← generated C++. What consumers compile.
├── interface.yaml        ← identity + declared dependency versions
├── .hash                 ← the freeze checksum
└── CMakeLists.txt        ← the build recipe. NOT a contract.
```

**40** of these sit inside frozen version directories, and **five commits since June** have
reached in to edit build files. **None changed an interface.**

A snapshot built today and in a year may compile under different build logic.
**Build reproducibility is traded for contract immutability.**

---

## Item 4 · The same problem, from the other side

> The build recipe is a non-contract file trapped **inside** the freeze, edited five times
> since June. `halcompat.h` is a non-contract file that cannot get **in** at all.

The client-side compatibility helper is documented as shipping in `common` 0.2.0.0 and
installed with the common headers. It is in neither — and `common` was deliberately not
bumped, because the helper is not part of any AIDL contract. So there is nowhere for it to
go.

> **Ask the room:** where does a released client helper live, if not inside a frozen
> interface directory?

---

## Close — 5 min

**Owner and date, said out loud.** No owner and no date means no decision was made.

| Needs an owner, not a decision | Parked deliberately |
|---|---|
| Post-baseline stable versioning · deprecation policy · delivering `halcompat.h` · era-0 coverage in `tests/yocto`. | `.a` against `.so`. Downstream of all four items, and `Bp`/`Bn` share one translation unit, so client-only bindings are not available today regardless. |

Then: *what was most useful to you here?*
