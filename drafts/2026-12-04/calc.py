import sys; sys.path.insert(0,'.')
from data_prev import TAIEX
WEEK=[("11/30",39904.07,41208.27,39904.07,41119.55),("12/01",41118.57,42291.20,41118.57,41540.04),
("12/02",42262.38,42655.36,40884.15,41252.01),("12/03",41212.15,42212.98,41034.21,42043.09),
("12/04",42348.64,42466.63,40937.90,40963.46)]
S=TAIEX+[(d,c) for d,o,h,l,c in WEEK]
r=[(S[i][0],S[i][1]/S[i-1][1]-1,S[i][1]-S[i-1][1]) for i in range(1,len(S))]
print(len(r),"days", S[0], S[-1], "total", S[-1][1]/S[0][1]-1)
srt=sorted(r,key=lambda x:x[1])
print("worst5",[(d,round(x*100,2),round(p)) for d,x,p in srt[:5]])
print("best5",[(d,round(x*100,2),round(p)) for d,x,p in srt[::-1][:5]])
idx={d:i for i,(d,_,_) in enumerate(r)}
best=[d for d,_,_ in srt[::-1][:5]]; worst=[d for d,_,_ in srt[:5]]
for b in best:
    print(b,"nearest worst dist",min(abs(idx[b]-idx[w]) for w in worst))
import math
def val(excl):
    v=100
    for d,x,p in r:
        if d in excl: continue
        v*=1+x
    return v
print("hold",val(set()))
for n in (1,3,5):
    print("miss best",n,val(set(best[:n])))
print("miss worst5",val(set(worst)))
print("miss both",val(set(best)|set(worst)))
# abs moves by month
for m in ("10","11","12"):
    xs=[abs(x) for d,x,p in r if d.startswith(m)]
    print(m,len(xs),"avg abs %.2f%%"%(sum(xs)/len(xs)*100),">3%:",sum(1 for x in xs if x>0.03))
# volatility clustering: after a |r|>3% day, prob next day |r|>3%
big=[abs(x)>0.03 for d,x,p in r]
nb=sum(1 for i in range(len(big)-1) if big[i]); nbb=sum(1 for i in range(len(big)-1) if big[i] and big[i+1])
ns=sum(1 for i in range(len(big)-1) if not big[i]); nsb=sum(1 for i in range(len(big)-1) if not big[i] and big[i+1])
print("after big day, next big:",nbb,"/",nb," after calm day next big:",nsb,"/",ns)
for d,x,p in r: print(d,round(x*100,2),round(p,2))
# wrap calcs
prev=39308.08; ov=0; intr=0
for d,o,h,l,c in WEEK:
    g=o-prev; s=c-o; ov+=g; intr+=s
    print(d,"gap %.2f session %.2f range %.2f range%% %.2f"%(g,s,h-l,(h-l)/prev*100)); prev=c
print("overnight",ov,"intraday",intr)
