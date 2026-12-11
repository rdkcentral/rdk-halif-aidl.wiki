## Testing end to end — from a brick test to a booked device

One talk for leads: what each part of testing is, how one test run goes from a person to a brick on a device, and what is planned next. The rules come from [Whitepaper: Test strategy in the Brick Model](https://github.com/rdkcentral/rdk-halif-aidl/wiki/Whitepaper:-Test-strategy-in-the-Brick-Model-%E2%80%94-a-failure-becomes-a-brick-test); this talk shows where the tools stand against them.

---

## What it is

![What it is: four parts, one job](images/brick-model/p60-testing-kit.png)

| Part | Where it runs | What it does |
|---|---|---|
| [ut-core](https://github.com/rdkcentral/ut-core) | on the device, in the suite binary | The test framework every suite is built with: CUnit for C, GoogleTest for C++. |
| [ut-control](https://github.com/rdkcentral/ut-control) | on the device, beside ut-core | Lets a test be driven and checked from outside the binary. |
| [python_raft](https://github.com/rdkcentral/python_raft) | on the test host | Racks, slots, consoles, power, remote and capture, from one rack config. |
| [ut-raft](https://github.com/rdkcentral/ut-raft) | on the test host | Drives the suite binary's menu over a console. |
| xts ([xts_core](https://github.com/rdkcentral/xts_core)) | anywhere | One command runner: named commands in `.xts` files, run the same way by people, CI and AI agents. |
| XTS allocator ([xts_allocator_server](https://github.com/rdkcentral/xts_allocator_server)) | a server per lab | Books test devices: which box is free, who has it, and until when. |

---

## The big picture

![The big picture: one test run, end to end](images/brick-model/p61-big-picture.png)

A developer, a Layer Release Manager or a CI job types one `xts` command. xts books a device through the allocator, ut-raft and python_raft drive the suite from the test host, and the suite binary tests the brick on the device. The device is a real one in a rack or a vDevice ([Whitepaper: vDevice in the Brick Model](https://github.com/rdkcentral/rdk-halif-aidl/wiki/Whitepaper:-vDevice-in-the-Brick-Model-%E2%80%94-a-vendor-wall-on-virtual-hardware)).

---

## The test ladder

![The test ladder: more around the brick at every rung](images/brick-model/p52-test-ladder.png)

- Rungs 1 to 4 (L1 to L4): the developer, before any commit, first in a jig on the build host, then on a target.
- Rung 5 (L5): the Layer Release Manager, at the wall gate.
- The same suite binary runs at every rung, and xts runs it the same way at each.

---

## The problem today

- Each layer reports results its own way: two XML dialects, console text and CSV. Nothing combines the results of one run.
- No test report carries a coverage figure, and a pull request carries no proof its tests were run.
- Suites are not installed on and removed from a target by a fixed, checked process.
- Every repo has its own scripts. CI runs them differently from people, and AI agents have to guess.
- Devices are booked by hand and held too long.

---

## xts: one front door

![xts: one front door to testing](images/brick-model/p62-xts-front-door.png)

- Add a framework once: `xts alias add <file or URL> --name <name>`.
- From then on, `xts <name> <command>` runs it, for anyone.

---

## The allocator: book a box, use it, give it back

![The allocator: book a box, use it, give it back](images/brick-model/p63-allocator.png)

- Book: `xts allocator alloc Cisco@TestRack1/Slot1 2h`. Give it back: `xts allocator release_me <slot>`.
- Bookings expire, and a heartbeat catches a hung test. Either way the box goes to `resetting`, and an admin returns it to `free`.
- Sign-in gives an 8-hour token. There are three roles (readonly, engineer and admin) and per-person rate limits, and every booking and test is kept in history.
- Each lab runs its own allocator, and one master lists every box.
- The allocator described here lands with [xts_allocator_server PR #31](https://github.com/rdkcentral/xts_allocator_server/pull/31).

---

## Proof on every pull request: planned

![The test record: proof that you ran the tests](images/brick-model/p54-test-record.png)

- One results file, `test-results/1`, whatever the backend or the rung.
- Coverage in every test report.
- The runner writes a test record, and a pull request check reads it, so CI does not repeat runs the developer already did.

---

## What is planned, in order

| Track | In order | Issues |
|---|---|---|
| Proof | 1. One results file for every run | [ut-core #273](https://github.com/rdkcentral/ut-core/issues/273), [#274](https://github.com/rdkcentral/ut-core/issues/274) · [ut-raft #111](https://github.com/rdkcentral/ut-raft/issues/111) · [python_raft #246](https://github.com/rdkcentral/python_raft/issues/246), [#247](https://github.com/rdkcentral/python_raft/issues/247) |
| | 2. Test record, and the pull request check that reads it | [ut-core #276](https://github.com/rdkcentral/ut-core/issues/276), [#277](https://github.com/rdkcentral/ut-core/issues/277) |
| | 3. Coverage build, and coverage in every report | [ut-core #272](https://github.com/rdkcentral/ut-core/issues/272), [#275](https://github.com/rdkcentral/ut-core/issues/275) |
| | 4. Suite gate: known good, known bad | [ut-core #278](https://github.com/rdkcentral/ut-core/issues/278) |
| Targets | 5. Install and remove a suite; deploy a changed brick and reset the target | [python_raft #248](https://github.com/rdkcentral/python_raft/issues/248), [#249](https://github.com/rdkcentral/python_raft/issues/249) |
| Agents | 1. Metadata in `.xts` files, JSON output, timeouts, dry run | [xts_core #80](https://github.com/rdkcentral/xts_core/issues/80), [#81](https://github.com/rdkcentral/xts_core/issues/81) |
| | 2. Safety marking, credentials, `xts core` | [xts_core #82](https://github.com/rdkcentral/xts_core/issues/82), [#88](https://github.com/rdkcentral/xts_core/issues/88), [#87](https://github.com/rdkcentral/xts_core/issues/87) |
| | 3. MCP server; allocator agent role and booking renewal | [xts_core #84](https://github.com/rdkcentral/xts_core/issues/84) · [xts_allocator_server #39](https://github.com/rdkcentral/xts_allocator_server/issues/39), [#40](https://github.com/rdkcentral/xts_allocator_server/issues/40) |
| | 4. Run history, and learning from it | [xts_core #83](https://github.com/rdkcentral/xts_core/issues/83), [#85](https://github.com/rdkcentral/xts_core/issues/85) |

> **Ask the room:** which do we want first: proof on every pull request, or AI agents running the tests?

---

## Where to read more

- [Whitepaper: Test strategy in the Brick Model](https://github.com/rdkcentral/rdk-halif-aidl/wiki/Whitepaper:-Test-strategy-in-the-Brick-Model-%E2%80%94-a-failure-becomes-a-brick-test)
- [Developer guide: working with bricks](https://github.com/rdkcentral/rdk-halif-aidl/wiki/Developer-guide:-working-with-bricks)
- [Whitepaper: vDevice in the Brick Model](https://github.com/rdkcentral/rdk-halif-aidl/wiki/Whitepaper:-vDevice-in-the-Brick-Model-%E2%80%94-a-vendor-wall-on-virtual-hardware)
- The repositories: [ut-core](https://github.com/rdkcentral/ut-core), [ut-control](https://github.com/rdkcentral/ut-control), [ut-raft](https://github.com/rdkcentral/ut-raft), [python_raft](https://github.com/rdkcentral/python_raft), [xts_core](https://github.com/rdkcentral/xts_core), [xts_allocator_server](https://github.com/rdkcentral/xts_allocator_server)
