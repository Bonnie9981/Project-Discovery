# OEIS 新序列草稿：Möbius 梯（2n 個頂點）的定位支配集個數

由使用者本人送出。英文只是參考，**請用自己的話改寫**（OEIS 禁止 AI 寫的留言全文），一次只送一條，等編輯回覆再送下一條。署名 `_Chi Hsia_, <送出日期>`。AI 聲明用自己的話寫，例如 "Found and proved with the assistance of an AI system (Claude)."；只有自己讀懂並核對過證明，才加 "the author has checked the proof"。查重：離線 OEIS 全庫（快照 091a90f51479）找不到這串數字，全文也沒有 "identifying code"、"locating-dominating"。**不等於新的。**

- 證明連結：https://github.com/Bonnie9981/Project-Discovery/blob/main/paper/prisms-moebius-grid3.md （Sections 3, 5，電腦輔助證明）；b-file：`b_ld_moebius.txt`；檢查程式：`results/prism-locating/code/check_batch3.py`
- 要能自己講的證明：條件只牽涉距離 2 以內的頂點，所以只看相鄰幾欄。環狀的圖把每一欄當成一個字母，合格的集合就是「轉一圈回到原點的走法」，個數等於轉移矩陣 n 次方的跡（對角線和）；矩陣大小固定，所以一定滿足一條固定長度的遞迴，電腦把它算出來並嚴格驗證。這是電腦輔助證明。

**Name**
```
Number of locating-dominating sets in the n-Moebius ladder.
```
**Data（offset 3）**
```
16,163,513,1768,6170,21571,74997,260587,907096,3157504,10988864,38242610,133093251,463202259,1612062148,5610374455,19525509850,67953704083,236496017024,823065638490,2864475555031,9969096054712,34694963885688,120747207870686,420230678292207,1462508543695138
```
**Formula**
```
G.f.: x^3*(16 + 115*x + 8*x^2 + 34*x^3 - 5*x^4 - 59*x^5 - 224*x^6 + 287*x^7 + 315*x^8 + 4*x^9 + 137*x^10 + 210*x^11 - 8*x^12 + 25*x^13 + 68*x^14 - 102*x^15 - 53*x^16 - 43*x^17 + 8*x^18 - 44*x^19 - 13*x^20 + 20*x^21)/(1 - 3*x - x^2 - 2*x^3 - 2*x^4 + 14*x^6 - 9*x^7 - 16*x^8 - x^9 - 3*x^10 - 7*x^11 - x^12 - x^13 - 5*x^14 + 4*x^15 + 2*x^16 + 2*x^17 - x^18 + 2*x^19 + x^20 - x^21).
```
**Comments**
```
For n >= 4 the count equals trace(R*T^n), T a fixed 0/1 transfer matrix and R the permutation that swaps the two rows of every column, which gives the linear recurrence; the recurrence was certified from 2D exact terms, D the matrix size. See the link.
```
**Crossrefs**: 同批：moebius-identifying、prism-locating（同分母）。另見第二批梯子圖 P_2 × P_n 的序列。
**Keywords**: nonn
