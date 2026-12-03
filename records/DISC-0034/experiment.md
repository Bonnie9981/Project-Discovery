# DISC-0034 實驗

## 方法

**家族證明器** `discovery/arrays/avoid3.py`＋`check.py`：

- 名稱解析成「n 列 × 寬 w」問題（k X n 轉置：水平、垂直圖樣交換）。列要避開水平圖樣；狀態是最後兩列 (r1, r2)，加第三列時每一欄的 (r1, r2, r3) 不能是垂直圖樣。a(n) = u·M^(n−2)·1（n ≥ 2），a(1) = 合格列數。
- 精確值：多個質數 p < 2^31 取餘數再 CRT，界 2^(w n)。
- 先和條目 DATA 全部比對（模型檢查）。
- 每條公式轉成「宣稱序列 b(n)」和它滿足的整數遞迴 q（n ≥ n_b）：遞迴照抄、多項式乘 (1−x)^(deg+1)、g.f. 取分母。
- **證明 A（向量恆等式）：** 在某個 n₀ 檢查 Σ q_i·w_{n₀−i} = 0，w_n = u M^(n−2)（列向量）或 M^(n−2)·1（行向量）。兩邊都右（左）乘 M，所以對所有 n ≥ n₀ 都成立，a 從 n₀ 起滿足 q；再加上 a(n) = b(n) 對 n ≤ nmax（nmax ≥ n₀）就得到全部相等。恆等式模質數檢查，質數乘積超過 2(1+Σ|q_i|)·2^(w n₀) 才算數，所以是整數恆等式。
- **證明 B（Cayley–Hamilton 後備）：** 向量恆等式不成立時，a 滿足 M 的特徵多項式（S 階，S = 狀態數）的遞迴（n ≥ S+2），e = a − b 滿足 S+d 階遞迴；檢查 e(n) = 0 對 n ≤ max(S+2, n_b)+S+d。
- 推翻：第一個 a(n) ≠ b(n) 的 n。

**全庫掃描** `discovery/arrays/datascan.py`：所有 %F 以 Empirical／Conjecture 開頭（含 Barker 的 (Start)…(End) 區塊）的行，用同一個解析器產生 b(n)，和 DATA 逐項比。

## 結果

- 家族：215 條固定寬度條目，DATA（5,534 項，從 .seq 原檔讀；sqlite 索引不存 DATA，第一版漏讀、由 critic 抓到後修正重跑）全部和轉移矩陣一致；可解析公式 **434 條全部證明成立**（向量恆等式 431 條，Cayley–Hamilton 3 條：A208416、A207766、A207772），**0 條錯**。25 行沒解析（按 n 奇偶分段的多項式、含 sqrt 的閉式、用其他 A 號表示的式子、Sum 1/a(n) 之類），沒有處理。H1 在可解析範圍內成立。
- 全庫（DATA 對照，修正後）：22,900 條條目、34,269 行公式、約 2.15 萬行可解析，**277 行和條目自己的 DATA 對不上**。用「真實資料代入遞迴看殘差」分類（`python -m discovery.arrays.triage datascan/ds3_*.json --out datascan_triage.json`，欄位意思寫在 `discovery/arrays/triage.py` 開頭）：
  - **179 行「起點寫錯」**：在條目 DATA 範圍內，公式從某個 n 起成立（之後至少 8 項全對），但寫的「for n > k」比這個 n 早（例：A267157 寫 n > 4，資料要 n > 10 才成立；同一行 Barker 的 g.f. 自己就含 x^10 項）。多數是 Robert Price 的細胞自動機條目，可能是資料後來被更正、公式沒跟著改。
  - **69 行「到資料尾端都不成立」**：大部分是解析器的問題（g.f. 的 offset 對不上、公式其實屬於別的序列或別的欄），少數可能是真的錯。已確認的例子：**A141135**（正五邊形拼接最少邊數）的 Barker 2019 猜想 g.f. 與遞迴，和同一天 Jinyuan Wang 補上的 a(21)–a(30) 衝突：增量 4,4,3 的週期在 n = 24 被打破（a(23) = 87、a(24) = 90）。確定的是「公式和 DATA 衝突」，哪一邊錯還沒判定（條目有 more 關鍵字）。
  - **29 行**是比對程式本身的假警報（遞迴殘差全為 0）。
  - 沒有 b-file（LFS 拿不到），Hardin 那種沒寫起點的長遞迴在 DATA 尾端失敗時，分不出是「起點更晚」還是「公式錯」。
  - 這 248 行還沒有逐條讀全文確認，**不能當成勘誤清單**；下一步要一條一條核對，能自己重算的（細胞自動機、格子計數）要自己算。
- 第一版「0 條矛盾」是錯的（DATA 沒讀到），已撤回。

## 重現方式

```
python -m discovery.oeisdb fetch && python -m discovery.oeisdb build
python -m discovery.arrays.check --maxwidth 5 --nmax 240 --out check_w2-5.json
python -m discovery.arrays.check --maxwidth 9 --only $(python -c "import sqlite3,glob;from discovery.arrays.avoid3 import parse_name;c=sqlite3.connect(glob.glob('data/oeis/index/*.sqlite')[0]);print(' '.join(a for a,n in c.execute('select anum,name from seq') if parse_name(n) and parse_name(n)[0]>5))") --nmax 220 --out check_w6-7.json
python -m discovery.arrays.check --only A207766 A207772 --nmax 1500
python -m discovery.arrays.datascan --start A000000 --end A150000 --out ds3_A000000.json   # 另兩段 A150000–A240000、A240000–A999999，每段 < 600 秒
python -m discovery.arrays.triage ds3_*.json --out datascan_triage.json
```

每段都在 600 秒內（家族全部約 2 分鐘；掃描分 4 段，最長 68 秒）。輸出在本資料夾 `check_*.json`／`.log`。

註：critic 的重跑數字（22,899 條、22,325 行可解析、1,072 行）和這裡（22,900、約 2.15 萬、277）不同，是因為這裡的解析器後來改成拒絕「Empirical for n mod …」「column k」這類帶前綴的行（不是同一序列的公式或分段公式），而且掃描用的條目清單由 sqlite 的 %F 行決定，差 1 條來自分段邊界的寫法。
