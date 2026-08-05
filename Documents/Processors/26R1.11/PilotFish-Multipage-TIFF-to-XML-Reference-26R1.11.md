---
title: "PilotFish Multipage TIFF to XML Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **splits a multipage TIFF image** into individual pages and produces an XML document where each page is a Base64-encoded `<TIFFPage>` element. This enables XML-based processing of document images.

![At a glance (plain English)](../../_shared/overview-images/overview-multipage-tiff-to-xml.png){ width=95% }

- **Reads** a binary TIFF stream with multiple pages.
- **Extracts** each page as a separate TIFF image.
- **Base64-encodes** each page into `<TIFFPage>` elements.
- **Wraps** all pages in an `<XCSData>` root element.
- **Stores** the page count as a transaction attribute.

\newpage

# Purpose

Deep dive into **Multipage TIFF to XML** (`MultipageTIFFProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-imaging-1.0.0.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.imaging.MultipageTIFFProcessor` |
| Type string | `Multipage TIFF to XML` |
| Help ID | `console.processor.multipage_TIFF_to_XML` |
| Categories | `XML`, `FORMAT_CONVERSION` |

---

# 1. High-level behavior (`processData`)

1. Create `ImageInputStream` from `data.getDataStream()`.
2. Get `ImageReader` iterator; find the `com.sun` TIFF reader.
3. Count pages: `reader.getNumImages(true)`.
4. Open EIP cache `OutputStream` with `PrintWriter`.
5. Write `<XCSData>`.
6. For each page:
   - `reader.read(i)` -> `BufferedImage`.
   - Write image as TIFF to `ByteArrayOutputStream`.
   - Base64-encode bytes.
   - Write `<TIFFPage number="N" encoding="base64">...encoded...</TIFFPage>`.
7. Write `</XCSData>`, close.
8. Set attribute `com.pilotfish.eip.pageCount` to page count.
9. `data.setDataStream(cache.getInputStream())`.

---

# 2. Configuration reference

This processor has **no module-specific options**.

## 2.1 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

| Attribute key | Type | Value |
|---------------|------|-------|
| `com.pilotfish.eip.pageCount` | Integer | Number of TIFF pages |

---

# 4. Known quirks and caveats

1. **Requires com.sun TIFF reader** -- iterates readers until finding one with `com.sun` in the class name.
2. **Full in-memory** -- each page is read as a `BufferedImage`; high memory usage for large/high-res TIFFs.
3. **Base64 encoding** -- uses PilotFish's `Base64Utils`; output may differ from standard encoders.
4. **Page numbering** -- starts at 1 in XML (`number="1"`).

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Document imaging | Use for fax/scan TIFF files in healthcare/insurance workflows |
| Downstream processing | Parse `<TIFFPage>` elements in XSLT for per-page handling |
| Memory | Monitor heap for high-resolution multi-page TIFFs |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Multipage TIFF processor | `com/pilotfish/eip/modules/imaging/MultipageTIFFProcessor.java` |
| Module JAR | `xcs-modules-imaging-1.0.0.jar` |

*Deep-dive -- Multipage TIFF to XML Processor -- 26R1.11 -- August 2026.*
