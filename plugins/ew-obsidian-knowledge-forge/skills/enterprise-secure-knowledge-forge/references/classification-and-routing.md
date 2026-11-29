# Privacy-first classification and routing

Default to private candidate delivery. Public distribution, task processing and model training are separate permissions. Never ask users to declare private knowledge public. Respect platform data controls without claiming to verify them. No zero-retention or DLP guarantee.

| Class | Route |
| --- | --- |
| P0 Public | Authorized cloud or local |
| P1 Internal | Authorized cloud or local |
| P2 Confidential | Cloud if applicable policy permits; sanitized or local otherwise |
| P3 Restricted | Local or specifically approved secure handling; never solicit credentials |
| Unknown | Private candidate processing for ordinary supplied sources; investigate concrete high-risk indicators |

Record already-visible when content is supplied. Do not claim retroactive protection. A task request authorizes processing within its scope, not training or publication. Preserve unknown metadata; do not invent owners, approvals or public status. Block cloud processing when explicit policy prohibits it or concrete high-risk restrictions remain unresolved. Keep sanitization maps local. Publication requires separate named approval. Retain existing schema and validator restrictions until tested; never falsify classification or route to pass validation.
