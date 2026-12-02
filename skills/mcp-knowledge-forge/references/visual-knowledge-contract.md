# EW MCP 圖文知識接入與可重繪圖形契約 2.0.0

機器可讀定義為 [knowledge-2.0.0.schema.json](../assets/knowledge-2.0.0.schema.json)，採 JSON Schema Draft 2020-12。引用、座標及資料點等跨欄位規則由驗證器補充。外掛版本與資料版本分開管理。

| 欄位 | 定義 |
| --- | --- |
| format / schema_version | ew-mcp-knowledge / 2.0.0 |
| sources / records | 沿用 1.0.0 來源、法規、有效性、分類、路由、受眾及具名核准欄位。每份輸出限一筆原始來源 |
| figures | 文件內所有盤點的圖，包括無法重繪的圖 |
| records[].figure_refs | 穩定 figure_id 的字串陣列。每張圖至少連到一筆相關 record |
| figures[].type | flowchart、architecture、schematic、chart、unsupported |
| figures[].status | complete、partial、unsupported。表示結構化程度 |
| title / description / warnings | 純文字。partial 或 unsupported 需具體警告 |
| figures[].source_refs | 沿用 source_id 與 locator。第一筆是預覽主定位。PDF page 使用正整數字串的實體頁號，印刷頁碼另記 |
| source_region | 主定位畫面的 x、y、width、height。從左上起算，各欄以 0–1 比例表示。null 表示整頁或整幅 |
| drawing / chart | 由 type 決定唯一適用物件。未適用為 null，unsupported 兩欄皆為 null |

以 UTF-8 輸出一份 JSON，保留來源實際檔名，輸出只換最後副檔名。同名來源使用不同目錄。無圖版本使用空 figures 與 figure_refs。Schema 1.0.0 及既有 ZIP 交付入口繼續提供。

## 流程、架構、示意與接線

- 畫布、節點／群組 box 和 edge waypoints 使用同一絕對座標系，原點在畫布左上，x 向右、y 向下。節點、連線、群組 ID 在各集合內唯一，1–64 ASCII 字元。
- shape 限 rectangle、rounded_rectangle、diamond、ellipse、terminal、text。terminal 可表示明確的接點。群組 node_ids 只能指向其框內節點。跨群組連線保留。
- edge.source 與 target 各用 node_id 與節點框內比例座標 x、y。路徑由 source 經 waypoints 到 target。arrow 為 none、end、start、both，線樣式為 solid 或 dashed，分支條件寫在 label。只有來源明示接點時才共用 terminal，交叉線的路徑彼此獨立。
- 無法判讀的線端保持未連接，標明省略了哪一段。可可靠重繪部分用 partial，主要拓樸無法確認的圖用 unsupported。

## 圖表

- mark 支援 line、bar、scatter。各 series 有唯一 name 和有序 points。x 為類別字串或數字，y 為數字。數值從來源依原值、單位和正負號填入。line 依 points 排序繪製，不插補未知數據。
- 類別 x 軸依原順序填 categories、數值界限為 null、ticks 為空。數值 x 軸 categories 為空並提供 minimum、maximum。y 軸使用數值上下界。保留明示數字刻度到 ticks。空 ticks 改用等距參考刻度。bar 限類別軸，y 軸須包含 0，單系列類別不得重複。
- data_quality 的 source_exact 要有明示數值。可合理估讀的點用 visually_estimated、partial 和具體警告。預覽顯示估值狀態。對數軸、餅圖、混合標記、雙軸及無可靠資料的圖視情況用 partial 或 unsupported。

## 驗證與信任

1. 驗證器檢查重複 key、圖形白名單、ID、引用、幾何、群組位置、有限資料點、界限及估值警告。原始與交付 JSON 各限 8 MiB，最多 2,000 records、200 figures、12,000 個圖形元素與資料點。單圖上限見 Schema。超限時回報需處理的項目。
2. 記錄與圖形只使用資料及純文字。禁止 Base64、SVG 程式碼、可執行內容、外部資源與憑證。驗證器拒絕常見形式，鍛造流程仍需覆核語意和保密。遇到受限內容時停下並列出需治理的位置。
3. 固定 renderer 產生本機 PNG，需要 Pillow，直接從 PDF 裁圖另需 PyMuPDF。多語符號使用本機字型。視覺核對須查看原圖和預覽，記錄來源、缺失與修正。缺原始證據、字型、執行能力或覆核時標 UNVERIFIED。complete 與 approved 各由其自身證據決定。
4. 接收端需明確支援 2.0.0，依既有存取、有效性及核准規則取得有權查看的 records。不得透過圖的多重引用放寬受眾。接收端版本不明或只有 1.0.0 時，明確提示相容限制。JSON、PNG 或比對結果無法證明 MCP 已匯入或 BOT 已顯示。

## 執行

```text
python3 scripts/knowledge_package.py validate staging.json
python3 scripts/render_figures.py staging.json --source 原文件.pdf --output-dir review
python3 scripts/knowledge_package.py export staging.json --output-dir delivery
```

PDF 或本機單張圖片可直接並排。Word 和試算表等格式可先以已核對的本機工具擷取畫面，再以 --source-crops 指定包含 FIG-ID.png 的目錄。原始檔名仍記於 JSON。擷取工具、圖的位置及原件雜湊記入工程證據。一般使用者只需提交知識 JSON。
