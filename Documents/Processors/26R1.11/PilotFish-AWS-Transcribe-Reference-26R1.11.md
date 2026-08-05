---
title: "PilotFish AWS Transcribe Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **initiates an AWS Transcribe job** to convert speech in an audio file (already on S3) to text. It starts the asynchronous job and returns -- the transcription result is written to an output S3 bucket.

![At a glance (plain English)](../../_shared/overview-images/overview-aws-transcribe.png){ width=95% }

- **Starts** a transcription job on AWS Transcribe.
- **References** an audio file already uploaded to S3.
- **Specifies** language, media format, and output bucket.
- **Does not wait** for job completion (fire-and-forget).

\newpage

# Purpose

Deep dive into **AWS Transcribe** (`AwsTranscribeProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-aws-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.aws.transcribe.AwsTranscribeProcessor` |
| Processor type string | `AWS Transcribe` |
| Categories | `AWS, CLOUD` |

---

# 1. High-level behavior (`processData`)

1. Read Job Name, Source Object, Output Bucket, Language, and Media Format from config.
2. Build Media object with `s3://` + source object URI.
3. Parse MediaFormat from configured string.
4. Build StartTranscriptionJobRequest with job name, media, format, output bucket.
5. Handle language:
   - "Auto" -> identifyLanguage=true
   - "Auto Multiple" -> identifyMultipleLanguages=true
   - Otherwise -> set specific LanguageCode
6. Build TranscribeClient with credentials and region.
7. Call `client.startTranscriptionJob(request)`.
8. Close client.
9. Transaction data stream is NOT modified.

---

# 2. Configuration reference

## 3.1 AWS Credentials (shared)

Provided by `AwsCredentialsHelper.getCredentialDescriptor()`.

## 3.2 Transcription Job Name

| Property | Value |
|----------|-------|
| **UI label** | Transcription Job Name |
| **Tag** | `JobName` |
| **Type** | String |
| **Required** | yes |
| **Tooltip** | Unique ID of the transcription job. |

## 3.3 Source Audio S3 Object

| Property | Value |
|----------|-------|
| **UI label** | Source Audio S3 Object |
| **Tag** | `SourceObject` |
| **Type** | String |
| **Required** | yes |
| **Tooltip** | S3 bucket object location. Format: bucketName/path/to/object.mp3 |

## 3.4 Transcription Output Bucket

| Property | Value |
|----------|-------|
| **UI label** | Transcription Output Bucket |
| **Tag** | `OutputBucket` |
| **Type** | String |
| **Required** | yes |
| **Tooltip** | S3 bucket name (no sub-folders) for transcription output. |

## 3.5 Input Language

| Property | Value |
|----------|-------|
| **UI label** | Input Language |
| **Tag** | `InputLanguage` |
| **Type** | Multiple choice |
| **Choices** | `Auto`, `Auto Multiple`, + all AWS LanguageCode values |
| **Default** | `Auto` |
| **Tooltip** | Language of spoken audio in the input file. |

## 3.6 Input Media Format

| Property | Value |
|----------|-------|
| **UI label** | Input Media Format |
| **Tag** | `InputMediaFormat` |
| **Type** | Multiple choice |
| **Choices** | All AWS MediaFormat values (MP3, MP4, WAV, FLAC, OGG, AMR, WEBM) |
| **Default** | `MP3` |
| **Tooltip** | Media format of the input file. |

## 3.7 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Fire-and-forget** -- does not poll for completion; use a separate route to check status.
2. **Audio must be on S3** -- upload file to S3 first (use AWS S3 transport).
3. **Job names must be unique** -- reusing a name causes AWS API error.
4. **No data stream change** -- transaction body passes through unmodified.
5. **Output bucket only** -- no sub-folder specification for output.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| End-to-end transcription | Upload to S3 -> start job -> poll with separate route -> download result |
| Unique job names | Use transaction ID or timestamp in expressions |
| Multi-language | Use Auto Multiple for mixed-language audio |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| AWS Transcribe | `com/pilotfish/eip/modules/aws/transcribe/AwsTranscribeProcessor.java` |
| Module JAR | `xcs-modules-aws-1.0.1.jar` |

---

*Deep-dive documentation -- AWS Transcribe Processor -- 26R1.11 -- August 2026.*
