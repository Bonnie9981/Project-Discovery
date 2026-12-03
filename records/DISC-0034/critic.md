# DISC-0034 Critic 報告

## 攻擊項目

1. **【必修】datascan「0 條矛盾」是空轉，數字沒有意義。** `data/oeis/index/oeisdb.sqlite` 的 `line` 表裡根本沒有 S/T/U 行（只有 C D E F H N Y；DATA 只在 `seq.nterms` 記了項數，原文在 `data/oeis/oeisdata/seq/A???/*.seq`）。`datascan.py` 和 `check.py` 用 `tag in ('S','T','U')` 查詢，永遠得到空字串，`data=[]`，所以「和 DATA 矛盾」永遠不成立。我把 datascan 複製成 `critic_datascan.py`、改成從 .seq 讀 DATA 後重跑：22,899 條目、34,267 行、22,325 行可解析，**1,072 行和 DATA 矛盾**（不是 0）。抽樣看，大多是解析器的限制造成的假警報：「Empirical (for n>=4)」括號內的範圍被忽略、「Empirical column 7:」是別的序列的欄、多項式只取前一部分。所以原報告的「0 矛盾」既不是證據，我的 1,072 也還不是「錯誤清單」（尚未逐條判定）。這是方法層面的錯誤，experiment.md 的「全庫：0 條矛盾、H2 推翻」要撤回或重寫。家族內 215 條的 434 行在重跑中 0 命中。
2. **【必修】check.py 的「DATA 全部和轉移矩陣一致」同樣是空轉**（`data_ok` 全為 True 是因為沒資料）。我補做了真的：`critic_model.py` 對 215 條共 5,534 個 DATA 項，用 Avoid3 精確值逐項比，0 不符（`critic_model.log`）。所以模型本身沒問題，但 experiment.md 該句要改成引用這個檢查，不是原來的 log。
3. **定義與轉置（獨立暴力）：** `critic_check.py` 不 import discovery，直接依名稱的 R×C 列舉所有 0/1 陣列（水平＝沿列由左到右、垂直＝沿欄由上到下），對 29 條（含 6 條以上隨機的 k X n，寬 6、7 取 n≤3）和真 DATA 比對：0 不符（`critic_check.log`）。k X n 的轉置（水平垂直互換）正確。補充：`critic_dp.py` 用自己的純 Python 動態規劃，A207020 多項式對 n≤80 全對；A207347（3 X n）手動轉置的前 6 項等於 DATA。
4. **證明邏輯讀碼檢查（未發現錯誤，建議補註解）：**
   - 向量恆等式：w_{n+1}=w_n M（列），v_{n+1}=M v_n（行），Σq_i w_{n0-i}=0 往後保持，論證正確；a(n)=u·w_n 正確（a(2)=狀態數，a(1) 單獨取列數）。
   - 質數界：向量各項為非負且 ≤2^(wn)，|Σq_i w|≤Σ|q_i|2^(wn0)，乘積要超過兩倍，足夠。int64 沒有溢位（(c%p)·v<2^62）。
   - Cayley–Hamilton：a 在 n≥S+2 滿足特徵多項式；Q∘C 作用在 e=a−b 實際從 n≥max(S+2+d, rec_from+S) 起成立，程式用 max(S+2,rec_from)+S+d，較保守且階數 S+d，檢查到 nmax 內零值足夠，沒有 off-by-one。
   - 起點：我逐條檢查 PROVED 的 n_at−order ≥ max(offset,1)，0 例違反。唯一 offset=0 的是 A207600（3 X n），a(0) 不在比對範圍，但該公式是無範圍的遞迴，涵蓋 n>14，不影響。
   - 【建議】`Claim.gen` 對 j−L<1 的項偷偷用 a 的值（寬鬆回退），所以沒有「for n>k」的遞迴實際證明的是 n>最大延遲，不是 n≥1。對 OEIS 慣例合理，但報告應寫明。
5. **解析器誤讀（抽樣加探針）：** `critic_parse.py` 餵 20 個刁鑽字串（"for n>3 and n<10"、"for n>3, a(1)=5"、"n=4..20"、a(n-1)*a(n-2)、2^n、無 * 的 "x(1+x)"、分段定義等）全部回 None 或正確的階數，沒有靜默吃掉項。因為 b 與 a 在 n≤nmax 全比對，丟項的誤讀只會變成 REFUTED，不會變成錯的 PROVED。限制是「證明的是解析後的公式」，這點用下一節的獨立求值補強。
6. **【建議】「25 行沒解析」與「numeric_only 2 條」**要在 RESEARCH.md 說清楚是未處理，不是通過。check_w6-7.json 裡有 2 條 numeric_only（不算入 434，正確），experiment.md 已記。
7. **b-file 是 Git LFS 指標：** 13,416 個檔都是 3 行的 pointer（`version https://git-lfs...`），datascan 的 `--bfiles` 沒用到，驗證範圍只有 DATA（約 30～60 項）。但家族內的證明不依賴 b-file（證明對所有 n），所以只影響全庫掃描，不影響 434 條的證明。

## 獨立重算

- `critic_claims.py`：不用 `parse_claim`，自己用 eval／有理數冪級數重寫求值，對 430／434 條 PROVED 公式（check_w2-5＋w6-7 的 432 條中 2 條因尾巴「(End)」我的求值器失敗，另 2 條長序列在 check_long）逐項和**真 DATA**比對：0 不符（`critic_claims.log`）。25 條可比對的項數少於 5（多項式次數高、DATA 短），那些主要靠他們的精確值（nmax=240）。
- `critic_check.py`：29 條對暴力列舉 0 不符。`critic_model.py`：215 條 5,534 項 0 不符。`critic_dp.py`：A207020 到 n=80 全對。
- `critic_datascan.py`：全庫 1,072 條「矛盾」（需人工分流，不是結論）。
- 這個研究線沒有 impl_c 的獨立性要求（非 impl_a/impl_b 結構）；`critic_check.py` 完全不 import discovery，其他 critic_*.py 為了重用 Avoid3 會 import（用 `PYTHONPATH=.` 執行）。

## 未解決的疑點

- 1,072 條全庫「矛盾」沒有分類：多少是真錯的經驗公式，多少是解析器忽略範圍。這可能反而是比原結果更有用的線索，但需要另一條紀錄、先修解析器（處理 "(for n>=k)"、"Empirical column k"、"for n>=k" 在句末）。
- 原 experiment.md、RESEARCH.md、DEVLOG 若引用「0 條和 DATA 矛盾」，需更正（不改已完成紀錄的話，請開新紀錄或附註）。
- CH 後備 3 條（A208416、A207766、A207772）我只讀碼驗證，沒有重算 S 與 need；建議再用一個獨立的精確整數遞迴驗證。
- 各腳本與 log：`critic_check.py/.log`、`critic_model.py/.log`、`critic_claims.py/.log`、`critic_parse.py/.log`、`critic_dp.py/.log`、`critic_datascan.py`（輸出在 scratchpad，統計見本文）。
