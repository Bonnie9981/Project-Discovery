# DISC-0033 Literature

## 問題
稜柱圖 C_n × P_2、Möbius 梯、3×n 格子 P_3 × P_n 的定位支配集（LD）、識別碼（ID）**總個數**是否已有人算過。

## 已知成果
- S001 離線 OEIS 全庫（快照 091a90f51479）：同圖族已有稜柱圖支配集 A284702、全支配集 A296102、極小／最小版本 A290336、A303006、A303053、A347634；Möbius 梯全支配集 A295420；3×n 格子極小支配集 A286848、最小支配集 A350821；3×n 支配集 A218349（我們的程式也重現）。全文沒有 "identifying code"、"locating-dominating"。
- S002 網路搜尋（2026-11-28）：只看到「最小識別碼大小」（arXiv 1602.04089，Cartesian product graphs）、環狀格子的最小值（arXiv 1708.00758）、稜柱圖最小支配集按同餘類計數（arXiv 2601.03488）。

## 研究空白
六串 LD／ID 計數在 OEIS 都找不到（`lookup.find` 從第一項和中段各查一次），網路粗查也沒看到全部集合個數的計數。

## 查詢紀錄
- S001：`discovery.newseq.lookup.find`、`oeisdb.grep`（"dominating sets in the n-prism"、"n-Moebius"、"grid graph P_3"、"identifying code"、"locating"）。
- S002：WebSearch "number of identifying codes OR locating-dominating sets prism graph Moebius ladder grid P_3 x P_n counting enumeration"。
- 沒查 MathSciNet／zbMATH。
