---
title: "PilotFish MD5 Hashing Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **computes an HMAC-MD5 hash** of the transaction data using a configured secret key and replaces the data stream with the raw hash bytes. This is useful for message authentication or integrity verification.

![At a glance (plain English)](../../_shared/overview-images/overview-md5-hashing.png){ width=95% }

- **Reads** the entire data stream into a byte array.
- **Computes** HMAC-MD5 using the configured key.
- **Replaces** the data stream with the hash result (raw bytes).

\newpage

# Purpose

Deep dive into **MD5 Hashing** (`MD5HashingProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.7.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.MD5HashingProcessor` |
| Type string | `MD5 Hashing` |
| Help ID | `console.processor.md5hashing` |
| Categories | `ENCRYPTION` |

---

# 1. High-level behavior (`processData`)

1. `cloneAndCloseFileInputStream(data.getDataStream())` -> safe InputStream.
2. `DataUtil.readBytes(stream)` -> `byte[] copy`.
3. Create `SecretKeySpec` from **MD5 Key Value** bytes with algorithm `"HmacMD5"`.
4. `Mac.getInstance("HmacMD5")` -> `init(key)` -> `doFinal(copy)`.
5. `data.setDataStream(new ByteArrayInputStream(hashBytes))`.

---

# 2. Configuration reference

## 2.1 MD5 Key Value

| Property | Value |
|----------|-------|
| **Tag** | `MD5_KEY_TAG` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes (checked by `isConfigurationComplete`) |

## 2.2 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **HMAC-MD5, not plain MD5** -- despite the name, this uses keyed HMAC-MD5, not a simple MD5 digest.
2. **Raw bytes output** -- the data stream becomes raw hash bytes (16 bytes); pair with Hex Output or Base64 for readable form.
3. **Key as string bytes** -- the key is `getBytes()` of the configured string using platform default charset.
4. **Full in-memory** -- entire payload is read into a byte array before hashing.
5. **MD5 is considered weak** -- not recommended for security-critical applications; prefer SHA-256.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Message integrity | Use as a checksum; store hash in an attribute for comparison |
| Readable output | Chain with Hex (Output) or Base64 processor |
| Security | Consider using a stronger algorithm if possible |

---

# 6. Source index

| Topic | Path |
|-------|------|
| MD5 Hashing processor | `com/pilotfish/eip/modules/other/MD5HashingProcessor.java` |

*Deep-dive -- MD5 Hashing Processor -- 26R1.11 -- August 2026.*
