# OEIS 編輯草稿：A269637（補上遞迴漏掉的三項）

由使用者本人登入 OEIS 後送出。Claude 只準備內容清單，不代為送出。

送出前：
- **先讀** OEIS 對 AI 輔助內容的規定（docs/RESEARCH_STANDARDS.md 第 7 節）：下面英文只是參考，**留言用自己的話重寫**。
- **一次只送一條。** 下面英文**不要直接貼**，用自己的話寫。送出前上 OEIS 網站看一眼條目現況。
- **署名：** `- _Chi Hsia_, Dec 03 2026`（改成實際送出那天）。
- **自己驗一次：** 用 `code/check_a269637.py`（不用裝套件）；它會印出 n = 11 時原式右邊是 199034092，但 a(11) = 199677806。也可以看表格 A269640 的 FORMULA：「k=5: [order 13]」，而 A269637 就是第 5 行（Column 5），條目裡卻只印了 10 項。
- 要能用自己的話說出大意：「這個計數只要記住最後一個數字和最後一個重複值，一共 42 種狀態，所以數列一定滿足一條遞迴；原式少了最後三項，補上之後我用程式算到 n = 400 都對，而且 42 種狀態的情況下，連續對 42 個以上就保證永遠對。」

## FORMULA

把

```
Empirical: a(n) = 29*a(n-1) -330*a(n-2) +1730*a(n-3) -2815*a(n-4) -9981*a(n-5) +36088*a(n-6) +31192*a(n-7) -161403*a(n-8) -158561*a(n-9) +291970*a(n-10)
```

請編輯改成

```
a(n) = 29*a(n-1) -330*a(n-2) +1730*a(n-3) -2815*a(n-4) -9981*a(n-5) +36088*a(n-6) +31192*a(n-7) -161403*a(n-8) -158561*a(n-9) +291970*a(n-10) +583350*a(n-11) +364874*a(n-12) +80630*a(n-13) for n > 13.
```

並加一句（自己的話）：

```
The previous version omitted the last three terms (it fails at n = 11); A269640 already gives order 13 for column 5. The recurrence has a computer-assisted proof: the words can be counted with 42 states (last letter, last repeated value), so the difference of the two sides satisfies a linear recurrence of order at most 42, and it is 0 for n = 14..400. - _Chi Hsia_, Dec 03 2026
```

（「Empirical」可以拿掉，因為已證明；要不要拿掉由編輯決定。）

**Reason for edit**：`Restored the three missing terms of the recurrence (the printed one fails at n=11).`
