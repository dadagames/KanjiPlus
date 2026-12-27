import re,collections
from build import GROUP,kata2hira,plain,kana
JA=re.compile(r'[\u3041-\u3096\u30a1-\u30fa\u30fc\u3005\u4e00-\u9fff\u30fb]')
def atoms(s):
    """('g',surf,read) groups and ('c',ch) characters of Japanese text; everything else is a separator ('s',ch)"""
    s=s.replace('**','');out=[];i=0
    while i<len(s):
        m=GROUP.match(s,i)
        if m:
            b,r=m.group(1),m.group(2);out.append(('g',b,b if r[0]=='~' else r));i=m.end();continue
        c=s[i];i+=1
        out.append(('c',c,c) if JA.match(c) and c!='・' else ('s',c,c))
    return out
def runs(at):
    cur=[]
    for a in at:
        if a[0]=='s':
            if cur: yield cur;cur=[]
        else: cur.append(a)
    if cur: yield cur
def rd(a): return kata2hira(a[2])
def sf(a): return a[1]
BOUND=set('はがをにへのねよかもとやで')
def parses(run,keys,W=None,KO=None,maxlen=26,limit=6):
    """all best parses. cost: an unknown atom costs 1000, a token costs W[key] (default 10: function words 5, phrases 16);
    ties are broken by the longest first token. returns (list of parses, number of equally good ones)"""
    W=W or {};KO=KO or {}
    n=len(run);INF=10**9
    best=[INF]*(n+1);best[0]=0;ways=[0]*(n+1);ways[0]=1;prev=[[] for _ in range(n+1)]
    R=[rd(a) for a in run];S=[sf(a) for a in run]
    for i in range(n):
        if best[i]>=INF: continue
        cands=[(i+1,best[i]+1000,False)]
        acc='';accs=''
        for j in range(i,min(n,i+maxlen)):
            acc+=R[j];accs+=S[j]
            if acc in keys:
                if acc in KO and accs not in KO[acc]: continue
                pen=60 if (i==0 and acc in BOUND and j+1<n) else 0
                cands.append((j+1,best[i]+W.get(acc,10)+pen,True))
        for j,c,k in cands:
            if c<best[j]: best[j]=c;ways[j]=ways[i];prev[j]=[(i,k)]
            elif c==best[j]: ways[j]+=ways[i];prev[j].append((i,k))
    out=[]
    def walk(j,acc):
        if len(out)>=limit: return
        if j==0: out.append(acc[::-1]);return
        for i,k in prev[j]: walk(i,acc+[(i,j,k)])
    walk(n,[])
    out.sort(key=lambda p:[-(t[1]-t[0]) for t in p])
    return out,ways[n]
def tokens_of(run,parse):
    return [(''.join(rd(a) for a in run[i:j]),k) for i,j,k in parse]

def best_parse(run,keys,W=None,KO=None,maxlen=26):
    """the parse the page uses: cheapest, and among the cheapest the longest first token, then the longest second token …
    (a backward pass gives the cheapest cost from every point; the forward walk takes the longest token that still reaches it)"""
    W=W or {};KO=KO or {};n=len(run);INF=10**9
    R=[rd(a) for a in run];S=[sf(a) for a in run]
    def cands(i):
        out=[(i+1,1000,False)];acc='';accs=''
        for j in range(i,min(n,i+maxlen)):
            acc+=R[j];accs+=S[j]
            if acc in keys:
                if acc in KO and accs not in KO[acc]: continue
                pen=60 if (i==0 and acc in BOUND and j+1<n) else 0
                out.append((j+1,W.get(acc,10)+pen,True))
        return out
    C=[cands(i) for i in range(n)]
    best=[INF]*(n+1);best[n]=0
    for i in range(n-1,-1,-1):
        best[i]=min(c+best[j] for j,c,k in C[i])
    out=[];i=0
    while i<n:
        pick=None
        for j,c,k in C[i]:
            if c+best[j]==best[i] and (pick is None or j>pick[0] or (j==pick[0] and k and not pick[2])): pick=(j,c,k)
        out.append((i,pick[0],pick[2]));i=pick[0]
    return out
