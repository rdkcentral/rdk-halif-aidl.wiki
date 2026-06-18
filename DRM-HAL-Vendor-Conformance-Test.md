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

## Code examples

Excerpts from the full test (`VtsHalDrmTargetTest.cpp`, committed alongside this
page). These use the **libbinder C++ backend** — namespace `com::rdk::hal::drm`,
`android::sp<>`, `android::String16`, `android::binder::Status`,
`defaultServiceManager()` — matching what `rdk-halif-aidl` generates.

### Connect and create the plugin

```cpp
namespace drm = ::com::rdk::hal::drm;
using ::android::defaultServiceManager;
using ::android::interface_cast;
using ::android::sp;
using ::android::String16;
using ::android::binder::Status;

String16 name(("com.rdk.hal.drm.IDrmFactory/" + instance_).c_str());  // e.g. ".../clearkey"
ASSERT_TRUE(defaultServiceManager()->isDeclared(name));               // HAL.DRM.1
sp<drm::IDrmFactory> factory =
    interface_cast<drm::IDrmFactory>(defaultServiceManager()->waitForService(name));
ASSERT_NE(factory, nullptr);

sp<drm::IDrmPlugin> plugin;
Status st = factory->createDrmPlugin(UuidFor(instance_), String16("vts.drm.test"), &plugin);
ASSERT_TRUE(st.isOk()) << st.toString8().c_str();
```

Note the C++-backend call conventions: out-params are passed by pointer as the
last argument, every method returns `android::binder::Status`, AIDL `String`
maps to `String16`, `byte[]` to `std::vector<uint8_t>`, and `Uuid` (`byte[16]`)
to `std::array<uint8_t,16>`.

### The key-injection flow

`provideKeyResponse` is where content keys enter the HAL. On ClearKey the
response is fabricated locally; on Widevine it is the verbatim body from a real
test license server.

```cpp
std::vector<uint8_t> sid;
plugin->openSession(drm::SecurityLevel::SW_SECURE_CRYPTO, &sid);

drm::KeyRequest req;
std::vector<drm::KeyValue> opt;
plugin->getKeyRequest(sid, /*initData=*/kid, String16("video/mp4"),
                      drm::KeyType::STREAMING, opt, &req);   // req.request -> license server

std::vector<uint8_t> response =
    IsClearKey(instance_) ? FabricateClearKeyResponse()      // local headend stand-in
                          : AcquireFromTestLicenseServer(req); // real, forwarded only

drm::KeySetId keySetId;
plugin->provideKeyResponse(sid, response, &keySetId);        // <-- keys now loaded
```

The ClearKey response is just a JWK Set mapping KID to key — the KID/key here
must match what was used to package the test content:

```cpp
static std::vector<uint8_t> FabricateClearKeyResponse() {
    std::string json =
        "{\"keys\":[{\"kty\":\"oct\",\"kid\":\"" + B64Url(kCkKeyId) +
        "\",\"k\":\"" + B64Url(kCkKey) + "\"}],\"type\":\"temporary\"}";
    return {json.begin(), json.end()};
}
```

### Decrypt — with the asymmetric assertion

```cpp
sp<drm::ICryptoPlugin> crypto;
factory->createCryptoPlugin(UuidFor(instance_), /*initData=*/{}, &crypto);
crypto->setMediaDrmSession(sid);                       // bind crypto ctx to keyed session

bool secure = false;
crypto->requiresSecureDecoderComponent(String16("video/mp4"), &secure);

drm::DecryptArgs args;
args.secure = secure;
args.keyId   = kCkKeyId;                                // WV: KID from the PSSH
args.iv      = std::vector<uint8_t>(16, 0x00);          // per-sample IV from senc
args.mode    = drm::Mode::AES_CTR;                      // cenc; AES_CBC for cbcs
args.pattern = drm::Pattern{0, 0};                      // 0/0 cenc; e.g. 1/9 cbcs
args.subSamples = { drm::SubSample{/*clear*/32, /*enc*/(int32_t)cipher.size()} };
args.sourceBufferHandle      = buf.srcHandle;           // SoC buffer seam (see below)
args.destinationBufferHandle = buf.dstHandle;

int32_t bytesDecrypted = 0;
ASSERT_TRUE(crypto->decrypt(args, &bytesDecrypted).isOk());

if (!secure && IsClearKey(instance_)) {
    // non-secure: read the buffer back, assert bit-exact plaintext
} else {
    // secure/SVP: host cannot read plaintext; assert handle validity + downstream decode
    EXPECT_GE(bytesDecrypted, 0);
}
```

## Build

`rdk-halif-aidl` is a two-stage CMake build against an in-tree Android Binder
port (the `linux_binder` SDK). It does **not** use Android Soong / `aidl_interface`,
and the generated C++ uses the **libbinder C++ backend** (links `binder` and
`utils`) — not the NDK backend / `libbinder_ndk`. The conformance test is a
downstream consumer of the generated `libdrm-vcurrent-cpp.so` plus that SDK.

### 1. Build the Binder SDK (once)

```bash
./build_binder.sh            # Android Binder AIDL toolchain + binder libraries
```

### 2. Regenerate and build the DRM interface library

The generated C++ under `drm/current/{src,include}` is gitignored toolchain
output and is **not** present in a fresh clone — regenerate it first.

```bash
./build_interfaces.sh drm    # regenerate drm/current/{src,include}
./build_modules.sh drm       # compile -> out/target/lib/halif/libdrm-vcurrent-cpp.so
```

Cross-compile for target with the usual compiler env vars:

```bash
CC=aarch64-linux-gnu-gcc CXX=aarch64-linux-gnu-g++ ./build_interfaces.sh drm
```

### 3. Build the test as a consumer of the DRM library

The test's own `CMakeLists.txt` mirrors the module pattern: include the binder
SDK headers and the DRM `include/`, point at the binder + halif lib dirs, and
link `binder`, `utils`, `drm-vcurrent-cpp` and `gtest`.

```cmake
cmake_minimum_required(VERSION 3.16)
project(VtsHalDrmTargetTest LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)

add_executable(VtsHalDrmTargetTest VtsHalDrmTargetTest.cpp)

target_include_directories(VtsHalDrmTargetTest PRIVATE
    "${BINDER_SDK_DIR}/include/binder_sdk"
    "${HALIF_INCLUDE_DIR}"                 # drm/current/include
)
target_link_directories(VtsHalDrmTargetTest PRIVATE
    "${BINDER_SDK_DIR}/lib/binder"
    "${HALIF_LIB_DIR}"                     # out/target/lib/halif
)
target_link_libraries(VtsHalDrmTargetTest PRIVATE
    binder utils drm-vcurrent-cpp gtest gtest_main
)
```

```bash
cmake -S . -B build \
    -DBINDER_SDK_DIR=/path/to/out/target \
    -DBINDER_SDK_INCLUDE_DIR=/path/to/out/build \
    -DHALIF_LIB_DIR=/path/to/out/target/lib/halif \
    -DHALIF_INCLUDE_DIR=/path/to/drm/current/include
cmake --build build
```

> **Backend note.** Because the bindings are the libbinder C++ backend, the test
> uses `defaultServiceManager()` / `getService(String16("com.rdk.hal.drm.IDrmFactory/<instance>"))`,
> the `com::rdk::hal::drm` namespace, `android::binder::Status`, and
> `ProcessState::self()->startThreadPool()` — **not** the NDK
> `AServiceManager_*` / `::ndk::ScopedAStatus` / `aidl::` APIs.

## Run

```bash
# default: clearkey only (deterministic / x86 sim)
./build/VtsHalDrmTargetTest

# target silicon: both schemes, real Widevine test server
VTS_DRM_INSTANCES=clearkey,widevine \
VTS_WV_LICENSE_URL=https://<your-test-proxy>/wv \
  ./build/VtsHalDrmTargetTest
```

This repo wires nothing into CI — its own checks are on-demand shell scripts
(`tests/smoke_test.sh`, `tests/fake-yocto/`) that assert the libraries build.
The conformance test is an additional consumer binary: run it by hand on target,
or wire it into your integration rig / HPK certification flow. There is no
Android-style VTS runner or `atest` in this repository.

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
- [https://github.com/rdkcentral/rdk-halif-aidl/wiki/VtsHalDrmTargetTest.cpp](https://github.com/rdkcentral/rdk-halif-aidl/wiki/VtsHalDrmTargetTest.cpp)