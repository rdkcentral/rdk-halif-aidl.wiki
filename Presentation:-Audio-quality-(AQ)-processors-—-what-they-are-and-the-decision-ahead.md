> **Draft for a meeting review.** A short primer for the decision in [#840 Trade study: typed per-processor AQ interfaces vs a generic AQ parameter model](https://github.com/rdkcentral/rdk-halif-aidl/issues/840). It assumes no prior knowledge.

## What is an AQ processor?

**AQ** stands for **audio quality**. An AQ processor is the software that improves the sound after the audio has been mixed and before it reaches the speakers. Dolby and DTS sell them as licensed libraries that run on the platform's chip.

Viewers see these processors as items in the sound settings menu:

| What the viewer sees | What the processor does |
| --- | --- |
| Clear dialogue | Lifts speech above music and effects |
| Virtual surround | Makes two TV speakers sound like a surround system |
| Volume levelling | Stops adverts and channel changes being louder than the programme |
| Bass boost | Adds low-frequency punch on small speakers |
| Sound mode (Movie, Music, Sport) | Applies a preset equaliser |

Two processors matter to us:

- **Dolby MS12**, now on version 2.6, with 2.8 coming.
- **DTS Virtual:X.**

---

## Where it sits

The audio mixer HAL combines all the sound on the device into one output. The AQ processor works on that output, separately for each output port.

```mermaid
flowchart LR
    A[Streaming app] --> M
    B[Broadcast TV] --> M
    C[HDMI input] --> M
    D[System sounds] --> M
    M[Audio mixer] --> Q[AQ processor<br>Dolby MS12 or DTS]
    Q --> S[TV speakers]
    Q --> H[HDMI ARC / soundbar]
    Q --> O[Optical out]
```

## Who talks to it

```mermaid
flowchart LR
    U[Settings menu] --> MW[RDK middleware]
    MW -->|AIDL calls| HAL[Audio mixer HAL]
    HAL --> V[Vendor code]
    V --> L[Dolby or DTS library]
```

The HAL is the contract between the RDK middleware and each chip vendor's code. Whatever the HAL declares, every vendor must implement and every client can rely on.

---

## What we have today

The audio mixer HAL supports one processor, Dolby MS12 2.6, through one interface with 15 controls.

```mermaid
flowchart LR
    P[Output port controller] -->|getDolbyMs12_2_6_Dap| DAP[IDolbyMs12_2_6_Dap]
    DAP --- c1[setDialogueEnhancer]
    DAP --- c2[setSurroundVirtualizer]
    DAP --- c3[setVolumeLeveller]
    DAP --- c4[setBassEnhancer]
    DAP --- c5[... 11 more]
```

- Each control is its own method, with typed values: for example, the volume leveller takes a mode and a level.
- Each platform states which controls it supports, and their ranges and defaults, per output port, in its profile file `hfp-audiomixer.yaml`.
- Adding it took 12 AIDL files.

## What is coming

| Ticket | Asks for |
| --- | --- |
| [#448 Task: audiomixer - add DTS AQ Processor Settings](https://github.com/rdkcentral/rdk-halif-aidl/issues/448) | DTS Virtual:X controls |
| [#449 Task: audiomixer - add Dolby MS12 2.6 & 2.8 SDK AQ Processor settings](https://github.com/rdkcentral/rdk-halif-aidl/issues/449) | Dolby MS12 2.8 controls |

**The question:** how do we add a processor, or a new version of one, without the HAL becoming harder to maintain each time?

---

## Option A: one interface per processor (what we do today)

```mermaid
flowchart LR
    P[Output port controller] --> D26[IDolbyMs12_2_6_Dap]
    P --> D28[IDolbyMs12_2_8_Dap<br><i>new</i>]
    P --> DTS[IDtsVirtualX<br><i>new</i>]
```

The client calls a named method:

```
dap.setDialogueEnhancer(5)
```

| Good | Cost |
| --- | --- |
| The compiler catches a wrong name or type | A new interface for every processor and every version |
| Easy to read and to implement | Each one is a few hundred lines of AIDL |
| Same style as the rest of the HAL | Clients change code to use each new processor |

## Option B: one shared interface, with controls listed as data

```mermaid
flowchart LR
    P[Output port controller] --> AQ[IAQProcessor<br>one for all]
    AQ --> Y[Control list from the profile<br>name, type, range, default]
```

The client asks what controls exist, then sets one by name:

```
aq.listControls()               -> dialogueEnhancer: 0 to 12, default 0, ...
aq.set("dialogueEnhancer", 5)
```

| Good | Cost |
| --- | --- |
| A new processor or version is a profile change, with no new interface | A misspelt name or wrong value is caught only when it runs |
| Clients can show any processor's controls without new code | Clients and tests must check every value against the list |
| | Different from the rest of the HAL; the worked design is about 930 lines |

---

## One more thing either option must answer

**How does a client pick which processor is active?** The profile names a default processor, and the HAL lists `DTS_ULTRA` as a processor, but no call exists to choose between processors.

## What decides it

The size of the DTS Virtual:X control set:

- **About ten fixed controls:** Option A is simpler.
- **Many controls, or controls that change between versions:** Option B saves repeated interface work.

That list is not written yet. Filling in #448 is the first step.

## For the meeting

1. Who can supply the DTS Virtual:X control list, with types and ranges, for #448?
2. Is the Dolby MS12 2.8 change large enough to need its own interface?
3. Who owns the decision, and by when?

---

All AQ tickets: [label `topic:audiomixer-aq`](https://github.com/rdkcentral/rdk-halif-aidl/issues?q=label%3Atopic%3Aaudiomixer-aq).
