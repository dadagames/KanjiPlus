# Turn the raw usage counts into: readings sorted most-used first, and the key readings (worth learning first).
import json,re,collections,sys,os,argparse
ap=argparse.ArgumentParser(description='Sort every reading by usage and pick the key readings (the ones worth learning first).')
ap.add_argument('--page',default='../../index.html');ap.add_argument('--raw',default='ru_raw.json',help='output of count_usage.py');ap.add_argument('--out',default='ru_sorted.json')
A=ap.parse_args()
R=json.load(open(A.raw,encoding='utf8'))
S=open(A.page,encoding='utf8').read();dec=json.JSONDecoder()
def blk(name):
    i=S.index('window.'+name+'=')+len('window.'+name+'=');return dec.raw_decode(S[i:])[0]
KNEW=blk('KNEW');EXTRA={a[0] for a in KNEW}
REL=0.25     # a reading is "key" when it is used at least this much compared with the most used reading
CAP=3
def stem(r):
    r=r.lstrip('!');return re.sub(r'-','',re.sub(r'^-+','',r).split('.')[0])
# old-form (kyujitai) kanji are read like their modern counterpart, so they use its counts
KMN=blk('KMN');OLD={}
for ch,t in KMN.items():
    m=re.match(r'Old form of (.)[:,. ]',t)
    if m and m.group(1) in R:OLD[ch]=m.group(1)
for ch,cp in OLD.items():
    for typ in ('on','kun'):
        cm={r[0]:r for r in R[cp][typ]}
        for r in R[ch][typ]:
            q=cm.get(r[0])
            if q:r[1]=max(r[1],q[1]);r[4]=max(r[4],q[4])
out={}
for ch,o in R.items():
    on=sorted(enumerate(o['on']),key=lambda p:(-p[1][1],-p[1][4],p[0]))
    kun=sorted(enumerate(o['kun']),key=lambda p:(-p[1][1],-p[1][4],p[0]))
    kstems=[p[1][0] for p in kun]
    rank={s:i for i,s in enumerate(kstems)}
    raw=sorted(enumerate(o['rawkun']),key=lambda p:(rank.get(stem(p[1]),len(kstems)+p[0]),p[0]))
    nan=sorted(enumerate(o['nan']),key=lambda p:(-p[1][1],p[0]))
    rows=[('on',p[1][0],p[1][1],p[1][4]) for p in on]+[('kun',p[1][0],p[1][1],p[1][4]) for p in kun]
    key=[]
    if rows:
        agg={}    # one entry per spelling: an on'yomi and a kun'yomi with the same kana count together
        for t,l,sc,nc in rows:
            a=agg.setdefault(l,[0.0,0]);a[0]+=sc;a[1]+=nc
        items=list(agg.items())
        M=max(v[0] for l,v in items)
        if M>0:
            k=sorted([(l,v) for l,v in items if v[0]>=REL*M],key=lambda x:-x[1][0])[:CAP]
        else:
            N=max(v[1] for l,v in items)
            k=sorted([(l,v) for l,v in items if v[1]>=0.2*N],key=lambda x:-x[1][1])[:2] if N>0 else items[:1]
        key=[l for l,v in k]
    out[ch]={'on':[p[1][0] for p in on],'kun_raw':[p[1] for p in raw],'nan':[p[1][0] for p in nan],'key':key,
             'orig_on':[x[0] for x in o['on']],'orig_kun':o['rawkun'],'orig_nan':[x[0] for x in o['nan']]}
    assert sorted(out[ch]['on'])==sorted(out[ch]['orig_on']) and sorted(out[ch]['kun_raw'])==sorted(out[ch]['orig_kun']) and sorted(out[ch]['nan'])==sorted(out[ch]['orig_nan']),ch
json.dump(out,open(A.out,'w',encoding='utf8'),ensure_ascii=False)
ch_changed=sum(1 for c,o in out.items() if o['on']!=o['orig_on'] or o['kun_raw']!=o['orig_kun'] or o['nan']!=o['orig_nan'])
print('kanji',len(out),'with a changed order',ch_changed)
for c in '下柏辰衞謂國國':print(c,'on',out[c]['on'],'kun',out[c]['kun_raw'][:7],'nan',out[c]['nan'][:5],'KEY',out[c]['key'])
