# Whitepaper: Open source in the Brick Model

*One gate, two sets, our own clock.*

*An engineering deep dive. It uses the words of [The Brick Model](https://github.com/rdkcentral/rdk-halif-aidl/wiki/Whitepaper:-The-Brick-Model-%E2%80%94-how-the-RDK-stack-is-built,-versioned,-tested-and-released): brick, group, wall, gold section, store and pick list.*

## Summary

Open-source software is made of bricks like any other: each has a name and a fixed version. Four rules are added for it.

| Rule | What it fixes |
| --- | --- |
| **One gate.** The OSS Group signs every open-source brick in, against written acceptance criteria. | Who decides what ships |
| **Two sets.** Only the supported set ships. The open set is for building and trying. | What carries a promise of tests and security fixes |
| **Built once by each wall.** A wall that picks a brick configures it, builds it and stores the package. It is never built again. | Where the binary comes from |
| **Our own clock.** Each wall pins its own open-source versions in its pick list. The build tools do not choose them. | When a version changes, and why |

## Three sizes

![Three sizes of open source](images/brick-model/p20-oss-scale.png)

Open source in a product runs to hundreds of bricks, so every picture on this page says which size it is about, in the strip at its top right.

| Size | What it is | What happens at this size |
| --- | --- | --- |
| One brick | One component at one version | Asked for, tested, signed in, picked by a wall |
| A group | Bricks released together, each at its own version | Tested and signed in as one unit |
| All open source | The supported set: every brick and group that has passed | Nothing. It is a catalogue, and grows one brick or group at a time |

## 1. One gate

![Open source comes in through one gate](images/brick-model/p13-oss-gate.png)

A request for a new open-source brick, or for a newer version of one, can come from three places.

| Who asks | Typical reason |
| --- | --- |
| The community | A newer upstream release, or a fix made upstream |
| A product | A requirement that needs a feature of a newer version |
| An engineering team | A feature under development depends on it |

The OSS Group consumes the brick, tests it and approves it against written acceptance criteria, which cover the features it is needed for and its security fixes. What it approves is the source at one fixed version, ready for a wall to use. Nothing open-source reaches a product any other way.

## 2. Two sets

![Two sets of open source; only one ships](images/brick-model/p16-oss-tiers.png)

| | Supported set | Open set |
| --- | --- | --- |
| How a brick gets in | Signed in by the OSS Group | Anyone may add it |
| Owning team | Required | None |
| Tests | Compatibility-tested at every release | None promised |
| Security fixes | For as long as a product uses the version | None promised |
| May go into a product | Yes | Never |
| May depend on | Supported bricks only | Anything |

A supported brick may not depend on an open one. If it needs one, that brick goes through the gate too, so the whole set of bricks a product ships is owned and tested.

## 3. The life of a version

![The life of one version](images/brick-model/p17-oss-life.png)

The unit that moves is one version of one brick, not the brick as a whole. The supported set is a catalogue, not a release train, so it can hold several versions of the same brick at once. An older version stays in it, and keeps getting security fixes, for as long as a wall in a shipping product uses it. When no wall uses it any more, it goes back to the open set.

## 4. The gate is also a test

![The gate is also a test](images/brick-model/p18-oss-test.png)

At every release of an open-source brick or group, the OSS Group tests it for compatibility at two levels.

| Level | What is tested |
| --- | --- |
| Brick | The brick on its own, at its new version |
| Group | Each group the brick belongs to, at the versions released together |

A security fix to a supported version is a new release of that brick, so it passes the same test before a wall can pick it.

## 5. Built once by each wall

![Approved once; built once by each wall](images/brick-model/p21-oss-build-once.png)

Approval does not build the brick for a product. Each wall that picks an approved brick does that once, for itself.

| Step | Vendor wall | Middleware wall |
| --- | --- | --- |
| Configure | For the SoC ideally; for the platform at worst | For the middleware |
| Build | Once, for 32-bit and 64-bit as required, ideally with common compiler switches | The same |
| Store | In the opkg package repository | In the opkg package repository |
| Use | Taken into the vendor wall from the repository | Consumed into the middleware wall from the repository |

After that the brick is never built again. Every later release of the wall, and every product image, uses the stored package.

## 6. Each wall, its own copies, its own clock

![Each wall picks its open source on its own clock](images/brick-model/p15-oss-clock.png)

Each wall carries its own copies of the open-source libraries it uses, and its pick list names their versions. A version in a wall changes only for one of two reasons.

| Reason | Example |
| --- | --- |
| A product requirement for that wall | A feature needs a newer version of a library |
| A security fix serious enough to need it | A vulnerability in the version the wall ships |

The walls therefore move separately. A vendor wall may keep the versions it picked years ago while the middleware wall picks newer ones, and one product image can hold two versions of the same library, one in each wall.

![Each brick is consumed on its own cadence](images/brick-model/p22-oss-cadence.png)

Inside a wall, each brick is consumed on its own cadence too. A wall release changes only the bricks its pick list changes, each for its own reason, and a newer version of one brick never brings newer versions of the others with it.

The exception is the gold section. Only libraries that the walls share live there, and they change on a long cadence, at a new generation.

## 7. Independent of the build system

![The pick list decides; the build tools only pack](images/brick-model/p19-oss-build.png)

The build tools (Yocto and OpenEmbedded) have releases of their own, and each release offers newer open-source versions. Those versions never enter a product because the tools moved.

| | Decides the version | Does the work |
| --- | --- | --- |
| Pick list | Yes: it names every open-source version in the wall | |
| Build tools | No | Build the named version once for the wall, and pack what the pick list names |

A wall can move to a newer release of the build tools and keep every open-source version it had. It can also take one newer library without moving the tools.

## 8. A security fix after approval

![A security fix after approval](images/brick-model/p23-oss-security-fix.png)

A fix to a brick that is already in the supported set is a new version of that brick, and takes the same path as any version.

| Step | Who | What happens |
| --- | --- | --- |
| 1 | Upstream | A fix for a vulnerability (CVE) is published |
| 2 | OSS Group | Takes the fix into each version a wall uses, tests the brick and its groups, and approves the new version |
| 3 | Each wall that uses it | Names the new version in its pick list, configures it as before, builds it once, and stores the package |
| 4 | Layer Release Manager | Tests the wall again and releases it as a new wall version |
| 5 | Release Manager | Takes the new wall into the product, and rolls it out in stages |

A wall that does not use that version does nothing.

## How Ubuntu does the same thing

Ubuntu governs its open source with the same two sets. The table gives the matching rule and where Ubuntu states it.

| Brick Model | Ubuntu | Source |
| --- | --- | --- |
| Supported set | `main`: supported by Canonical | [Package archive](https://ubuntu.com/project/docs/how-ubuntu-is-made/concepts/package-archive) |
| Open set | `universe`: maintained by the community | [Package archive](https://ubuntu.com/project/docs/how-ubuntu-is-made/concepts/package-archive) |
| The gate | Main Inclusion Review (MIR), carried out by the MIR team | [Main Inclusion Review](https://ubuntu.com/project/docs/MIR/main-inclusion-review/) |
| Owning team required | An owning team is mandatory for a package in `main` | [MIR reporter's template](https://ubuntu.com/project/docs/MIR/mir-reporters-template/) |
| Tests required | A non-trivial test suite is required | [MIR reporter's template](https://ubuntu.com/project/docs/MIR/mir-reporters-template/) |
| Supported may not depend on open | Code and runtime dependencies must be in `main`; build-only dependencies may be in `universe` | [Main Inclusion Review](https://ubuntu.com/project/docs/MIR/main-inclusion-review/) |
| A fix to a released version is tested before use | A stable release update waits at least 7 days in `proposed` | [Stable release updates](https://documentation.ubuntu.com/project/SRU/stable-release-updates) |

## Open issues

| Issue | Owner |
| --- | --- |
| The written acceptance criteria: the checklist a brick must pass to be signed in | OSS Group |
| What the compatibility test covers at brick and at group level | OSS Group |
| Whether build-only dependencies of a supported brick may come from the open set, as in Ubuntu | OSS Group |
| Which open-source libraries change between releases of the build tools | Architecture |
| How two versions of one library sit in one image, one in each wall | Architecture |
| The common compiler switches, and how 32-bit and 64-bit packages are laid out in the opkg repository | Architecture |
| Who watches upstream for vulnerabilities in supported bricks, and how soon a fix must reach a wall | OSS Group |
| What makes a security fix serious enough for a wall to take it | OSS Group |
| Who, outside the owning team, may change a supported brick | OSS Group |

## The words

| Word | Meaning |
| --- | --- |
| OSS Group | The group that tests open-source bricks and groups for compatibility at every release, signs them into the supported set against acceptance criteria, and keeps the catalogue of supported versions |
| Supported set | Open-source bricks the OSS Group has signed in: owned, tested and security-fixed. The only open source a product may use. Like Ubuntu's `main` |
| Open set | Open-source bricks engineers may build with and try, with no promise. Never ships. Like Ubuntu's `universe` |
| Open-source gate | The OSS Group's sign-in of a brick or group; if it fails, the brick stays out of the supported set |
