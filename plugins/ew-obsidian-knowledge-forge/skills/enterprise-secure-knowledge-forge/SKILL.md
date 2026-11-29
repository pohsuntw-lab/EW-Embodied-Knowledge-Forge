---
name: enterprise-secure-knowledge-forge
description: Govern enterprise knowledge forging into auditable Obsidian Vault packages with pre-upload classification, cloud/local routing, candidate-to-approved publication, and explicit AI-DLP boundaries. Use for company SOPs, internal documents, departmental knowledge, confidential source planning, security review, or Enterprise Brain ingestion; use obsidian-knowledge-forge for personal or non-governed forging.
---

# EW Enterprise Secure Knowledge Forge

Turn enterprise sources into traceable knowledge without encouraging an upload-first workflow. This skill governs decisions and packaging inside ChatGPT; it is not endpoint DLP and cannot undo disclosure of content already visible to the current AI service.

## MCP JSON output

Keep this governance workflow available even though the third starter card now opens MCP knowledge forging. For MCPserver/JSON output, apply the same classification, routing and named-approval gates, then use `../mcp-knowledge-forge/SKILL.md`. Preserve classification, audience, route and approval evidence in each JSON record. The existing Obsidian output requirements below remain applicable to Vault output. Do not assert that JSON metadata enforces server permissions.


## Privacy-first intake and routing (v0.8.0)

Treat supplied knowledge as private by default; never require P0 or public-distribution consent to forge. A request to forge supplied documents authorizes task-scoped processing, not model training, public sharing, or publication. Respect existing platform data controls; do not claim to inspect or change them, or promise zero retention. Preserve original rights and license restrictions.

For ordinary supplied documents, proceed directly with private candidate output, recording unknown classification and owner honestly. Use cloud-approved only when the user's processing request and applicable policy permit the current environment; unknown publication approval does not block private candidate creation. Record already-visible when applicable. Ask only about concrete unresolved processing restrictions, not generic public consent.

P0 and P1 may use authorized cloud processing. P2 may use authorized cloud processing where applicable enterprise policy permits, or sanitized/local routes. P3 and actual credentials require local or other specifically approved secure handling; never request credentials. Explicit local-only policy or unresolved concrete high-risk restrictions block cloud processing. Local forging is optional for ordinary private knowledge. Never downgrade classification to finish a task.

Read [classification-and-routing.md](references/classification-and-routing.md) for routing details. Named approval remains required for publication, not private candidate generation.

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
