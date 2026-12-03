# DISC-0034 證明

## 定理對照

沒有 Lean。證明是電腦輔助的：轉移矩陣表示 a(n) = u M^(n−2) 1（定義直接翻譯），加上在一個 n₀ 的整數向量恆等式（模多個質數，乘積超過先驗界），或 Cayley–Hamilton 階數界加足夠多項精確相等。論證寫在 experiment.md「方法」。

## 編譯結果

無 Lean 檔。程式：`discovery/arrays/avoid3.py`、`check.py`；測試 `tests/test_arrays.py`（暴力列舉 vs 轉移矩陣、證明器能證對的公式、能抓錯的公式）。

## 敘述差異

- 只處理 n X k（k 固定）與 k X n；n X n 對角線條目不在範圍。
- 條目沒寫「for n > k」的遞迴，當成「所有左邊下標都 ≥ offset 時成立」；這比條目原意更強，證到了更強的版本。
- g.f. 只比較 offset 以後的係數。
