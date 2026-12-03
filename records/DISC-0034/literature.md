# DISC-0034 文獻

## 問題

OEIS 有大量「經驗公式」（`Empirical:`，多數由 R. H. Hardin 用 b-file 擬合；`Empirical g.f.` 與 `Conjectures from Colin Barker` 由前 30～40 項擬合）。兩個 AI 顧問（2026-12-03）建議：(1) 用我們的轉移矩陣證明器把格子計數條目的經驗公式嚴格證掉；(2) 全庫掃描「公式和條目自己的資料矛盾」找勘誤。本紀錄做兩件事：

1. 家族「Number of n X k 0..1 arrays avoiding P1 and P2 horizontally and Q1 and Q2 vertically」（以及 k X n），每條固定寬度 k 的經驗公式，證明或推翻。
2. 全庫：每條可解析的經驗／猜想遞迴、多項式、g.f. 對照條目的 DATA（%S/%T/%U）。

## 已知成果

- 固定寬度的格子計數一定是 C-finite（轉移矩陣，Stanley EC1 §4.7），所以這些公式「原則上」可證；證明方法是標準的。
- 家族裡 A209647 已寫「Empirical formula (and thus Barker's conjectures) proved by Robert Israel, Mar 07 2018」，表示有人逐條證過少數幾條。
- 本家族其他條目的 %F 都還是 Empirical／Conjecture。

## 研究空白

沒找到對整個家族的系統性驗證；也沒有「哪些經驗公式是錯的」的清單。

## 查詢紀錄

- 離線 OEIS 快照 oeisdata 8ee812df7b7b（2026-12-02），`python -m discovery.oeisdb`。
- 家族名稱正規表示式見 `discovery/arrays/avoid3.py` 的 `NAME`：284 條，其中 215 條是固定寬度（69 條是 n X n 對角線，不在範圍）。
- b-file：oeisdata 的 `files/` 是 Git LFS 指標，LFS 下載被容器代理擋（oeis/oeisdata 不在授權清單）、使用者電腦也沒有網路；所以全庫掃描只能對照 DATA，不能對照 b-file。
