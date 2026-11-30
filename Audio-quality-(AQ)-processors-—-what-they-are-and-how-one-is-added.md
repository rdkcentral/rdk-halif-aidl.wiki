A short introduction to audio quality processing in the audio mixer HAL, for anyone new to it.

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

---

## How a new processor is added

Each processor, and each new version of one, gets its own interface, in the same shape as the MS12 2.6 one.

```mermaid
flowchart LR
    P[Output port controller] --> D26[IDolbyMs12_2_6_Dap<br>today]
    P --> D28[IDolbyMs12_2_8_Dap<br><i>to add</i>]
    P --> DTS[IDtsVirtualX<br><i>to add</i>]
```

The client calls a named method, for example:

```
dap.setDialogueEnhancer(5)
```

- The compiler catches a wrong name or a wrong type of value.
- Each platform's profile states which processors each output port has, and which of their controls it supports.
- A processor's controls are published only as names, types and ranges. Nothing from Dolby's or DTS's licensed SDK documents goes in the HAL.

To add one, the ticket needs the processor's control list: each control's name, type and range.

## Still to settle

**How a client picks the active processor.** The profile names a default processor per output port, and the HAL lists `DTS_ULTRA` as a processor, but no call chooses between processors. This is tracked on [#982 Task: audiomixer behaviour and additions for multi-playback](https://github.com/rdkcentral/rdk-halif-aidl/issues/982).

---

All AQ tickets: [label `topic:audiomixer-aq`](https://github.com/rdkcentral/rdk-halif-aidl/issues?q=label%3Atopic%3Aaudiomixer-aq).
