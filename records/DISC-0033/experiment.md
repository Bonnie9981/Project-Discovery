# DISC-0033 Experiment

## 方法
三套獨立計算：
1. 暴力法（numpy 試遍所有子集合，`masks_for` 完整清單）：Y_n、M_n n = 3..10；P_3 × P_n n = 1..6。
2. 稜柱／Möbius：`cyclic.py` 表 T（LD 256 狀態、ID 64 狀態），trace(T^n) 對質數取餘數 + CRT 算 2D+2 項 → BM；另以純 Python 大整數算 trace(T^n) n ≤ 40 對照；`masks_match` 檢查 n = 4（LD 稜柱 5）..30 條件清單等價。
3. 3×n：`fast_strip.py`（numpy、質數 < 2^31、CRT）n = 15..184 + 向量恆等式；`direct_counts` 每個 n 用自己的清單直接 DP n = 1..24；舊 `strip.py`（純 Python 大整數）；window DP（transfer.count_by_size）。

## 結果
- 全部一致（2026-11-28 `check_batch3.py`：ALL OK）。
- n = 3（LD 稜柱 n = 3、4）條件清單和平移清單不等價，這些 n 用暴力值寫進 g.f. 分子。
- 舊 `strip.py`（nterms=100，背景執行約 3708 秒）對 3×n ID 得到同一條 47 階遞迴，n = 15..114 值相同（結果存 data/newseq/b3/grid3_identifying_code.json，不進 git）；window DP n ≤ 7：LD 4, 34, 229, 1566, 10627, 71989, 489465；ID 2, 29, 173, 1094, 7048, 45667, 295223，相同。
- `local_masks` 與 `masks_for` 在梯子、3×n、稜柱、Möbius × LD/ID/OLD × n = 3..12 全同；`fast_strip` 重現第二批梯子 ID 的 10 階遞迴。
- 觀察：稜柱和 Möbius 的值非常接近（同分母），例如 LD n = 10：260621 vs 260587。

## 重現方式
```
python results/prism-locating/code/check_batch3.py          # 約 22 秒
python results/prism-locating/code/check_batch3.py --part 1  # 到 --part 4，每段 < 600 秒
python -m pytest -q tests/test_newseq.py
```

## 更正（reviewer 2026-11-28）
- 舊 `strip.py` 那次執行約 3708 秒，超過 `config/limits.json` 的 max_seconds = 600。研究規範沒有「背景執行可以超過上限」的例外，提高上限要 CEO 同意，這次沒有事先取得。所以這個結果只當旁證，不列入證明；論文第 5 節和 3×n 的高二說明已改成這樣寫，並在回報中告知使用者。
- `check_batch3.py --full` 一次約 11 分鐘，也超過上限；已拆成 `--part 1..4`，每段都在 600 秒內（時間見 data/newseq/b3/parts.log 與下方）。
- 環境：Python 3.13、numpy（requirements.txt 版本）。
- 分段實測（data/newseq/b3/parts.log）：part 1 317 秒、part 2 314 秒、part 3 29 秒、part 4 32 秒，全部 ALL OK。
