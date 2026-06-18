# DRM HAL — Vendor Conformance Test

A guide to testing a vendor's `com.rdk.hal.drm` implementation directly, below
OCDM and the media pipeline, using a VTS-style binder client.

Applies to interface version **0.1.0.0** (`drm/current`).

---

## Why test at this layer

The DRM HAL is the seam between the RDK middleware and the SoC vendor's DRM
library (the Widevine/PlayReady implementation running in or around the TEE).
A test that drives the HAL **directly** isolates the vendor implementation from
everything above it — OCDM, the GStreamer decryptor, Rialto, and the
application. If a frame decrypts here, every failure higher up is wiring rather
than crypto.

This mirrors the approach noted in the HAL documentation: the same Android VTS
methodology can be applied early in SoC bring-up, because this interface is a
near-identical port of Android's DRM/Crypto plugin model.

---

## What the test covers

| Area | Interface surface | Requirement |
|------|-------------------|-------------|
| Discovery & capabilities | `IDrmFactory.getSupportedCryptoSchemes()`, factory registration name | HAL.DRM.1 / HAL.DRM.2 |
| Mandatory properties | `IDrmPlugin.getPropertyString("vendor"/"version"/"description")` | — |
| Provisioning | `getPropertyByteArray("deviceUniqueId")`, `getProvisionRequest` / `provideProvisionResponse` | — |
| Session lifecycle | `openSession`, `getSecurityLevel`, `closeSession` | HAL.DRM.3 |
| Key flow | `getKeyRequest` → `provideKeyResponse` → `queryKeyStatus` → `removeKeys` | HAL.DRM.4 |
| Decryption | `IDrmFactory.createCryptoPlugin`, `ICryptoPlugin.setMediaDrmSession`, `ICryptoPlugin.decrypt` | HAL.DRM.5 |
| Secure-decoder policy | `requiresSecureDecoder`, `ICryptoPlugin.requiresSecureDecoderComponent` | — |
| Session accounting | `getNumberOfSessions` | — |

---

## Design: one binary, two schemes

The test is **parameterized over the registered scheme instance name** so a
single binary serves both bring-up and CI:

- **`clearkey`** — software, deterministic, no network. The "license response"
  is a ClearKey JWK Set fabricated locally (ClearKey is designed for this), so
  this configuration runs in CI and on an x86 simulation. It validates the test
  harness and the pipeline logic.
- **`widevine`** — runs on target silicon. Provisioning must be present, and the
  key exchange goes through a **real (test) Widevine license server** — the
  response is **not** fabricated, because device attestation is part of what is
  being validated. Secure-decode/SVP expectations are asserted at the hardware
  security levels.

```
        ┌─────────────── same VtsHalDrmTargetTest binary ───────────────┐
        │                                                               │
  clearkey  → SW_SECURE_CRYPTO → local JWK response   → CI / x86 sim     │
  widevine  → HW_SECURE_CRYPTO → test license server  → target silicon   │
        └───────────────────────────────────────────────────────────────┘
```

The standard system IDs used to select the scheme:

| Scheme | UUID |
|--------|------|
| ClearKey | `1077efec-c0b2-4d02-ace3-3c1e52e2fb4b` |
| Widevine | `edef8ba9-79d6-4ace-a3c8-27dcd51d21ed` |

---

## The key-injection flow

`provideKeyResponse` is the single point where content keys enter the HAL.

```
openSession(securityLevel)                 → sessionId
getKeyRequest(sessionId, initData,
              "video/mp4", STREAMING, {})   → KeyRequest{ request, requestType, defaultUrl }
  │
  ├─ clearkey: fabricate JWK Set locally  { "keys":[{ "kty":"oct","kid":..,"k":.. }],"type":"temporary" }
  └─ widevine: POST request blob to the (test) license server, take the body verbatim
  │
provideKeyResponse(sessionId, response)     → keySetId

createCryptoPlugin(uuid, initData)          → ICryptoPlugin
setMediaDrmSession(sessionId)               // bind crypto context to the keyed session
decrypt(DecryptArgs{ ... })                 // per-sample CENC decryption
```

For `clearkey`, the KID/key pair in the fabricated response must match the keys
used when packaging the test content (e.g. with Shaka Packager). For `widevine`,
`initData` is the CENC PSSH from the packaged asset.

---

## Two platform-specific seams

Everything in the test is portable **except** two hooks, which are genuinely
SoC-specific and left open on purpose:

1. **Buffer allocation.** `DecryptArgs.sourceBufferHandle` /
   `destinationBufferHandle` are opaque AVBuffer handles. Non-secure (ClearKey)
   is plain ashmem/dma-buf; the secure path uses the SoC secure allocator
   (via `gst-svp-ext`, e.g. `gst_svp_allocate_sec_mem` /
   `svp_allocate_secure_buffers`). This is where the SVP backend meets the test.

2. **License acquisition (Widevine only).** A plain forwarder: POST the opaque
   challenge to the test license server / proxy and return the raw body. It must
   **not** synthesize a license.

---

## The decrypt assertion (important)

The check in the decrypt test is asymmetric, and must be:

- **Non-secure (ClearKey):** read the destination buffer back and assert
  **bit-exact** plaintext against the known key/IV.
- **Secure / SVP (Widevine at HW levels):** the host **cannot** read the buffer.
  Assert the secure handle is valid and let the downstream HW decode (pipeline
  test) confirm correctness.

A test that attempts to read plaintext on the secure path is itself a defect.

---

## Provisioning — check this first

For Widevine L1, no license will issue until the device is provisioned (the
keybox in the SoC secure store). The most common bring-up failure is license
acquisition failing **before** decrypt is ever reached because the board carries
no/expired keybox. The `ProvisioningStateReadable` test reads `deviceUniqueId`
as an early signal; confirm with your SoC vendor whether the reference board has
a production or test keybox.

---

## Build & run

The AIDL must be built with the **NDK backend** (an `aidl_interface` module
emitting `-ndk`), and the test linked against `libbinder_ndk` and `libgtest`.

```sh
# default: clearkey only (CI / x86 sim)
./VtsHalDrmTargetTest

# target silicon: both schemes, real Widevine test server
VTS_DRM_INSTANCES=clearkey,widevine \
VTS_WV_LICENSE_URL=https://<your-test-proxy>/wv \
  ./VtsHalDrmTargetTest
```

Wire the binary into the HPK / VTS runner so it reports alongside the other
component certifications.

---

## Test ladder (where this sits)

This page covers **rung 1**. The full integration ladder:

1. **HAL / VTS (this page)** — vendor DRM HAL in isolation.
2. **OCDM** — `opencdm_gstreamer_session_decrypt()` through the OCDM-Widevine /
   OCDM-Clearkey plugin, in-place (HD) path.
3. **Pipeline** — full GStreamer pipeline (Rialto `rialtoserver` on target),
   HD in-place then UHD / SVP secure path.
4. **Application** — real player via EME end to end, including HDCP enforcement.

Run bottom-up: a pass at rung _n_ means rung _n−1_ is solid.

---

## Related

- Interface definition: `drm/0.1.0.0`
- `IDrmFactory.aidl`, `IDrmPlugin.aidl`, `ICryptoPlugin.aidl`
- RDK SVP design specification (in-place vs handle-based decryption)
- `gst-svp-ext` (secure buffer abstraction)
