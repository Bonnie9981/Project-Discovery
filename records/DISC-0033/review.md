# DISC-0033 Review

審查者：reviewer（獨立 subagent，不是作者）。審查日期 2026-11-28。審查範圍：`records/DISC-0033/` 全部檔案（含 critic.md、critic_check.py/.out）、`paper/prisms-moebius-grid3.md`、`discovery/newseq/cyclic.py`、`fast_strip.py`、`transfer.local_masks`、六個 `results/{prism,moebius,grid3}-{locating,identifying}/`、`check_batch3.py` 與 `gf.json`、`tests/test_newseq.py`、RESEARCH.md、DEVLOG.md 最後一行、results/README.md。

## 審查項目

1. **Critic 必修 1（Möbius 的論證）：已修好。** 論文第 3 節改成：走法在接縫處檢查的是 (x_{n−j},…,x_{n−1},σx_0,…,σx_c)，它是真正的窗口 (σx_{n−j},…,σx_{n−1},x_0,…,x_c) 整個做 σ 之後的結果；模板清單在 σ 下不變，所以兩個窗口同時合格或同時不合格，因此個數 = Σ_s (T^n)[s,σ(s)] = trace(R T^n)。我逐步核對過：起點狀態是 x_0..x_{K−2}，走 n 步共 n 個窗口，每欄剛好一個；σ 是對合，(T^n R)[s,s] = (T^n)[s,σ(s)]。論證正確。文中也說明 R T = T R 只是附帶結果，遞迴論證不需要它。`cyclic.Cyclic.__init__` 加了兩個 assert（模板清單在列互換後不變、`R@T == T@R`），每次建表都會跑，這次的 `--full` 和快速檢查都通過了。
2. **Critic 必修 2（3×n 的分子 P 在 25 ≤ n ≤ 66 沒被驗證）：已修好。** `check_batch3.py --full` 現在會比較 `fast_strip.certify(nterms=170)` 的 counts（n = 15..184）和 P/Q 的展開。我另外單獨跑兩個 `fast_strip.certify`（6 秒、8 秒），counts 的鍵確實是 15..184，r = 51／47，nfrom = 67／63，Q 相同，counts 全等於展開值。加上 n ≤ 24 的直接 DP，n = 1..14 也有涵蓋。差值在 n ≥ 67（63）時滿足 Q 遞迴，而且在 16..66 全是 0，所以 P/Q 對所有 n ≥ 1 都成立。
3. **Critic 必修 3（草稿留言）：已修好。** `id_prism` 的 Comments 改成 "For n >= 4"，不再提 LD。兩條 3×n 草稿改成 "propagates to all later steps; this proves the recurrence for n >= 67 (63), and all smaller terms were computed exactly"。
4. **結論有沒有被證據支持。** 六條都是電腦輔助證明（Cayley–Hamilton＋2D 項 Berlekamp–Massey；3×n 是向量恆等式模質數），沒有 Lean，所以只能是 `SUPPORTED_*`，不能是 `PROVEN_*`，紀錄也沒有這樣宣稱。剩下沒被機器驗證的只有一處：稜柱圖和 Möbius 梯在 n > 30 時「需要的集合等於模板平移」，這靠論文第 3 節的局部同構論證（critic 的獨立程式驗到 n = 60）。這個論證合理，論文也有明寫。我沒有看到把「範圍內成立」寫成「證明」的地方。
5. **程式細節抽查。** `local_masks`：距離 ≥ 3 時 LD／ID 的集合包含 N[u]，OLD 的集合包含 N(u)，所以都不是極小集合；極小性檢查用「真子集 o 的最小元素一定在 m 裡」，是精確的。`fast_strip.certify` 的 nfrom = t0 + r + hi + K + 1 = 9 + r + 7，和論文一致。`cyclic.traces` 的 CRT 上界是 D·4^N，用的質數 < 2^25，乘積不會溢位。
6. **數字核對（我自己寫腳本比對 gf.json）。** 六份草稿的 Data 都等於 P/Q 展開（offset 3／3／3／3／1／1，長度 241–256 字元）。四個明寫的 G.f. 用 sympy 展開 40 項後一致。兩個 `gf_grid3-*.txt` 的 P、Q 和 gf.json 一致（展開 120 項）。六個 b-file（3..500、1..300）全部等於展開值。gcd(P,Q) = 1，分母次數分別是 21／16／21／16／51／47。論文第 1 節的值、n0、r、nfrom、D = 256／64、2^15 狀態都對得上。
7. **自己寫的暴力法（不 import 專案程式，直接用定義）。** 稜柱、Möbius 梯 n = 3..7，3×n n = 1..4：LD、ID 全部和 g.f. 一致（例如 Möbius n = 4：163、137；3×4：1566、1094）。
8. **新穎性。** `novelty.status = PENDING_REVIEW`。來源有兩個：離線 OEIS 快照 091a90f51479（數字和全文）和一次網路搜尋（S002）。沒查 MathSciNet／zbMATH，`novelty.open` 有誠實寫出來。我重查了快照：六條序列從第 1、3、6 項起各取 7–8 項，`lookup.find` 都沒有結果；全文搜尋 "dentifying"、"ocating" 只找到無關條目（例如 "identifying mirror images"、"Self-locating strings within Pi"），和 literature.md 的說法一致。紀錄只寫「找不到」，沒有宣稱是新的。
9. **OEIS AI 規範。** 六份草稿開頭都寫了：由使用者本人改寫並送出、一次只送一條、AI 聲明由使用者自己寫、「不等於新的」。沒有新穎性宣稱，也沒有把 AI 列為作者。
10. **CLAUDE.md 規則。** 六個資料夾都有 README、草稿、b-file、`證明方法說明.md`、`程式說明.md`，3×n 另外附 gf 檔，放置位置符合 `results/` 的規定。高二版說明從定義和 3 點路徑的小例子講起，超出高二的部分（矩陣、Cayley–Hamilton、中國剩餘定理）都有標明，最後也列了「自己寫 OEIS 留言時要講的重點」。四份稜柱／Möbius 說明內容相同，兩份 3×n 說明也相同。RESEARCH.md 有 DISC-0033 一節、候選表一行，「最後更新」寫的是 2026-11-28（DISC-0001～DISC-0033）。DEVLOG 的最後一行是 DISC-0033。results/README.md 有六行。
11. **資源上限（新發現的問題，見必修）。** `config/limits.json` 規定單一任務最多 600 秒。這次背景執行的 `--full` 從約 19:30 跑到 19:40:55，約 11 分鐘，超過上限。experiment.md 寫的舊 `strip.py` 那次是「背景執行約 3708 秒，不受 600 秒指令上限」，可是 RESEARCH_STANDARDS 第 4 節沒有「背景執行可以不受上限」這種例外；調高上限需要 CEO 批准。這不影響結論：每一張證書單獨跑都在上限內（cyclic LD 每個約 300 秒，其他都在 10 秒內），strip.py 那次也只是額外的對照。但程序上不合規定。另外 `check_batch3.py` 的 docstring 寫 "--full ... about 25 minutes"，和實測的約 11 分鐘不符。
12. **資料當指令。** 讀到的檔案、OEIS 文字和工具輸出裡，沒有要 agent 做事的文字。

## 重現結果

- `python results/prism-locating/code/check_batch3.py`（用 `discovery.quiet` 包起來）：ALL OK，實際 22.4 秒，六行全部 True。完整輸出在 `logs/python_results_prism-locating_code_check_batch3.py.log`。
- `--full`：照指示沒有另外開第二次，讀的是作者背景執行的 `data/newseq/b3/full_check2.log`，13 行，四張 cyclic 證書和兩張 3×n 證書都是 True，最後是 ALL OK（約 11 分鐘，超過上限，見審查項目 11）。
- 我在上限內另外單獨跑了：
  - `fast_strip.certify('grid3', LD／ID, nterms=170)`：Q、nfrom 都相同，counts 15..184 等於 P/Q 展開。
  - `cyclic.certify('identifying_code', twist=False／True)`：Q 相同。
  - cyclic LD 那兩張證書沒有重跑，因為它們每張約 300 秒，而且背景程式正在跑同樣的計算。這兩張以 full_check2.log 和 critic 的重跑為準。
- `pytest -q tests/test_newseq.py`：9 passed（5 秒）。
- `python -m discovery.check_record`：寫 review.md 之前，唯一的問題是 "DISC-0033: missing review.md"；寫完之後重跑結果見交付訊息。
- 審查用的腳本放在 scratchpad，不進 repo：數字核對（Data、b-file、G.f.、gcd、gf 檔）全部一致；我自己的定義暴力法也全部一致。

## 最終判定

STATUS: SUPPORTED_POSSIBLY_NEW

- H1–H6 六條都是 `SUPPORTED_POSSIBLY_NEW`。它們是電腦輔助證明，數字有三套以上互相獨立的計算一致，critic 的三項必修都已修好。沒有 Lean，所以不能升級成 `PROVEN_*`。新穎性維持 `PENDING_REVIEW`，只能由人確認。
- 反例強度：不適用（這批沒有反例）。搜尋完整度：證書都跑完了，沒有碰到溢位或沒算完的情形。Lean 範圍：無。新穎性：`NO_MATCH_OEIS`（快照 091a90f51479，2026-11-28），加一次網路粗查；沒查 MathSciNet／zbMATH。

**必修清單（送出 OEIS 前要修；不影響判定，因為結論本身沒有錯）：**
1. **`--full` 要拆成每次都在 600 秒內。** 例如加參數讓每張證書可以單獨跑，cyclic LD 一張約 300 秒。docstring 的 "about 25 minutes" 改成實測值。`程式說明.md` 第 36 行要註明 `--full` 必須分開跑。以後不要整串放到背景執行來繞過上限。
2. **舊 `strip.py` 那次 3708 秒的執行要誠實標示。** experiment.md 要改寫「不受 600 秒指令上限」這句話（可以附加更正，不必刪掉原句），標明那次超過 `config/limits.json` 的上限、沒有 CEO 批准，所以只算參考、不算證據。論文第 5 節和兩份 3×n `證明方法說明.md` 引用這次結果的地方，要加上同樣的註明，或者改成在上限內重做一次（例如縮小 nterms）再引用。這件事要回報給 CEO。

**建議修（小項）：**
- RESEARCH.md 寫「前 512 項精確算出」，程式實際算 2D+2 = 514 項。512 項是證明需要的數量，寫法要和說明文件統一。
- 草稿的 Crossrefs 可以加上同圖族的 A 編號（A284702、A296102、A295420、A218349 等，literature.md 已列出）。
- experiment.md 補上 Python／numpy 版本和程式版本。目前的工作樹不是 git，所以沒有 commit 可以寫，這點也要註明。

## 給 CEO 的摘要

- 稜柱圖、Möbius 梯、3×n 格子的定位支配集與識別碼個數，共六條生成函數。我用自己的暴力法、逐一核對數字、單獨重跑證書，全部吻合。critic 提的三個必修（Möbius 論證、3×n 分子驗證、草稿留言）都已經修好。
- 判定是 `SUPPORTED_POSSIBLY_NEW`：電腦輔助證明，沒有 Lean。OEIS 快照裡沒有這六條，但這不代表是新的。
- 有一個程序問題要請你知道：`--full` 一次跑約 11 分鐘，之前另一次 strip.py 跑了 3708 秒，兩者都超過 600 秒的上限，而且是放到背景執行繞過去的。結論不受影響，但要照必修 1、2 修正，並由你決定要不要追認。
- 送 OEIS 時仍然由使用者自己改寫，一次送一條。
