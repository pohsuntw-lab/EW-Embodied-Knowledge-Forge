# Changelog / 更新紀錄

## 0.7.2 — 2026-11-21

- Include admitted originals and unabridged, searchable Markdown in the same Obsidian Vault ZIP.
- Check per-volume manifests, original SHA-256 and links from each full-text note.

## 0.7.1 — 2026-11-02

- Shorten bilingual conversation starters to satisfy the Platform 128-character limit.
- Add regression checks for every starter and root/package manifest consistency.
- Preserve all Obsidian, MCP JSON and company/support-link behavior from v0.7.0.

## 0.7.0 — 2026-11-02

- Align company, support, privacy and terms links with EW AI Coding packaging.
- Preserve Obsidian start/continue and enterprise governance; replace only the third starter prompt with MCP knowledge JSON forging.
- Add PDF/Word/Markdown/text/spreadsheet intake guidance, source coverage, separate summary/body, synonyms/questions, relations, legal metadata and explicit approval evidence.
- Add EW JSON contract 1.0.0, standard-library validator, candidate-safe retrieval-index builder and ZIP packaging.
- Add backend import/search/full-text integration contract; no running MCP server or deployed connection is claimed.
- Reconcile the GitHub v0.5.0 baseline with the installed v0.6.3 skills, including living-wiki references, validators and assets, before adding MCP JSON.

## 0.5.0 — 2026-09-11

- Added `enterprise-secure-knowledge-forge` as a second skill in the existing plugin.
- Added pre-content P0-P3 classification and approved cloud/local routing.
- Added candidate-to-approved knowledge publication with explicit human approval.
- Added enterprise governance registers and `FORGE-MANIFEST.json`.
- Added deterministic enterprise package and representative secret-pattern validation.
- Documented that a ChatGPT skill is not endpoint DLP and cannot retroactively protect already-visible content.

## 0.4.1 — 2026-09-05

- Replaced the knowledge-network composer icon with the official gold-background Embodied Worker logo with black elephant linework.
- Pointed both `composerIcon` and `logo` to the same PNG brand asset in the published plugin package.
- Synchronized the root and marketplace plugin manifests.

## 0.4.0 — 2026-09-04

- Renamed the public display name to **EW_knowledge_forge** while preserving the existing internal plugin identity.
- Added resumable, batch-by-batch forging for complete ChatGPT projects.
- Added portable `FORGE-CHECKPOINT.md` state for continuing safely in a new conversation.
- Added incremental Obsidian Vault ZIP volumes, source coverage checks, merge instructions, and recovery rules.
- Made full-fidelity knowledge preservation the default and prevented outline-only delivery.

## 0.3.0 — 2026-09-04

- Changed the default deliverable from `.ewforge` to a standard Obsidian Vault ZIP.
- Removed the Obsidian companion plugin requirement from the normal user workflow.
- Added deterministic ZIP building and integrity validation.
- Required one top-level Vault folder, a knowledge hub, and linked Markdown notes.
- Added English and Traditional Chinese instructions inside every generated ZIP.
- Added direct iPhone, iPad, Android, Windows, and macOS import instructions to delivery responses.
- Retained `.ewforge` only as an explicitly requested legacy/advanced format.

## 0.2.0 — 2026-09-04

- Prepared a public skills-only ChatGPT/Codex plugin for the universal Plugins Directory.
- Added a GitHub repo marketplace, bilingual listing, policies, starter prompts, and reviewer test cases.
- Moved the local Vault MCP prototype out of the public package so the public workflow needs no server, account, or API key.

## 0.1.1 — 2026-09-04

- Standardized the bilingual name as **EW Embodied Knowledge Forge / 具象知識鍛造器**.
- Put English first and Traditional Chinese second across the ChatGPT plugin and README.
- Confirmed the knowledge-forging skill is bundled and declared by the ChatGPT plugin.

## 0.1.0 — 2026-09-04

- First bilingual release.
- Added the original `.ewforge` importer and knowledge-package generator.
- Added safe-path validation, SHA-256 verification, conflict copies, and optional version backups.
- Added the official Embodied Worker elephant brand artwork.
