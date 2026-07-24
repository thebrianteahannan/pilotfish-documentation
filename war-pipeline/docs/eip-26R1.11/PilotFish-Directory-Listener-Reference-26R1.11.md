---
title: "PilotFish Directory Listener -- Reference (26R1.11 from WAR)"
author: "Derived from decompiled eiPlatform WAR"
date: "July 24, 2026"
geometry: margin=1in
fontsize: 11pt
---

# Purpose

This document is a deep dive into the **Directory / File** listener as shipped in **`eip.war.hs.26R1.11`** (version **26R1.11**). It was produced by unpacking the WAR, decompiling `xcs-modules-file-1.0.1.jar` and `xcs-core` with **CFR 0.152**, then extracting configuration descriptors, transaction attributes, and runtime behavior from the recovered Java.

**Compare with:** the earlier hand-authored doc from the XCS Git tree remains at `PilotFish-Directory-Listener-Reference.pdf` (not overwritten).

| Field | Value |
|-------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module class | `com.pilotfish.eip.modules.file.DirectoryListener` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |
| Listener type string | `Directory / File` |
| Description | Monitors a specified directory for new files. |
| Help ID | `console.listener.directory` |
| Decompiler | CFR 0.152 |
| Decompiled source | `war-pipeline/decompiled/eip-26R1.11/.../DirectoryListener.java` |

> Banner: behavior is recovered from bytecode. Formatting differs from original source; critical edge cases should be validated at runtime when upgrading.

---

# 1. High-level behavior (from decompiled methods)

1. **`engageListener`:** reads `PollingInterval`; starts a **single-thread** `ScheduledExecutor` via `NTMThreadFactory`; `scheduleAtFixedRate(doListening, 1s, interval SECONDS)`.
2. **`doListening`:** `initializeData` / `checkRequiredData`; enforces Synchronous => Max Transactions Per Run == 1; either processes `FullPathToFile` when `UseFullFilePath=Enabled`, or polls `PollingDirectory`.
3. **`listenOnDirectory`:** applies `FileFilter.accept`, optional modified-time sort, caps file count by `SerializedTransactionsTag`, optional combine/header, optional sub-folder recursion.
4. **`processFile`:** builds attributes; wraps file in `AutoDeleteFileInputStream` for Delete/Move/Keep; copies into EIP cache; `sendTransactions`.
5. **`sendTransactions`:** optional Tokenizers (not with sync); else sync `dispatchForSynchronousResponse` or async `dispatchListeners`.
6. **`disengageListener`:** shuts down the scheduler.

**Critical design point (unchanged in 26R1 bytecode):** Post-process Delete/Move runs in `AutoDeleteFileInputStream.close()` after the listener copies bytes into the transaction cache -- **not** after the full route/transport succeeds.

---

# 2. Configuration items extracted from `getConfigurationDescriptor()`

Extracted **24** DirectoryListener-owned items (heuristic parse of decompiled descriptor).

## 2.1 Tab: BASIC

| Label | Property tag | Kind | Default | Tooltip |
|-------|--------------|------|---------|---------|
| Polling interval | `PollingInterval` | Time | `30` | How often the directory is polled for new files. |
| Polling directory | `PollingDirectory` | Path | `` | The directory path to be polled. |
| Path to file/folder | `FullPathToFile` | Path | `` | The path to the file to be picked up. |
| File/folder name restriction | `FileNameRestriction` | String | `` | An expression which must be contained by a file name to be picked up. |
| Tokenizers | `Tokenizers` | String | `` | Tokenizers |
| File extension restriction | `FileExtensionRestriction` | List | `` | Valid filename extensions. |
| Specify full file path | `UseFullFilePath` | MultipleChoice | `Disabled` | If enabled, a full file path may be specified to pick up a particular file. |

## 2.2 Tab: POST_PROCESS

| Label | Property tag | Kind | Default | Tooltip |
|-------|--------------|------|---------|---------|
| Target directory | `TargetDirectory` | Path | `` | The directory for the file to be moved to. |
| Use Pre-19R1 Relative Path Behavior | `CompatModeMoved` | Boolean | `false` | Uses the pre-19R1 behavior for relative paths for the Target Directory for Moved post-process operations. This makes rel |
| Postprocess operation | `PostProcessOperation` | MultipleChoice | `` | The operation to be performed once the file is picked up. |

## 2.3 Tab: ADVANCED

| Label | Property tag | Kind | Default | Tooltip |
|-------|--------------|------|---------|---------|
| Full folder path restriction | `FullFolderPathRestrictionsTag` | String | `` | A regex expression which must be contained by the full folder path of the file to be picked up (typically will only be u |
| Stop if directory not found | `StopWhenPollingFailure` | Boolean | `true` | Listener will stop and report an error when polling directory, or postprocess target directory do not exist |
| Include sub-folders | `SubFolderIterationTag` | Boolean | `false` | Specifies whether or not subfolders should be searched for files as well |
| Include hidden files | `HiddenFilesTag` | Boolean | `false` | Specifies whether or not hidden files should retrieved by the listener |
| Combine files into one stream | `CombineFiles` | Boolean | `false` | Reads in all matching files as a single stream |
| Max Transactions Per Run | `SerializedTransactionsTag` | Integer | `250` | Specifies the maximum number of transactions to process at a time |
| Number of header lines | `HeaderLines` | Integer | `0` | Number of lines to treat as header lines.  The header of the first file is included and skipped in all other files |
| Synchronous | `SynchResponse` | Builder | `false` | Listener waits for a synchronous response before continuing to process the next file. Max Transactions Per Run setting m |
| Synchronous Timeout | `Timeout` | Builder | `60` | Time in seconds to wait for a synchronous response before timing out |

## 2.4 Tab: CRITERIA

| Label | Property tag | Kind | Default | Tooltip |
|-------|--------------|------|---------|---------|
| Min seconds since file modified | `MinSecondsSinceFileModified` | Integer | `10` | Minimum number of seconds elapsed since file modified |
| Min days since file modified | `MinDaysSinceFileModified` | Integer | `-1` | Minimum number of days elapsed since file modified |
| Max days since file modified | `MaxDaysSinceFileModified` | Integer | `-1` | Maximum number of days elapsed since file modified |

## 2.5 Tab: SORTING

| Label | Property tag | Kind | Default | Tooltip |
|-------|--------------|------|---------|---------|
| File Sorting Method | `FileSortingMethod` | Builder | `System Default` | Sorting method for the order in  which files are read |
| Sorting Direction | `FileSortingDirection` | Builder | `Ascending` | Direction of the selected sorting method |

### Notable dependencies (from descriptor)

| When | Shows / enables |
|------|-----------------|
| Specify full file path = Disabled | Polling directory, name restriction, extension restriction |
| Specify full file path = Enabled | Path to file/folder |
| Postprocess operation = Move | Target directory, Use Pre-19R1 Relative Path Behavior |
| Combine files = true | Number of header lines |
| Synchronous = false | Tokenizers |
| Synchronous = true | Synchronous Timeout |
| Max Transactions Per Run = 1 | Synchronous controls available (PLIT-4807) |

---

# 3. Inherited AbstractListener options (from `xcs-core`)

| Label | Property tag | Kind | Default | Tab |
|-------|--------------|------|---------|-----|
| Initialize on trigger only | `IS_TRIGGERABLE_TAG` | Boolean | `false` | ADVANCED |
| Allow command-line invocation | `CLI_ALLOWED_TAG` | Boolean | `false` | ADVANCED |
| Restart on listening error | `RESTART_ON_ERROR_TAG` | Boolean | `false` | ADVANCED |
| FIFO Queue Name | `FIFOQueueName` | String | `` | ADVANCED |
| FIFO Queue Delay | `FIFOQueueDelay` | Time | `500` | ADVANCED |

Throttling / Inactivity / Scheduling tabs are also contributed by `AbstractListener` (Throttling Mode/Mechanism, Max Concurrent Messages, Timed Emission Interval, Inactivity monitor fields, Scheduler start/end, exclusions, Time Zone).

---

# 4. Transaction attributes registered

| Attribute key | Description | Type |
|---------------|-------------|------|
| `com.pilotfish.FileName` | File name if present | `String.class` |
| `com.pilotfish.FileExtension` | File extension if present | `String.class` |
| `com.pilotfish.FileSize` | File size in bytes | `Integer.class` |
| `com.pilotfish.SourceFile` | Java java.io.File object | `File.class` |
| `com.pilotfish.PollingCycleID` | Identifier for source polling cycle | `Integer.class` |
| `com.pilotfish.PollingCycleSize` | Size of source polling cycle | `Integer.class` |
| `com.pilotfish.RelativeSourceFolderPath` | Relative to polling directory path of the source folder where the file was picked up | `String.class` |

Tokenizer batches additionally set `com.pilotfish.BatchId` and `com.pilotfish.BatchSize` at runtime.

---

# 5. Runtime nuances recovered from 26R1 bytecode

## 5.1 Polling and engage

- Invalid polling interval -> module error log + `notifyListenersOnError`; no schedule started.
- Initial delay **1 second**; period in **seconds**.
- Single-thread executor: overlapping polls cannot run concurrently on this scheduler.

## 5.2 File acceptance (`accept` / `gpmAccept`)

1. Hidden files rejected unless Include hidden files.
2. Directories always accepted (for recursion discovery).
3. Name restriction: substring **or** full-string regex (`matches`).
4. Full folder path restriction: regex `Matcher.find` on absolute path.
5. Extension list: comma-separated, trimmed, lowercased.
6. Min/max days since modified (`-1` disables).
7. Must be writable; must be older than Min seconds since file modified (default **10**).
8. Skips fingerprints in `failedDeleteFiles`.

Unreadable/unwritable candidates during listing log an error and **`return`** from `listenOnDirectory` (abort that pass).

## 5.3 Sorting and pickup order

- System Default: `File.listFiles` order.
- Modified Time + Ascending/Descending: Apache Commons `LastModifiedFileComparator`.
- Accepted files are then iterated **from end to start** (`size-1 .. 0`), so effective order is reversed relative to the sorted list.

## 5.4 Post-process and CompatModeMoved

- Operations: Delete / Move / Keep; unconfigured empty string is the unset sentinel.
- Move target: if `CompatModeMoved=true`, `new File(stringValue)`; else route-aware `manager.getFile(...)`.
- **`readConfiguration`:** if XML lacks `CompatModeMoved` element, forces **true** (pre-19R1 path behavior preserved for old routes).
- Move may `mkdirs()` the target; failure respects Stop if directory not found.

## 5.5 Combine / Tokenizers / Synchronous

- Combine: one dispatch for the batch; attributes from first file; header lines skipped on subsequent files when header count > 0.
- Tokenizers: `NEWLINE` => `\r\n`; `LENGTH n` fixed width; otherwise delimiter chars. Incompatible with Synchronous.
- Synchronous timeout in seconds (`Timeout`); null response => error notification.

## 5.6 Property tag strings (XML keys)

Constant **names** in Java are often plural (`FileNameRestrictions_TAG`) while stored XML/property **values** are singular:

| Constant name | Stored tag value |
|---------------|------------------|
| `FileNameRestrictions_TAG` | `FileNameRestriction` |
| `FileExtensionRestrictions_TAG` | `FileExtensionRestriction` |
| `FullFilePath_TAG` | `FullPathToFile` |

---

# 6. Constants snapshot

| Name | Value |
|------|-------|
| `AdditionalResources_TAG` | `AdditionalResources` |
| `AllowedMethods_TAG` | `AllowedMethods` |
| `AppendToFile_TAG` | `AppendToFile` |
| `AxisURL_TAG` | `AxisURL` |
| `Base64EncodeBody_TAG` | `Base64EncodeBody` |
| `BatchSensitive_TAG` | `BatchSensitive` |
| `COMBINE_FILES` | `CombineFiles` |
| `CallbackListener_TAG` | `CallbackListenerName` |
| `Callback_TAG` | `ResponseListener` |
| `CharSet_TAG` | `CharSet` |
| `CommandTimeout_TAG` | `CommandTimeout` |
| `CompatModeMoved_TAG` | `CompatModeMoved` |
| `ConnectionWaitTime_TAG` | `ConnectionWaitTime` |
| `DELETE_AFTER_PROCESSING` | `Delete` |
| `DataInAttachment_TAG` | `DataInAttachment` |
| `DataSource_TAG` | `DataSource` |
| `EXCLUDE_DATES_TAG` | `ExcludeDatesTag` |
| `EXCLUDE_DAYS_TAG` | `ExcludeDaysTag` |
| `EnableTimeout_TAG` | `EnableTimeout` |
| `EncryptionAlgorithm_TAG` | `EncryptionAlgorithm` |
| `ErrorListenerName_TAG` | `ErrorListenerName` |
| `FILE_MODIFIED_MAX_AGE_TAG` | `MaxDaysSinceFileModified` |
| `FILE_MODIFIED_MIN_AGE_TAG` | `MinDaysSinceFileModified` |
| `FILE_MODIFIED_MIN_SEC_TAG` | `MinSecondsSinceFileModified` |
| `FILE_SIZE_TAG` | `FileSize` |
| `FILE_SORTING_DIRECTION_TAG` | `FileSortingDirection` |
| `FILE_SORTING_METHOD_TAG` | `FileSortingMethod` |
| `FileExtensionRestrictions_TAG` | `FileExtensionRestriction` |
| `FileNameRestrictions_TAG` | `FileNameRestriction` |
| `FileSpec_TAG` | `FileSpec` |
| `ForkCount_TAG` | `ForkCount` |
| `FormElement_TAG` | `FormElement` |
| `FullFilePath_TAG` | `FullPathToFile` |
| `FullFolderPathRestrictions_TAG` | `FullFolderPathRestrictionsTag` |
| `HANDLE_RELATIVE_XML_NAMESPACE_TAG` | `HandleRelativeXMLNamespaceTag` |
| `HEADER_LINES` | `HeaderLines` |
| `HIDDEN_FILES_TAG` | `HiddenFilesTag` |
| `HTTPHeaders_TAG` | `HTTPHeaders` |
| `Host_TAG` | `Host` |
| `InputFile_TAG` | `InputFile` |
| `JdbcDriver_TAG` | `JdbcDriver` |
| `JdbcURL_TAG` | `JdbcURL` |
| `JoinElement_TAG` | `JoinElement` |
| `KEEP_AFTER_PROCESSING` | `Keep` |
| `KeepConnection_TAG` | `KeepConnection` |
| `KeyAuthentication_TAG` | `KeyAuthentication` |
| `KeyField_TAG` | `KeyField` |
| `LoadAttachmentsToAttr_TAG` | `LoadAttachments` |
| `MOVE_AFTER_PROCESSING` | `Move` |
| `MaxConnectionsIdleTime_TAG` | `MaxConnectionsIdleTime` |
| `MaxConnections_TAG` | `MaximumConnections` |
| `MaximumCombinedTransactions_TAG` | `MaximumCombinedTransactions` |
| `MaximumFileSize_TAG` | `MaximumFileSize` |
| `MaximumWaitSeconds_TAG` | `MaximumWaitSeconds` |
| `MimeHeaders_TAG` | `MimeHeaders` |
| `MimeType_TAG` | `MIMEType` |
| `MinConnections_TAG` | `MinimumConnections` |
| `Mode_TAG` | `Mode` |
| `NO_OPTION` | `Disabled` |
| `NamingContextFactory_TAG` | `NamingContextFactoryClass` |
| `NeedDependedSubTransactions_TAG` | `NeedDependedSubTransactions` |
| `OS_TAG` | `OS` |
| `Password_TAG` | `Password` |
| `PointToPointMode_TAG` | `PointToPointMode` |
| `PollingDirectory_TAG` | `PollingDirectory` |
| `PollingInterval_TAG` | `PollingInterval` |
| `Port_TAG` | `Port` |
| `PostProcessOperationCode_TAG` | `PostProcessOperation` |
| `PrivateKeyFile_TAG` | `PrivateKeyFile` |
| `ProcessAttachments_TAG` | `ProcessAttachments` |
| `Protection_TAG` | `Protection` |
| `Protocol_TAG` | `Protocol` |
| `ProviderURL_TAG` | `ProviderURL` |
| `ProxyHost_TAG` | `proxyHost` |
| `ProxyPassword_TAG` | `ProxyPassword` |
| `ProxyPort_TAG` | `ProxyPort` |
| `ProxyUser_TAG` | `ProxyUser` |
| `ProxyUsername_TAG` | `proxyUsername` |
| `Proxy_TAG` | `Proxy` |
| `PublicKeyFile_TAG` | `PublicKeyFile` |
| `QueueConnectionFactory_TAG` | `QueueConnectionFactoryName` |
| `QueueName_TAG` | `QueueName` |
| `RemoveAllNamespaces_TAG` | `RemoveAllNamespaces` |
| `ReplyTo_TAG` | `ReplyTo` |
| `RequestPath_TAG` | `RequestPath` |
| `RouteName_TAG` | `RouteName` |
| `SCHEDULER_END_TAG` | `SchedulerEndTag` |
| `SCHEDULER_START_TAG` | `SchedulerStartTag` |
| `SERIALIZED_TRANSACTIONS_TAG` | `SerializedTransactionsTag` |
| `SOAP_VERSION_TAG` | `SoapVersion` |
| `SSLEnabled_TAG` | `SSLEnabled` |
| `SendFrom_TAG` | `SendFrom` |
| `SendTo_TAG` | `SendTo` |
| `SenderRestrictions_TAG` | `SenderRestrictions` |
| `SeparateTransaction_TAG` | `SeparateTransaction` |
| `Server_TAG` | `Server` |
| `ServiceName_TAG` | `ServiceName` |
| `Signature_TAG` | `Signature` |
| `StartTLS_TAG` | `StartTLS` |
| `StopWhenPollingFailure_TAG` | `StopWhenPollingFailure` |
| `SubFolderIteration_TAG` | `SubFolderIterationTag` |
| `SubjectRestrictions_TAG` | `SubjectRestrictions` |
| `Subject_TAG` | `Subject` |
| `SynchResponse_TAG` | `SynchResponse` |
| `Synchronous_TAG` | `Synchronous` |
| `TIME_ZONE_TAG` | `TimeZone` |
| `TO_XML_TAG` | `To XML Settings` |
| `TX_ATTR_COM_PILOTFISH_FILE_EXTENSION` | `com.pilotfish.FileExtension` |
| `TX_ATTR_COM_PILOTFISH_FILE_NAME` | `com.pilotfish.FileName` |
| `TX_ATTR_COM_PILOTFISH_FILE_SIZE` | `com.pilotfish.FileSize` |
| `TX_ATTR_COM_PILOTFISH_POLLING_CYCLE_ID` | `com.pilotfish.PollingCycleID` |
| `TX_ATTR_COM_PILOTFISH_POLLING_CYCLE_SIZE` | `com.pilotfish.PollingCycleSize` |
| `TX_ATTR_COM_PILOTFISH_RELATIVE_SOURCE_FOLDER_PATH` | `com.pilotfish.RelativeSourceFolderPath` |
| `TX_ATTR_COM_PILOTFISH_SOURCE_FILE` | `com.pilotfish.SourceFile` |
| `TableName_TAG` | `TableName` |
| `TargetDirectory_TAG` | `TargetDirectory` |
| `TargetFileExtension_TAG` | `FileExtension` |
| `TargetFileName_TAG` | `FileName` |
| `TargetURL_TAG` | `TargetURL` |
| `TextSubtype_TAG` | `TextSubtype` |
| `ThorwPropertyNotFoundException_TAG` | `ThrowPropertyNotFoundException` |
| `TimeUnit_TAG` | `TimeUnit` |
| `Timeout_TAG` | `Timeout` |
| `Tokenizers_TAG` | `Tokenizers` |
| `TopicConnectionFactory_TAG` | `TopicConnectionFactoryName` |
| `TopicName_TAG` | `TopicName` |
| `TransformationServiceProcessor_TAG` | `TransformationServiceProcessor` |
| `UnWrapSoap_TAG` | `UnWrapSOAP` |
| `UseChangeDirectory_TAG` | `UseChangeDirectoryCommand` |
| `UseDataSource_TAG` | `UseDataSource` |
| `UseFullFilePath_TAG` | `UseFullFilePath` |
| `UseKeyField_TAG` | `UseKeyField` |
| `UseProxy_TAG` | `useProxy` |
| `UserName_TAG` | `UserName` |
| `ValidateAtListenerLevel_TAG` | `ValidateAtListenerLevel` |
| `WadlFile_TAG` | `WadlFile` |
| `WaitResponse_TAG` | `WaitResponse` |
| `WrapSoap_TAG` | `WrapSOAP` |
| `WsdlContentType_TAG` | `WsdlContentType` |
| `WsdlFile_TAG` | `WsdlFile` |
| `XPath_Expressions_TAG` | `XPathExpressions` |
| `YES_OPTION` | `Enabled` |
| `processComponentId_TAG` | `ProcessComponentID` |

---

# 7. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> war-pipeline/extract/eip-26R1.11/
  -> war-pipeline/jars/eip-26R1.11/xcs-modules-file-*.jar + xcs-core-*.jar
  -> war-pipeline/decompiled/eip-26R1.11/ (CFR)
  -> war-pipeline/index/eip-26R1.11/directory-listener-catalog.json
  -> this document
```

*Generated from WAR decompile pipeline for 26R1.11.*
