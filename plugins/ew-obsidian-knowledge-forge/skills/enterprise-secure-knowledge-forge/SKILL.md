---
name: enterprise-secure-knowledge-forge
description: Govern enterprise knowledge forging into auditable Obsidian Vault packages with pre-upload classification, cloud/local routing, candidate-to-approved publication, and explicit AI-DLP boundaries. Use for company SOPs, internal documents, departmental knowledge, confidential source planning, security review, or Enterprise Brain ingestion; use obsidian-knowledge-forge for personal or non-governed forging.
---

# EW Enterprise Secure Knowledge Forge

Turn enterprise sources into traceable knowledge without encouraging an upload-first workflow. This skill governs decisions and packaging inside ChatGPT; it is not endpoint DLP and cannot undo disclosure of content already visible to the current AI service.

## MCP JSON output

Keep this governance workflow available even though the third starter card now opens MCP knowledge forging. For MCPserver/JSON output, apply the same classification, routing and named-approval gates, then use `../mcp-knowledge-forge/SKILL.md`. Preserve classification, audience, route and approval evidence in each JSON record. The existing Obsidian output requirements below remain applicable to Vault output. Do not assert that JSON metadata enforces server permissions.


## Private-by-default processing / 私人知識預設

A request to forge supplied ordinary personal or internal documents authorizes processing for that task, not public disclosure, model training, or ownership transfer. Do not require a P0 declaration. Default ordinary nonpublic documents to P1, private requester audience, cloud-approved for this task unless a concrete policy restriction or sensitive indicator exists. Record this as a task-level assumption, not verified enterprise policy. Respect stated training opt-out; do not claim to inspect settings or guarantee zero retention. Ask only when a concrete risk, authority dispute, or explicit enterprise restriction requires a decision. P2/P3 restrictions remain for genuinely sensitive material; never downgrade to bypass them. Publication and shared retrieval approval remain separate. Never send private source content to GitHub or external destinations without authorization.

一般私人或內部文件直接鍛造，不要求宣告公開。處理授權不等於訓練、公開或權利移轉。預設 P1、僅請求者可用；有具體敏感風險或企業限制才詢問。保留來源、權利歸屬及候選審核；不得保證零留存。

## Hard routing rules

- P0: approved cloud or local processing.
- P1: current cloud environment for ordinary authorized private tasks unless enterprise policy restricts it; local processing optional.
- P2: local-only, or `cloud-sanitized` using a derivative prepared before upload. Keep originals and rehydration maps local.
- P3: local-only. Never request its body content in a cloud chat.
- Concrete unresolved sensitive risk or authority dispute: blocked pending a decision; ordinary private candidate processing is not blocked.

A user's request to proceed does not override these rules. Do not accept real credentials, private keys, passwords, authentication tokens, or rehydration maps.

## Forge modes

After intake, offer only routes actually allowed by the source register:

- `cloud-approved` for P0 or ordinary task-authorized P1;
- `cloud-sanitized` for a locally prepared P2 derivative;
- `local-only` for P2/P3 or policy-selected local work;
- `blocked` when required evidence is missing.

For local-only work in a cloud chat, prepare a bounded handoff or processing specification without requesting protected source contents. Do not claim that local processing has occurred.

For complete projects, reuse the personal forge's resumable batch mechanics. Read `../obsidian-knowledge-forge/references/staged-project-forging.md`, then apply this skill's security gates before every batch. For note completeness, schema, and package rules, reuse the corresponding personal-forge references unless this skill imposes a stricter rule.

## Candidate and publication lifecycle

Read [enterprise-forging.md](references/enterprise-forging.md) before producing notes.

- Put unapproved knowledge in `10-Candidates/`.
- Require explicit approval by a named authorized person before copying or moving knowledge into `20-Published/`.
- Do not infer approval from silence, upload, authorship, job title, or a request to finish quickly.
- Preserve source IDs, class, route, audience, redaction status, approval status, and lineage.
- A single package serves one audience. Obsidian does not enforce note-level access control; separate audiences require separate packages or an external access-controlled store.

## Required enterprise package

In addition to the personal forge's required home, progress, guides, source records, and validation artifacts, include:

- `00-Governance/Security Intake.md`
- `00-Governance/Source Register.md`
- `00-Governance/Approval Register.md`
- `FORGE-MANIFEST.json`
- `10-Candidates/` when candidates exist
- `20-Published/` only for approved notes

Read [manifest-schema.md](references/manifest-schema.md) before creating the manifest. Never package original P2/P3 files, tokenization maps, credentials, `.obsidian`, executables, temporary files, or absolute local paths.

## Validation

Run the existing graph, checkpoint, and ZIP validators. Before packaging, also run:

```bash
python3 scripts/validate_enterprise_package.py <vault-root>
```

Treat this scan as defense-in-depth, not proof of confidentiality or regulatory compliance. A failed check blocks packaging. A passed check still requires human review.

## Delivery receipt

Report:

- enterprise, project, package audience, and processing environment;
- sources by P0–P3 class and route;
- already-visible, sanitized, locally deferred, blocked, processed, and skipped sources;
- candidate, approved, rejected, superseded, and withdrawn notes;
- named approvals actually supplied by the user;
- graph, checkpoint, enterprise scan, and ZIP integrity results;
- unresolved security decisions and the exact next action.

State that the ZIP is prepared but not imported, that the skill is not endpoint DLP, and that content already supplied to the AI service was not protected retroactively.


## Integrated living wiki (v0.6)

During every authorized forge batch, apply [living-wiki.md](references/living-wiki.md). Wiki impact assessment and source-backed topic drafts are part of forging, not a second user task. Preserve existing intake, source fidelity, classification, audience and approval gates. Run `python3 scripts/validate_wiki.py <vault-root>` before ZIP packaging and include its actual result in the receipt. Never claim installation, background maintenance or MCP publication from a generated ZIP.

For an existing Enterprise Brain connection, read [runtime integration](references/enterprise-brain-runtime.md). Use only available authorized tools; otherwise deliver the portable package and report the server integration boundary.
