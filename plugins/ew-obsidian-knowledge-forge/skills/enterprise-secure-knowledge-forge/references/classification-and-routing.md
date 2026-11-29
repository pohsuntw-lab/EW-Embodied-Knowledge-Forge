# Classification and routing

## Private-by-default processing / 私人知識預設

A request to forge supplied ordinary personal or internal documents authorizes processing for that task, not public disclosure, model training, or ownership transfer. Do not require a P0 declaration. Default ordinary nonpublic documents to P1, private requester audience, cloud-approved for this task unless a concrete policy restriction or sensitive indicator exists. Record this as a task-level assumption, not verified enterprise policy. Respect stated training opt-out; do not claim to inspect settings or guarantee zero retention. Ask only when a concrete risk, authority dispute, or explicit enterprise restriction requires a decision. P2/P3 restrictions remain for genuinely sensitive material; never downgrade to bypass them. Publication and shared retrieval approval remain separate. Never send private source content to GitHub or external destinations without authorization.

一般私人或內部文件直接鍛造，不要求宣告公開。處理授權不等於訓練、公開或權利移轉。預設 P1、僅請求者可用；有具體敏感風險或企業限制才詢問。保留來源、權利歸屬及候選審核；不得保證零留存。

## Classification guide

| Class | Indicators | Default route |
| --- | --- | --- |
| P0 Public | Already approved for public distribution | `cloud-approved` or `local-only` |
| P1 Internal | Routine internal process or training material without sensitive identifiers or competitive detail | Enterprise-approved AI or `local-only` |
| P2 Confidential | Customer/supplier identity, quote, cost, contract, operational parameter, non-public architecture, source code, detailed incident data | `cloud-sanitized` or `local-only` |
| P3 Restricted | Password, token, private key, regulated personal data, critical recipe, crown-jewel know-how, unpublished patent disclosure, security exploit detail | `local-only` |

When indicators span classes, use the highest class. Customer policy may raise a class or prohibit a route. Never lower a class merely to finish the task.

## Sanitized derivative

A P2 cloud derivative must be prepared outside the cloud chat. Remove or locally tokenize identifiers and unnecessary exact values while preserving the relationships needed for reasoning. The rehydration map remains in the enterprise environment and is never included in prompts, manifests, checkpoints, or ZIPs.

Record:

- original source ID, without embedding protected content;
- sanitization operator or system, if supplied;
- sanitization time, if supplied;
- method category;
- derivative hash, when available;
- residual-risk reviewer and decision, when supplied.

Do not call a derivative anonymous when re-identification remains possible. Prefer `sanitized` or `tokenized`.

## Route decision

Use `blocked` if any of these are unresolved:

- source owner or processing authority, when concretely disputed;
- class;
- intended audience;
- enterprise-approved AI environment, when explicit enterprise policy requires it;
- required sanitization evidence;
- required human reviewer for publication, not private candidate creation.

Do not ask the user to reveal protected content to help decide whether revealing it is safe. Ask for metadata or route to a local reviewer.

