# DISC-0035 實驗

## 方法

1. `summarize.py`：把 DISC-0034 的 248 行（range 179＋fail_late 69；假警報 29 不看）配上條目名稱、%E 行，輸出 `summary_248.json`。137 行名稱是細胞自動機（Robert Price 2016–2017 的 Rule N 條目），111 行是其他。
2. 細胞自動機：`discovery/arrays/ca2d.py` 照條目 Mathematica 程式寫一維（Wolfram 編號）和二維（5 或 9 鄰居外總和，新值 = 規則碼第「中心 + 2×鄰居 ON 數」位）模擬，用邊長 2·stages+3 的環面（訊息一步最多走一格，所以前 stages 步等於無限平面）。`cacheck.py` 對每條算出 ON 數、差分、部分和、x 軸／對角線二進位與十進位等候選，挑出和 DATA 完全相同的那一個，再拿條目 F 行的遞迴代入，求「從哪個 n 起到第 500 步都成立」。
3. 其他條目：逐條讀全文。能定義成有限狀態計數的自己寫 DP（A269637、A253813），和 DATA 比對後用 Berlekamp–Massey 找最小遞迴。g.f. 類的 fail_late 多數是 offset／x 次方慣例（例 A238806 g.f. 少乘 x），沒有逐條處理。
4. 三個重點條目各寫一支不靠專案程式的檢查程式（`results/<A號>/code/`），只用標準 Python。

## 結果

- **細胞自動機 136 行（A334501 沒有規則碼、不算）**：模擬和 DATA 全部一致（A270088 是「第 2^n−1 步」，候選沒涵蓋，沒比對）。
  - 131 行：公式到第 500 步都成立，但真正起點比條目寫的晚 1～9（`ca_ranges.json`；起點差 2 的 54 行、4 的 23 行、3 的 20 行……）。這是「for n>k」寫太早的小錯，**不逐條送**。
  - **A265382**：F 行遞迴 a(n)=2a(n−1)−2a(n−2)−a(n−3)+a(n−4) 在 n = 5..1000 每一項都不成立（n=5：右邊 10，a(5)=27）；同段 g.f. 的分母給出 a(n)=a(n−1)+2a(n−2)−2a(n−3)−a(n−4)+a(n−5)，n=5..1000 全成立。
  - **A283644**：Barker 的 a(n)=10a(n−1)+a(n−8)−10a(n−9)（n>11）在 n=12..500 每一項都不成立（DATA 內的 n=12..19 就不成立）；同段 g.f. 和遞迴不等價，展開後 a(2)=111≠101；a(n)=a(n−2)+10^8·a(n−8)−10^8·a(n−10) 在 n=16..500 成立、n=15 不成立。同族 A283645～A283647 是起點問題（寫 n>11，實際 n>15）。
  - **A286772**：「a(n)=1 for n>2」「a(n)=2^(n+1)−2 for n>2」少了「n 偶數／n 奇數」（資料：偶數 n≥4 是 1，奇數 n 是 2^(n+1)−2）。小錯，列入清單。
- **A269637**：DP 和 DATA 20 項一致，狀態 42 個。條目 order-10 遞迴在 n=11..400 全不成立；BM 給 order 13，就是條目遞迴後面再加 +583350a(n−11)+364874a(n−12)+80630a(n−13)，n=14..400 成立。表格 A269640 的 F 行本來就寫「k=5: [order 13]」，同族第 3、4、6、7 行（A269635、A269636、A269638、A269639）的遞迴自算到 300 項都對（critic 另寫程式重算，見 `critic_siblings.log`）。
- **A253813**：DP 和 DATA 20 項一致；Hardin 的 order-18 遞迴（沒寫範圍）在 n=19..27 不成立、n=28..800 成立（`a253813.log`，狀態最多 64·5+64=384 個 < 773）。列入下一批。
- **A305503**：Barker g.f. x^14·(…) 差一個 x（offset 1，a(15)=9 才是第一個非零項）。小錯，列入清單。
- **A141135**：幾何最小值，無法自己重算，維持 DISC-0034 的「公式和 DATA 衝突」，不判哪邊錯。

## 重現方式

```
python -m discovery.oeisdb fetch && python -m discovery.oeisdb build
python records/DISC-0035/summarize.py
python records/DISC-0035/cacheck.py 500 > records/DISC-0035/cacheck_500.log   # 約 5 分鐘
python records/DISC-0035/a253813.py 800
python results/A265382/code/check_a265382.py
python results/A269637/code/check_a269637.py
python results/A283644/code/check_a283644.py 300
```
