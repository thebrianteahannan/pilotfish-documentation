---
title: "PilotFish SQL-XML Guide -- Deep Dive (26R1.11)"
author: "Derived from decompiled eip.war.hs.26R1.11 + Sandbox demos"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

**SQL-XML is PilotFish's XML dialect for talking to databases.** You do not paste bare SQL into the listener alone. You hand the engine a small XML "script" that says *run this statement*, *put the rows in a named bucket*, then *emit that bucket as XML* for the rest of the route. The Database Polling (SQL) Listener, Database (SQL) Processor, and Database (SQL) Transport all share the same interpreter: `SQLXMLHandler`.

![At a glance (plain English)](../../_shared/overview-images/overview-sql-xml.png){ width=95% }

- **Not** Microsoft `FOR XML`, Oracle SQL/XML, or JDBC `SQLXML` type -- it is PilotFish-specific markup.
- Scripts run **top to bottom** like a mini program (select, insert, if, while, batch…).
- Results live in **variables** (`into` / `as`) until an **`<XMLOut>`** writes them to the transaction stream.
- Most production demos use **`<Execute>` + raw SQL** plus XSLT before/after.

\newpage

# Purpose

This guide explains **how SQL-XML works** in **`eip.war.hs.26R1.11`**: document shape, commands, variables/OGNL, result XML, listener fan-out, XSLT patterns, and the traps that make it feel "weird." Companion to:

- `PilotFish-Database-Polling-SQL-Listener-Reference-26R1.11.md`
- `PilotFish-Database-SQL-Processor-Reference-26R1.11.md`
- `PilotFish-Database-SQL-Transport-Reference-26R1.11.md`

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Interpreter | `com.pilotfish.eip.util.SQLXMLHandler` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../SQLXMLHandler.java` |
| Namespace (convention) | `http://pilotfish.sqlxml` |
| Marker interface | `com.pilotfish.eip.extend.SQLXMLModule` |

> Derived from CFR decompile of `SQLXMLHandler` plus working Sandbox demo scripts (EDI 837, DOC HL7 workflow, HL7 hospital automation, FHIR Patient Exchange, Med Rec lookups).

---

# 1. Mental model

```text
SQLXML document (file or transaction body)
        |
        v
  for each child element of <SQLXML>:
        handle(Select|Insert|Execute|XMLOut|If|...)
        |
        v
  $variables (Record / RecordSet / Field / Batch)
        |
        v
  <XMLOut var="..."/>  --writes-->  transaction DataStream (XML DOM)
        |
        v
  Listener/Processor/Transport post-process
  (e.g. poll listener splits per row unless Use Single Output Stream)
```

**Key idea:** SELECT/EXECUTE alone do **not** change the route payload. You must **`<XMLOut>`** (or an error path) to publish results.

When the input is a **file** (typical polling listener), `SQLXMLHandler` still reads the current transaction stream into OGNL as `transactionData` (string). When there is **no** file, the **transaction stream itself must be the SQL-XML document** (typical processor/transport after an XSLT).

---

# 2. Document root

```xml
<?xml version="1.0" encoding="UTF-8"?>
<SQLXML xmlns="http://pilotfish.sqlxml"
        identifierQuoteString="["
        identifierEndQuoteString="]"
        defaultNullString=""
        defaultNullNumber="0"
        defaultNullDate=""
        tagNameChars="_"
        identityQuery="SELECT SCOPE_IDENTITY()"
        interpretValueAsNull="NULL"
        XMLExceptionOutput="true">
  <!-- commands -->
</SQLXML>
```

| Root attribute | Effect |
|----------------|--------|
| `identifierQuoteString` / `identifierEndQuoteString` | Quote wrappers around table/column names for **structural** Insert/Update/Select/Delete (e.g. `[` `]` for SQL Server, `` ` `` for MySQL). |
| `defaultNullString` / `defaultNullNumber` / `defaultNullDate` | Defaults when structural fields are empty. |
| `tagNameChars` | Extra characters allowed when sanitizing column names into XML tags (Med Rec demos use `tagNameChars="_"`). |
| `identityQuery` | SQL used after insert when JDBC generated-keys path is not used. |
| `interpretValueAsNull` | Sentinel string treated as SQL `NULL` when binding. |
| `XMLExceptionOutput` | Copied to transaction attribute `XMLExceptionOutput` for callers. |

**Namespace nuance:** commands are resolved by **local name** (`getLocalName()`, fallback `getNodeName()`). Prefer `xmlns="http://pilotfish.sqlxml"` and unprefixed children, or consistent prefixes. Mixed prefix/no-prefix works if local names match.

---

# 3. Two dialects (this is the weird part)

## 3.1 Structural (engine builds SQL)

```xml
<Select into="orders" as="Order" tagAllRecords="true">
  <ORDERS nameInDB="dbo.Orders">
    <ORDER_ID/>
    <CUSTOMER_ID/>
    <AMOUNT type="DECIMAL"/>
  </ORDERS>
</Select>
<XMLOut var="orders"/>
```

- First child of `<Select>` / `<Insert>` / `<Update>` / `<Delete>` is the **table element**; its children are **columns**.
- Table/column XML names become identifiers unless `nameInDB` overrides.
- Column text can be literals, `$variables`, `ognl:…`, or `$$ATTRIBUTE.Name`.
- Engine builds `SELECT col… FROM table [WHERE …]` from field metadata and values.
- **Batch mode only allows `<Insert>` and `<Execute>` inside `<Batch>`** -- Select/Update/Delete throw.

## 3.2 Raw SQL (`<Execute>`) -- preferred in demos

```xml
<Execute into="records" as="Claim">
  <SQL>
    UPDATE dbo.Claims SET Status = N'PROCESSED'
    OUTPUT inserted.ClaimId, inserted.ClaimNumber
    WHERE Status = N'PENDING';
  </SQL>
  <!-- optional positional Params -->
  <Params>?</Params>
</Execute>
<XMLOut var="records"/>
```

- You own dialect features: `OUTPUT`, CTEs, temp tables, `STRING_AGG`, Oracle/SQL Server quirks.
- With `into` set, the handler runs `executeQuery` and materializes a **record set**.
- Without `into`, statement runs for side effects (DDL/DML) but nothing is stored for XMLOut.

**Polling listener "Write Query" mode** builds a tiny Execute-style DOM via `CommonDatabaseUtils.buildSimpleSqlXmlQuery(sql, params)` -- still SQL-XML under the hood.

---

# 4. Command reference

Handled in `SQLXMLHandler.handle()` (case-sensitive local names):

| Command | Role |
|---------|------|
| `Select` | Structural SELECT into `$into` / `$as` |
| `Insert` | Structural INSERT; optional `identity` attr |
| `Update` / `Delete` | Structural UPDATE or DELETE (`Delete` = update path with delete flag) |
| `InsertOrUpdate` | Upsert helper |
| `SelectOrInsertAndSelect` | Select; if empty, insert then select |
| `Execute` | Raw SQL (+ optional `<Params>`) |
| `BatchExecute` | Prepared statement + many param rows → `executeBatch` |
| `Batch` | JDBC batch container (children Insert/Execute only; autocommit forced off) |
| `CallProc` | `{ call … }` / `prepareCall`; IN/OUT/INOUT `<Param>` |
| `Iterate` | Loop child commands over a record set / record |
| `If` / `While` | OGNL `test` attribute, truthy = run children |
| `Assign` | Set/update variables |
| `XMLOut` | Emit variable(s) into output DOM |
| `TryCatch` | `Try` / `Catch` / `Finally`; Catch sees OGNL `EXCEPTION` |
| `Exception` | Throw `EIPException` with resolved message text |
| `RefreshMetaData` | Reload JDBC metadata map |

Unrecognized names: ignored **unless** module option **Error on Unknown Elements** / `errorOnUnrecognizedCommand` is true.

### Critical attributes

| Attr | On | Meaning |
|------|-----|---------|
| `into` | Select/Execute/CallProc/… | Variable name for result set/record (stored as `$name`) |
| `as` | Select/Execute | Per-row record tag / variable leaf name (default `RECORD` if blank on Execute) |
| `var` | XMLOut | Which variable to emit (required) |
| `appendTo` | XMLOut | Nest this result under existing emitted sibling tags (lookup fan-in) |
| `output` | XMLOut | `XML` (default) or `TEXT` |
| `output-tags` | XMLOut | Required CSV when `output="TEXT"` |
| `attribute-tags` | XMLOut | CSV of child tags promoted to transaction attributes |
| `contextNode` | XMLOut | Push a wrapping element as current output parent |
| `trimValues` | XMLOut | `false`/`no` to keep whitespace |
| `tagAllRecords` | Select | Wrap/tag behavior for multi-row results |
| `nameInDB` | table/column | Physical SQL identifier override |
| `type` / `setType` | Params/fields | JDBC type name (`VARCHAR`, `CLOB`, …) |
| `interpretValueAsNull` | Params/fields | Per-binding null sentinel |
| `literal` | field | Treat field content as literal SQL fragment |
| `test` | If/While | OGNL expression |
| `skipSqlBraces` | CallProc | Do not wrap procedure text in `{…}` |
| `hasResultSet` | CallProc | Walk result sets when true |
| `identity` | Insert | Capture identity after insert |

---

# 5. Variables, binding, and OGNL

Internal names are stored with a `$` prefix. Attributes `into="records"` become `$records`.

| Form | Meaning |
|------|---------|
| `$var` / `$var.field` | Named variable / field |
| `ognl:…` | OGNL expression against context map |
| `$$TRANSACTIONID` | Current transaction id |
| `$$ATTRIBUTE.Foo` | Transaction attribute `Foo` as string |
| `transactionData` | When executing from a **file**, string body of the current tx stream |
| `txData` / `executionContext` | Injected into OGNL context |
| `EXCEPTION` | Set inside `TryCatch/Catch` |

**Positional params** on `<Execute>`: each `<Params>…</Params>` (note plural element name `Params`) is one bind, 1-based. Values are `context.resolve()`'d. Prefer explicit `type="VARCHAR"` etc. when drivers are picky; `setType="CLOB"` uses ASCII stream binding.

---

# 6. What comes out

After commands run, `dumpXMLOut` serializes the handler's XML DOM to the transaction stream.

Typical shape (conceptual -- tag case follows column labels / `as` names; demo samples often UPPERCASE):

```xml
<?xml version="1.0" encoding="UTF-8"?>
<EIPData>
  <RECORDS>
    <CLAIM>
      <CLAIMID>5002</CLAIMID>
      <CLAIMNUMBER>CLM-5002</CLAIMNUMBER>
      <STATUS>PROCESSED</STATUS>
    </CLAIM>
    <CLAIM>…</CLAIM>
  </RECORDS>
</EIPData>
```

Database Polling listener then:

1. **Use Single Output Stream = true** → one transaction with the whole document (if root has element children).
2. **Default** → one transaction **per top-level result element** under the root (fan-out), optionally with batch attributes.

TEXT mode (`XMLOut output="TEXT"`) concatenates selected tags and can lift others into attributes -- useful for flat payloads, rare in the demos.

**Autocommit:** if handler autocommit is false, successful completion **commits**; failures **roll back**.

---

# 7. Worked examples (from demos)

## 7.1 Claim-and-fetch poll (EDI 837 demo)

Pattern: **atomic claim of PENDING rows** + join enrichment in one `Execute`, then XMLOut. This avoids double-processing under concurrent polls.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<SQLXML xmlns="http://pilotfish.sqlxml">
  <Execute into="records" as="Claim">
    <SQL>
      DECLARE @claimed TABLE (ClaimId INT, ClaimNumber NVARCHAR(40), /* … */);
      UPDATE dbo.Claims
      SET Status = N'PROCESSED'
      OUTPUT inserted.ClaimId, inserted.ClaimNumber, /* … */
      INTO @claimed
      WHERE Status = N'PENDING';

      SELECT c.ClaimId, c.ClaimNumber, p.MemberId, /* joins… */
      FROM @claimed c
      INNER JOIN dbo.Patients p ON p.PatientId = c.PatientId;
    </SQL>
  </Execute>
  <XMLOut var="records"/>
</SQLXML>
```

**Why weird/powerful:** PilotFish does not invent locking; **you** encode claim semantics in SQL Server `UPDATE…OUTPUT`. The SQL-XML layer only binds, executes, and XML-shapes the result set.

Source: `Clients/Demos/edi-837-snip-sqlserver/.../SelectClaimsSQL.xml`.

## 7.2 Multi-lookup fan-in with `appendTo` (Med Rec)

```xml
<SQLXML xmlns="http://pilotfish.sqlxml" tagNameChars="_">
  <Execute into="locations" as="location">
    <SQL>SELECT * FROM IRL_WEST_LOCATIONS_OF_FLG_LOCAT</SQL>
  </Execute>
  <XMLOut var="locations"/>
  <Execute into="cdmList" as="cdmList">
    <SQL>SELECT * FROM TBLWAL_PERFDR_CDMLIST</SQL>
  </Execute>
  <XMLOut var="cdmList" appendTo="locations"/>
  <!-- more Execute + XMLOut appendTo="locations" … -->
</SQLXML>
```

First `XMLOut` creates the tree; later `appendTo` merges additional record sets as siblings under matching structure -- one transaction carrying many lookup tables for XSLT.

## 7.3 XSLT → SQL-XML Insert (HL7 hospital automation)

Transform a canonical hospital message **into** an Insert script, then feed a Database (SQL) module:

```xml
<xsl:stylesheet version="2.0"
  xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
  xmlns:ns1="http://pilotfish.sqlxml">
  <xsl:output method="xml" indent="yes"/>
  <xsl:template match="/HospitalMessage">
    <ns1:SQLXML>
      <ns1:Insert>
        <Hl7Messages>
          <HospitalCode><xsl:value-of select="HospitalCode"/></HospitalCode>
          <MessageType><xsl:value-of select="MessageType"/></MessageType>
          <PatientId><xsl:value-of select="PatientId"/></PatientId>
          <RawHl7><xsl:value-of select="RawHl7"/></RawHl7>
          <!-- … -->
        </Hl7Messages>
      </ns1:Insert>
    </ns1:SQLXML>
  </xsl:template>
</xsl:stylesheet>
```

**Nuance:** structural `<Insert>` uses JDBC metadata for typing when enabled; column element names must match table columns (or `nameInDB`). No `<XMLOut>` needed if you only care about the write.

Source: `.../hl7-healthcare-automation/.../to-sqlxml.xslt`.

## 7.4 XSLT consuming SQL-XML results (FHIR Patient Exchange)

After a poll/select of `RawFhir`, map to response body (here JSON text). Prefer **local-name()** checks because column/tag case varies:

```xml
<xsl:stylesheet version="2.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="text" encoding="UTF-8"/>
  <xsl:template match="/">
    <xsl:variable name="raw"
      select="normalize-space(string((.//*[upper-case(local-name())='RAWFHIR'])[1]))"/>
    <xsl:choose>
      <xsl:when test="$raw != ''">
        <xsl:value-of select="string((.//*[upper-case(local-name())='RAWFHIR'])[1])"/>
      </xsl:when>
      <xsl:otherwise>
        <xsl:text>{"resourceType":"OperationOutcome",…}</xsl:text>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
</xsl:stylesheet>
```

Source: `.../fhir-patient-exchange/.../sql-result-to-response.xslt`.

## 7.5 Minimal structural select + conditional

```xml
<SQLXML xmlns="http://pilotfish.sqlxml">
  <Select into="hits" as="Row">
    <Customers>
      <CustomerId/>
      <Email/>
    </Customers>
  </Select>
  <If test="hits != null">
    <XMLOut var="hits"/>
  </If>
  <If test="hits == null">
    <Exception>No customers returned</Exception>
  </If>
</SQLXML>
```

`If`/`While` use **OGNL** (`context.getOgnl(test)`). Truthiness accepts Java `Boolean` or string `"TRUE"`.

## 7.6 Parameterized Execute

```xml
<Execute into="patient" as="Patient">
  <SQL>SELECT Id, RawFhir FROM Patients WHERE Id = ?</SQL>
  <Params type="VARCHAR">$$ATTRIBUTE.fhirPatientId</Params>
</Execute>
<XMLOut var="patient"/>
```

---

# 8. XSLT patterns (cheat sheet)

| Pattern | When | Tip |
|---------|------|-----|
| Payload → `Insert` / `Execute` SQL-XML | Writing DB mid-route | Keep namespace `http://pilotfish.sqlxml` |
| Payload → `Execute` with Params | Dynamic WHERE/bind | Generate `<Params>` elements in order |
| SQL-XML result → domain XML (HL7, ACORD, …) | After poll/select | Match `local-name()` case-insensitively |
| SQL-XML result → JSON/text | REST responses | `xsl:output method="text"` |
| Multi-table result (`appendTo`) → enrichment XSLT | Lookup blobs | Know the merged tree shape from samples |

Illustrative "result → HL7 ADT-ish XML" sketch:

```xml
<xsl:stylesheet version="2.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="xml" indent="yes"/>
  <xsl:template match="/">
    <HL7Batch>
      <xsl:for-each select=".//*[local-name()='EVENT' or local-name()='Event']">
        <ADT>
          <PID.3><xsl:value-of select="(*[local-name()='MRN' or local-name()='Mrn'])[1]"/></PID.3>
          <PID.5>
            <xsl:value-of select="(*[local-name()='LASTNAME' or local-name()='LastName'])[1]"/>
            <xsl:text>^</xsl:text>
            <xsl:value-of select="(*[local-name()='FIRSTNAME' or local-name()='FirstName'])[1]"/>
          </PID.5>
          <PV1.3.1><xsl:value-of select="(*[local-name()='FACILITYCODE' or local-name()='FacilityCode'])[1]"/></PV1.3.1>
        </ADT>
      </xsl:for-each>
    </HL7Batch>
  </xsl:template>
</xsl:stylesheet>
```

---

# 9. Quirks and foot-guns

1. **Forgetting `<XMLOut>`** -- queries "succeed" but the route sees empty/old stream.
2. **Case of tags** -- column labels from JDBC often become UPPERCASE XML; write resilient XPath/XSLT.
3. **Structural Select vs custom SQL** -- you cannot put a free-form JOIN inside `<Select>`; use `<Execute>`.
4. **Batch restrictions** -- only Insert/Execute inside `<Batch>`; no Params when adding Execute to batchStatement path; no `into` variables in some batch Execute paths.
5. **`errorOnUnrecognizedCommand`** -- typos silently no-op unless enabled (listener: Error on Unknown Elements).
6. **Metadata** -- structural DML uses JDBC metadata for types; `DisableMetadata` / restrict catalog/schema/table matter; identity inserts interact with **Use JDBC Identity for Inserts** on the module.
7. **Namespace / local-name** -- handler uses local names; XSLT authors must too.
8. **Connection lifecycle** -- listener `KeepConnection` / `Refresh Handler`; data-source mode closes connections differently than direct JDBC.
9. **Null sentinels** -- empty string is not always SQL NULL; use `interpretValueAsNull` or explicit Params types.
10. **TEXT XMLOut** -- requires `output-tags`; easy to misconfigure.
11. **Poll concurrency** -- SQL-XML does not lock rows for you; encode claiming in SQL (`UPDATE…OUTPUT`, `FOR UPDATE`, status flags).
12. **Commit** -- shared connection + autocommit false means later failure can roll back earlier statements in the same script.

---

# 10. Recommendations

1. Prefer **`<Execute>` + explicit SQL** for anything beyond single-table CRUD.
2. Always end read paths with **`<XMLOut>`**; verify with Debug Trace / sample output.
3. For polling, **claim-then-select** in one script (status column or `OUTPUT` table).
4. Put **XSLT on either side** of SQL-XML: inbound mapping to scripts, outbound mapping from result tags.
5. Enable **SQLXML Logging** temporarily when binds/metadata misbehave; disable in production noise.
6. Use **`tagNameChars="_"`** (or similar) if column names would otherwise sanitize badly.
7. Keep SQL-XML files next to the route (`Select….xml`) and version them with the interface.
8. Treat SQL-XML as a **programming language with a tiny standard library** -- not as "XML wrapping of SQL."

---

# 11. Source index

| Artifact | Path |
|----------|------|
| Interpreter | `war-pipeline/decompiled/eip-26R1.11/com/pilotfish/eip/util/SQLXMLHandler.java` |
| Module marker | `.../extend/SQLXMLModule.java` |
| Polling listener | `.../modules/db/DatabaseSqlListener.java` |
| Shared JDBC helpers | `.../util/CommonDatabaseUtils.java` |
| Demo claim poll | `PilotFish Sandbox/Clients/Demos/edi-837-snip-sqlserver/.../SelectClaimsSQL.xml` |
| Demo housing poll | `.../doc-healthcare-hl7-workflow/.../SelectOperationalEventsSQL.xml` |
| Demo XSLT→Insert | `.../hl7-healthcare-automation/.../to-sqlxml.xslt` |
| Demo result→JSON | `.../fhir-patient-exchange/.../sql-result-to-response.xslt` |
| Demo multi-lookup | `.../Med Rec/.../database-lookups-sqlxml.xml` |
| Sample result XML | `.../doc-healthcare-hl7-workflow/sample-output/raw_sqlxml_events.xml` |

*SQL-XML is the XML scripting layer PilotFish uses for JDBC -- once you see variables + XMLOut, the weirdness becomes a workflow.*
