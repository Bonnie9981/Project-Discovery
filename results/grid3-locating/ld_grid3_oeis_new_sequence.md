# OEIS 新序列草稿：3×n 格子圖 P_3 × P_n 的定位支配集個數

由使用者本人送出。英文只是參考，**請用自己的話改寫**（OEIS 禁止 AI 寫的留言全文），一次只送一條，等編輯回覆再送下一條。署名 `_Chi Hsia_, <送出日期>`。AI 聲明用自己的話寫，例如 "Found and proved with the assistance of an AI system (Claude)."；只有自己讀懂並核對過證明，才加 "the author has checked the proof"。查重：離線 OEIS 全庫（快照 091a90f51479）找不到這串數字，全文也沒有 "identifying code"、"locating-dominating"。**不等於新的。**

- 證明連結：https://github.com/Bonnie9981/Project-Discovery/blob/main/paper/prisms-moebius-grid3.md （Sections 4, 5，電腦輔助證明）；b-file：`b_ld_grid3.txt`；檢查程式：`results/prism-locating/code/check_batch3.py`
- 要能自己講的證明：條件只牽涉距離 2 以內的頂點，所以只看相鄰幾欄。一欄一欄往右加，只記最後 5 欄的狀態；中段每一步都是同一個矩陣。電腦驗證「某一步的狀態向量恰好等於前幾步向量的固定組合」，之後每一步都乘同一個矩陣，所以遞迴永遠成立。這是電腦輔助證明。

**Name**
```
Number of locating-dominating sets in the grid graph P_3 X P_n.
```
**Data（offset 1）**
```
4,34,229,1566,10627,71989,489465,3325830,22591330,153474299,1042620504,7083004263,48118141491,326888378987,2220702427973,15086249427556,102487799697729,696246555605140,4729921679997516,32132523921929377,218290949423241714,1482950380699980114
```
**Formula**
```
G.f.: P(x)/Q(x) where Q has degree 51 and P has degree 51 (P(0) = 0); the coefficient lists are in the linked file gf_grid3-locating.txt. Equivalently a(n) satisfies a linear recurrence of order 51 with constant coefficients.
```
**Comments**
```
The g.f. was obtained from a column-by-column transfer matrix; the linear recurrence was certified by checking one vector identity for the state vectors, which then propagates to all later steps; this proves the recurrence for n >= 67, and all smaller terms were computed exactly. See the link.
```
**Crossrefs**: 同批：grid3-identifying。另見第二批梯子圖 P_2 × P_n 的序列。
**Keywords**: nonn
