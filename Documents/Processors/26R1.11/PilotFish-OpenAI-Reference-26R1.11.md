---
title: "PilotFish OpenAI Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

OpenAI is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-openai.png){ width=95% }

\newpage

# Purpose

Deep dive into **OpenAI** processor (`OpenAIProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-openai-1.0.0.jar` |
| Implementation class | `com.pilotfish.eip.modules.openai.OpenAIProcessor` |
| Type string | `OpenAI` |
| Description | Interacts with the OpenAI Service to send messages and returns a response |

---

# 1. Conceptual model

```text
Prompt text  --->  OpenAIWebClient  --->  ChatCompletion API  --->  XML or JSON response
```

---

# 2. High-level behavior (`processData`)

1. Read all configuration values (Request ID, API Key, Prompt, Model, Max Tokens, Output format).
2. Create `OpenAIWebClient` with the API key.
3. Build a `ChatCompletionRequest` with a single `user` role message containing the prompt.
4. Call `client.chatCompletionRequest(request)`.
5. If **Output as JSON** is true, serialize response via Jackson `ObjectMapper`.
6. Otherwise, marshal response to XML via JAXB (`JAXBUtils.marshallToString`).
7. Set the serialized response as the transaction data stream (UTF-8).
8. Close the `OpenAIWebClient` in the `finally` block.

---

# 3. Configuration reference

## 3.1 Request Identifier

| Property | Value |
|----------|-------|
| **UI label** | Request Identifier |
| **Tag** | `REQUEST_ID` |
| **Type** | String |
| **Default** | `PilotFish Request` |
| **Required** | yes |
| **Tooltip** | Unique Identifier representing the entity that initiated the api request |

## 3.2 Prompt

| Property | Value |
|----------|-------|
| **UI label** | Prompt |
| **Tag** | `PROMPT` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |
| **Tooltip** | Text used to get a response back from OpenAI |

## 3.3 Model

| Property | Value |
|----------|-------|
| **UI label** | Model |
| **Tag** | `MODEL` |
| **Type** | String |
| **Default** | `gpt-3.5-turbo` |
| **Required** | yes |
| **Tooltip** | Model to run the prompt against |

## 3.4 API Key

| Property | Value |
|----------|-------|
| **UI label** | API Key |
| **Tag** | `API_KEY` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |
| **Tooltip** | API key used with OpenAI service |

## 3.5 Max Tokens

| Property | Value |
|----------|-------|
| **UI label** | Max Tokens |
| **Tag** | `MAX_TOKENS` |
| **Type** | Integer |
| **Default** | `64` |
| **Required** | yes |
| **Tooltip** | The number of tokens to put towards a request. One token is about 4 characters of text. |

## 3.6 Output Result in JSON Format

| Property | Value |
|----------|-------|
| **UI label** | Output Result in JSON Format |
| **Tag** | `OUTPUT_AS_JSON` |
| **Type** | Boolean |
| **Default** | `false` |
| **Tab** | Advanced |
| **Tooltip** | Outputs the response from OpenAI in JSON instead of XML |

## 3.7 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

1. **Single-message only** -- always sends one `user` message; no conversation history.
2. **Default model** -- `gpt-3.5-turbo` may be outdated; override via Model field.
3. **JAXB context** -- lazily initialized and cached on first non-JSON call.
4. **Client always closed** -- connection is not pooled between calls.
5. **Error wrapping** -- all HTTP, JAXB, and IO errors wrapped in `EIPException`.

---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Production keys | Store API Key in encrypted properties or vault |
| Token budget | Set Max Tokens appropriately for your use case |
| JSON output | Enable for downstream JSON processors |
| Rate limits | Add Pause processor or throttling before OpenAI calls |

---

# 7. Source index

| Topic | Path |
|-------|------|
| OpenAI Processor | `com/pilotfish/eip/modules/openai/OpenAIProcessor.java` |

*Deep-dive -- OpenAI Processor -- 26R1.11 -- August 2026.*
