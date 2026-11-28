# OEIS 新序列草稿：稜柱圖 C_n × P_2 的識別碼個數

由使用者本人送出。英文只是參考，**請用自己的話改寫**（OEIS 禁止 AI 寫的留言全文），一次只送一條，等編輯回覆再送下一條。署名 `_Chi Hsia_, <送出日期>`。AI 聲明用自己的話寫，例如 "Found and proved with the assistance of an AI system (Claude)."；只有自己讀懂並核對過證明，才加 "the author has checked the proof"。查重：離線 OEIS 全庫（快照 091a90f51479）找不到這串數字，全文也沒有 "identifying code"、"locating-dominating"。**不等於新的。**

- 證明連結：https://github.com/Bonnie9981/Project-Discovery/blob/main/paper/prisms-moebius-grid3.md （Sections 3, 5，電腦輔助證明）；b-file：`b_id_prism.txt`；檢查程式：`results/prism-locating/code/check_batch3.py`
- 要能自己講的證明：條件只牽涉距離 2 以內的頂點，所以只看相鄰幾欄。環狀的圖把每一欄當成一個字母，合格的集合就是「轉一圈回到原點的走法」，個數等於轉移矩陣 n 次方的跡（對角線和）；矩陣大小固定，所以一定滿足一條固定長度的遞迴，電腦把它算出來並嚴格驗證。這是電腦輔助證明。

**Name**
```
Number of identifying codes in the n-prism graph C_n X P_2.
```
**Data（offset 3）**
```
16,149,413,1416,4805,16109,53658,180409,605509,2030492,6809949,22847309,76642466,257092253,862419557,2893025964,9704711133,32554624709,109205230562,366331455873,1228866799765,4122260507276,13828213886413,46387048018645,155606371661970,521984995496197
```
**Formula**
```
G.f.: x^3*(16 + 101*x - 34*x^2 + 129*x^3 - 18*x^4 - 465*x^5 + 184*x^6 - 367*x^7 - 322*x^8 + 373*x^9 - 12*x^10 - 49*x^11 + 390*x^12 + 12*x^13 - 134*x^14 + 128*x^15 - 160*x^16)/(1 - 3*x - 3*x^3 - 8*x^4 + 17*x^5 - 8*x^6 + 7*x^7 + 22*x^8 - 17*x^9 + 8*x^10 + x^11 - 9*x^12 - 10*x^13 + 10*x^14 - 10*x^15 + 8*x^16).
```
**Comments**
```
For n >= 4 the count equals the trace of the n-th power of a fixed 0/1 transfer matrix, which gives the linear recurrence; the recurrence was certified from 2D exact terms, D the matrix size. See the link.
```
**Crossrefs**: 同批：prism-locating、moebius-identifying（同分母）。另見第二批梯子圖 P_2 × P_n 的序列。
**Keywords**: nonn
