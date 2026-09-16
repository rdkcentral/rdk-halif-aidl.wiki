# Whitepaper: Backwards Compatibility — the promise, the cost, and the platform decision

- **Type**: Product Whitepaper
- **Audience**: Product and programme. Technical readers welcome; no engineering background assumed
- **Purpose**: To explain what our interface contracts promise, what that promise costs us, and
  the one decision it needs from product — where the platform itself is allowed to break

---

## Executive Summary

A frozen interface never breaks. That promise is the whole reason the vendor layer is cheap, and
everything we want from a HAL rests on it holding.

Keeping the promise has an exact and unforgiving meaning: **we may only add, and we may never
remove.** When we genuinely need to change our mind, we do not edit the interface — we publish a
second one beside the first and let consumers move at their own pace. That works, and it costs us
two of everything for as long as both are in use.

We have not made the permanent promise yet, and that is deliberate. Getting the shape right now
costs a rebuild; getting it wrong and correcting it later costs a second interface, forever.

The gap is one layer up. Every one of these rules governs a single interface. **Nothing defines
where the platform is allowed to break.** Android does this deliberately at V12, V13, V14. We
have no equivalent, and until we do, every genuine need for a clean break has nowhere to land.
Defining what an RDK major release is permitted to change is a product decision, and this paper
asks for it.

---

## 1. The promise

An interface is a contract between us and a silicon vendor. Once we freeze one, we are telling
every vendor and every OEM: *build against this, and it will keep working.*

That promise is what makes the vendor layer cheap:

- A vendor implements once, rather than re-implementing for each consumer that comes along.
- An OEM upgrades middleware without renegotiating with silicon.
- A device already in the field keeps working when the software above it moves on.

Every benefit we claim for a HAL is downstream of the promise holding. Break it once and the
vendor's estimate for the next component goes up, because they now price in the risk of doing
the work twice.

---

## 2. What the promise forbids

"It will keep working" is stricter than most people expect.

**We may only add.** New capabilities are appended to an existing interface. That is the entire
list of permitted changes.

**We may never remove, rename, reorder or change the shape of anything.** Not a call nobody uses.
Not a field we regret. Not a name we got wrong on the first pass. The moment a contract is
frozen, everything in it is permanent.

The reason is not tidiness, it is control. **We do not choose who implemented the interface, and
we do not choose when they next rebuild.** A vendor who shipped against last year's contract is
entitled to have it still mean what it meant. Android governs the same kind of interface with the
same rule, for the same reason.

> **The consequence product should hear: a tidy-up is never available to us. A frozen interface
> only ever grows.**

---

## 3. How we change our mind

We publish a second interface beside the first.

The original keeps working and keeps its consumers. The new one carries the redesign. Consumers
move when their own plans allow, and nothing breaks on the way across. In time the old one falls
out of use — but it stays published, because it must.

This is well understood and entirely manageable. What it is not is free.

> **The cost: for as long as both are in use we carry two interfaces, two implementations and two
> sets of tests — and we ask vendors to do the same.**

That cost is the real argument for spending time on the shape of an interface *before* it is
frozen rather than after. It is the same correction either way; only the price changes.

---

## 4. Where we are today

We have not made the permanent promise yet, and that is a deliberate position rather than a
delay.

Every component is currently in a **pre-freeze** state where breaking changes are still allowed.
We are still learning what each interface should be — from the vendors implementing it, from the
middleware consuming it, and above all from the second and third silicon platform, which is where
the assumptions baked in by the first one become visible.

**A change made now costs a rebuild. The same change made after freezing costs a second
interface, permanently.** That difference is why we are in no hurry to freeze.

Two things about this are easy to get wrong, and both matter for planning:

**Freezing is per component, not a programme milestone.** A component freezes when it is ready —
reviewed, implemented on more than one silicon platform, signed off. It does not wait for the
others. We will run a mixed estate of frozen and unfrozen components for a long time. That is the
intended state, not a transitional mess to be cleared.

**"Everything frozen" is a milestone, not a gate.** Nothing is held back waiting for it, and no
plan should be built on it as a dependency.

---

## 5. The missing layer

Everything above governs a single interface. Nothing above says anything about the platform, and
that is the gap.

Android does not only ever add. It ships V12, V13, V14 — and at each of those boundaries it
breaks things **on purpose**. A deliberate, scheduled, announced break is how a platform absorbs a
change too large to add: a new graphics baseline, a new security model, a capability that cannot
be bolted onto the existing shape without disfiguring it.

We have the first half of that model and not the second. We have a firm rule that individual
interfaces may not break, and **no defined place where the platform is allowed to.**

The failure mode is predictable, and we are already close to it. A genuine need to make a clean
break has nowhere to land, so one of two things happens: it is absorbed as yet another addition
to an interface that is already carrying too many, or it is argued about indefinitely because
there is no forum in which "yes, and it lands in the next major" is an available answer.

> **What is needed is a definition of what RDK9 is, and what RDK10 is — not dates, but a
> statement of what each major release is permitted to change.**

If we decide that RDK10 takes a new graphics baseline, then it is understood from the outset that
middleware and possibly the application layer change with it, and every team plans against that.
The break becomes a product decision taken once, in the open, with a date attached — instead of a
long series of quiet engineering compromises that nobody ever chose.

---

## 6. Decisions requested

1. **Agree that platform majors exist and are allowed to break.** Without somewhere for pressure
   to go, the only place it can go is into interfaces we have promised not to break.
2. **Decide what defines an RDK major** — which classes of change earn one, and what a consumer
   should expect to re-do when one lands.
3. **Accept the cost of getting the shape right before freeze.** Time spent now is the cheapest
   this correction will ever be.

---

## 7. What this does not change

Nothing here slows current delivery, and nothing here is new process for engineering. The rules
governing individual interfaces are already written down, already followed, and already working.

What is missing is the layer above them — and that layer is a product decision, not an
engineering one.

---

## Document History

| Date | Author | Comments |
| --- | --- | --- |
| 16th September 2026 | G. Weatherup | Initial revision |
