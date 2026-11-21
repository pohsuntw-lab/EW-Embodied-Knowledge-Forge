# Original documents and full-text notes

Apply this contract to every standard Obsidian Vault ZIP. For a document batch,
inventory each selected file individually, including selected members of an
uploaded ZIP. Keep governance decisions from intake. Register blocked sources
and any user-approved exclusions with reasons in the Source Register. A file
selected for inclusion is incomplete until both its original and its full-text
notes are ready. If only extracted text is accessible, request the file bytes
rather than generating a substitute PDF or claiming completion.

## Preserve and link the two representations

1. From the admitted original bytes, compute SHA-256 before staging. Copy each
   original byte-for-byte to `90-Originals/<source_id>/<filename>`. Preserve
   the source filename when portable. If necessary, sanitize the destination
   name and record the mapping in the Source Register. Exclude unrelated
   files, secrets, executable files, and containers such as the upload ZIP.
   Follow existing enterprise rules for P2/P3. An admitted, sanitized copy
   has its own source identity and hash.
2. Render every readable part to Markdown under `90-Sources/<source_id>/`.
   Preserve wording, ordering, headings, body text, table cells, captions,
   footnotes, appendices and repetition. Preserve or reference non-text
   evidence and record its source location. If OCR or extraction fails, record
   the exact missing range, request a readable copy and keep the source
   incomplete. Long documents may use multiple consecutive notes. Verify
   all source pages, sections or sheets are covered before marking processed.
3. In each full-text note put a clickable Vault-relative file wikilink,
   including its extension, in a Sources section. Link topic summaries
   separately to the full-text notes. Record source ID, original filename,
   destination path, hash, Markdown paths, and covered ranges in the Source
   Register. Preserve the original bytes in the current ZIP volume together
   with all of that source's full-text parts. Size a batch accordingly.

## Build and verify

Before building, write `00-Home/Source Files.json` for standalone packages,
or a unique `00-Home/Source Files-PartNN.json` for each project volume.
The JSON array contains every selected original being delivered in that volume.
For a volume solely containing indexes or visible chat content with no source
file, use an empty array. Visible chat still needs a readable transcript. If a
chat export was uploaded as a file, it follows the normal document rules.

Example entry (replace the example digest with one computed from the original):

```json
[
  {
    "source_id": "DOC-001",
    "original": "90-Originals/DOC-001/設備巡檢.pdf",
    "sha256": "<SHA-256 of admitted original bytes>",
    "full_text_notes": ["90-Sources/DOC-001/設備巡檢.md"]
  }
]
```

Use `[[90-Originals/DOC-001/設備巡檢.pdf|原始文件]]` in the full-text
note. Run `build_vault_zip.py <staging> <output.zip> --vault-name <name>`.
For numbered volumes, add `--part NN` to select the corresponding manifest.
The builder checks required file presence, SHA-256, note presence and original
file links, plus ZIP integrity. It cannot establish transcription completeness:
compare the Markdown with the extracted source ranges or original and record
the result in the receipt. A source with unresolved gaps is incomplete.
