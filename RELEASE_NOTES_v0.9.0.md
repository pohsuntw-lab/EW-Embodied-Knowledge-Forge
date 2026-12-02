# EW Knowledge Forge 0.9.0

外掛 0.9.0 提供圖文知識 Schema 2.0.0，並保留文字知識 Schema 1.0.0 與既有 Obsidian ZIP、續作及企業治理入口。第三個入口可用「把圖文 PDF 鍛造成可重繪的 MCP JSON」啟用 2.0.0。每份文件對應一份同名 JSON。常用的純文字鍛造仍使用 1.0.0。

| 項目 | 結果 |
| --- | --- |
| 正式 Schema、合法／非法範例及 1.0.0 回歸 | IMPLEMENTED |
| 圖形引用、幾何、端點、資料點、大小、複雜度及基本內容檢查 | IMPLEMENTED |
| 固定 PNG renderer、來源頁／圖片並排與單檔匯出 | IMPLEMENTED |
| flowchart、architecture、可確認端點的 schematic、折線／長條／散點圖 | IMPLEMENTED |
| 複雜接線、特殊統計圖及照片 | PARTIAL。以具體警告、partial 結構或 unsupported 來源留存 |
| 真實資料覆蓋 | PARTIAL。測試使用既有公開品牌原圖，以及獨立製作的六頁 PDF 和無圖 PDF。未以客戶工程 PDF 驗證 |
| ChatGPT 平台執行／MCP 匯入／BOT 回答渲染 | UNVERIFIED |
| MCP 後端變更或部署 | NOT IMPLEMENTED，屬接收端責任 |

## 檢查

`npm run check` 包含舊有套件、Obsidian importer、企業狀態、三個技能的發行設定、24 個 MCP 1.0.0、6 個 Obsidian 來源保留、9 組圖文測試。

2.0.0 測試使用 Python 3.11+、`jsonschema`、Pillow 和 PyMuPDF。可從技能內的 requirements-visual.txt 安裝 renderer 套件，另安裝 jsonschema 跑測試。要重建獨立合成 PDF 時使用相同版本的 ReportLab 4.4.9。

工程證據包括六張獨立 PDF 原圖的並排對照。測試圖有三張 complete、兩張 partial 與一張 unsupported。流程分支、架構跨區線、交叉未接、帶負號的精確值、估值警告及不支援圖均有資料項或對照。沒有經技術審核的客戶圖。3 個既有啟動提示的文字及順序保持原樣。

## 相容與回滾

支援 1.0.0 的接收端繼續使用其原有 ZIP／JSON。2.0.0 接收端需明確更新 import allowlist 和存取規則，再使用 figure_refs。詳見 [共用契約](skills/mcp-knowledge-forge/references/visual-knowledge-contract.md)。

GitHub 發行來源以 `d30d971e67c62aff468e1c320a83d511d9c48368` 為本次修改基線。可從該提交重建舊的 0.7.2 外掛 ZIP，如下：

```text
git worktree add --detach ../ew-knowledge-forge-rollback d30d971e67c62aff468e1c320a83d511d9c48368
cd ../ew-knowledge-forge-rollback
node scripts/make-chatgpt-release.js
```

平台回滾使用同一外掛的上一個實際已安裝發行版本。若其管理入口要求版本遞增，使用已備份舊內容和新的外掛版本號發行修復版。2.0.0 JSON 保留於來源端，須明確重新用 1.0.0 鍛造才能交給舊接收端。
