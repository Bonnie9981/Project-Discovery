from fractions import Fraction as F
def bm(s):
    s=[F(x) for x in s]; C=[F(1)]; B=[F(1)]; L=0; m=1; b=F(1)
    for n in range(len(s)):
        d=s[n]+sum(C[i]*s[n-i] for i in range(1,L+1))
        if d==0: m+=1; continue
        T=C[:]; coef=d/b
        C=C+[F(0)]*(len(B)+m-len(C))
        for i in range(len(B)): C[i+m]-=coef*B[i]
        if 2*L<=n: L=n+1-L; B=T; b=d; m=1
        else: m+=1
    return L,[-c for c in C[1:L+1]]
def first_valid(s,q):
    """smallest n0 (index into s) such that s[n]=sum q_i s[n-i] for all n>=n0"""
    d=len(q); bad=[n for n in range(d,len(s)) if s[n]!=sum(q[i]*s[n-1-i] for i in range(d))]
    return (max(bad)+1 if bad else d), bad
