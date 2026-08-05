---
title: "PilotFish HTTP Get Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **scheduled web page fetcher**. Unlike HTTP Post, this listener acts as an HTTP **client**: on each polling interval it GETs a URL you provide and starts a transaction with the response body.

![At a glance (plain English)](../../_shared/overview-images/overview-http-get-listener.png){ width=95% }

- **Polls** a full URL (including query parameters) on an interval.
- **Captures** response body and HTTP status as transaction input.
- **Maps** response headers to `com.pilotfish.GETResponseHeaders.*` attributes.
- **Supports** Basic auth, proxy, and SSL trust options.

\newpage

# Purpose

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-http-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.http.HttpGetListener` |
| Listener type string | `HTTP Get` |
| Help ID | `console.listener.get` |

---

# 1. High-level behavior

1. **`engageListener`:** schedules `doListening` at **Polling interval** (seconds); first run after 1 second.
2. Each poll: build Apache HttpClient GET to **Request path** URL.
3. Apply proxy, Basic auth (preemptive), SSL trust/hostname options.
4. Status 200-399 -> copy entity body to cache -> `dispatchListeners` with attributes.
5. Status ≥400 -> `IOException` with error message built from response -> `notifyListenersOnError`.

---

# 2. Configuration reference

| Label | Tag | Default | Tab | Notes |
|-------|-----|---------|-----|-------|
| Request path | `RequestPath` | `""` | Basic | Full URL to GET; required |
| Polling interval | `PollingInterval` | `10` | Basic | Seconds between polls |
| Use Basic Authentication | `USE_BASIC_AUTH` | false | Authentication | Shows user/pass/realm |
| Username | `UserName` | `""` | Authentication | Required when auth on |
| Password | `Password` | `""` | Authentication | Required when auth on |
| Authentication Realm | `REALM` | `""` | Authentication | Empty -> `AuthScope.ANY_REALM` |
| Proxy Host | `Proxy` | `""` | Proxy | |
| Proxy Port | `ProxyPort` | `80` | Proxy | |
| Proxy User | `ProxyUser` | `""` | Proxy | NTCredentials when set |
| Proxy Password | `ProxyPassword` | `""` | Proxy | |
| URL Param Encoding | `UrlParamEncoding` | `UTF-8` | Encoding | For URIBuilder params |
| Error Response Encoding | `ErrorResponseEncoding` | `UTF-8` | Encoding | Error body serialization |
| Trust self-signed certs | `TrustSelfSignedCerts` | false | Advanced | TrustSelfSignedStrategy |
| Validate SSL Hostnames | `ValidateHostname` | true | Advanced | false -> NoopHostnameVerifier |

---

# 3. Response header attributes

Each response header -> `com.pilotfish.GETResponseHeaders.{Name}`. Duplicate header names get indexed: `com.pilotfish.GETResponseHeaders.1.{Name}`, etc.

Also sets `com.pilotfish.HTTPResponseCode` and registered `com.pilotfish.RequestPath`.

---

# 4. Known quirks

1. **Polling in seconds** (unlike EvalXML listeners using ms internally).
2. **Only 2xx-3xx succeed** -- 404 throws error (no "handle bad response" option).
3. **Preemptive Basic auth** via `HttpUtils.PreemptiveAuthInterceptor`.
4. **SSLAuthUtil.adjustForBackwardsCompatibility** on `readConfiguration`.
5. **No synchronous HTTP response** -- this is outbound-only; no servlet registration.

---

# 5. Operational recommendations

| Goal | Settings |
|------|----------|
| Internal HTTPS with self-signed | Trust self-signed certs true; validate hostname as needed |
| Authenticated API poll | USE_BASIC_AUTH + credentials |
| Corporate egress | Proxy Host/Port/User |
| High-frequency poll | Tune Polling interval + throttling (base listener) |


# Inherited AbstractListener options

From `AbstractListener.getBaseConfiguration()` (Advanced, Throttling, Inactivity, Scheduling tabs):

| Label | Tag | Default |
|-------|-----|---------|
| Initialize on trigger only | `IS_TRIGGERABLE_LISTENER` | false |
| Allow command-line invocation | `CLIAllowed` | false |
| Restart on listening error | `RESTART_ON_ERROR_TAG` | false |
| FIFO Queue Name | `FIFOQueueName` | `""` |
| FIFO Queue Delay | `FIFOQueueDelay` | `500` |
| Throttling Mode | `ThrottlingMode` | None |
| Throttling Mechanism | `ThrottlingMechanism` | Blocking |
| Max Concurrent Messages | `ThrottlingConcurrentMessages` | `1` |
| Timed Emission Interval | `ThrottlingTimedInterval` | `1` |
| Synchronous Timeout Interval | `ThrottlingSynchronousTimeout` | `60` |
| Enable Inactivity Monitor | `CheckInactivity` | false |
| Min. Transactions to Expect | `InactivityTransactionCount` | `1` |
| Monitoring Interval | `InactivityPolling` | `500` |
| Excluded Days / Dates | `InactivityExcludedDays`, `InactivityExcludedDates` | `""` |
| Start / End schedule | Scheduler items | -- |

Scheduling uses Quartz cron when configured; polling listeners also honor engage/disengage lifecycle.


---

# 6. Source index

| Topic | Path |
|-------|------|
| HttpGetListener | `com/pilotfish/eip/modules/http/HttpGetListener.java` |
| HttpUtils | `com/pilotfish/eip/modules/http/HttpUtils.java` |

*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*
