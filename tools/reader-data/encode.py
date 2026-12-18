import paths
import pickle,json,time,collections,gzip,re,sys
import analyze as A
M=pickle.load(open('morph.pkl','rb'));D=json.load(open('sents.json',encoding='utf8'))
KIND={'punct':0,'n':1,'na':1,'p':2,'v':3,'a':4,'cop':5,'x':5,'adv':6,'adn':6,'cj':6,'int':6}
KRE=re.compile(r'[\u4e00-\u9fff\u3400-\u4dbf々〆ヶ]')
ENT={};ENTL=[]
POS={};POSL=[]
NOTE={};NOTEL=[]
CLB={};CLBL=[]
def ent_id(e):
    w,r,g,p=e
    if not KRE.search(w):r=''
    if r and r==w:r=''
    if p not in POS:POS[p]=len(POSL);POSL.append(p)
    key=(w,r,g,POS[p])
    if key not in ENT:ENT[key]=len(ENTL)+1;ENTL.append(list(key))
    return ENT[key]
CATS=[];CATI={}
def cat_id(c):
    if c not in CATI:CATI[c]=len(CATS);CATS.append(c)
    return CATI[c]
def clb_id(key):
    if key not in CLB:
        d=A.CH_LABELS[key];CLB[key]=len(CLBL);CLBL.append([d[0],cat_id(d[1])])
    return CLB[key]
def note_id(key):
    if key not in NOTE:
        n=A.NOTES[key]
        rec=[cat_id(n['cat']),n['short'],n['long']]
        parts=[[p[0],p[1]] for p in (n.get('parts') or [])]
        ch=clb_id(n['chunk']) if n.get('chunk') and n['chunk'] in A.CH_LABELS else -1
        rec.append(parts);rec.append(ch)
        NOTE[key]=len(NOTEL)+1;NOTEL.append(rec)
    return NOTE[key]
def sid(t):
    h=0x811c9dc5
    for ch in t:
        c=ord(ch)
        us=[c] if c<0x10000 else [0xd800+((c-0x10000)>>10),0xdc00+((c-0x10000)&0x3ff)]
        for u in us:
            h^=u;h=(h*16777619)&0xffffffff
    return format(h,'x')
out={}
bad=0
t0=time.time()
for k,v in D['sents'].items():
    ms=[dict(m) for m in M[k]]
    U,ch=A.analyze_sentence(v['text'],v['toks'],ms,v['tr'])
    total=0;units=[]
    for i,u in enumerate(U):
        ln=u.b-u.a;total+=ln
        kind=KIND.get(u.kind,6)
        fl=kind+(8 if u.aux else 0)
        e=ent_id(u.ent) if (u.ent and u.kind!='punct') else 0
        nt=note_id(u.note) if u.note else 0
        rec=[ln,fl]
        sp=None
        ps=u.meta.get('pspan') if u.kind in('v','a') else None
        if ps and u.note and A.NOTES[u.note]['parts']:
            st,ls=ps
            if len(ls)==len(A.NOTES[u.note]['parts']):sp=','.join(str(x) for x in [st]+ls)
        if e or nt or u.hl or sp:rec+=[e,nt]
        if u.hl or sp:rec+=[u.hl]
        if sp:rec+=[sp]
        units.append(rec)
    if total!=len(v['text'].encode('utf-16-le'))//2:
        bad+=1;continue
    pats=[]
    for u in U:
        for (pk,s,e_) in (u.pats or []):
            pats+= [note_id('P:'+pk),s,e_]
    chunks=[]
    for (s,e_,lab) in ch:
        chunks+=[s,e_,clb_id(lab)]
    rec=[units]
    if pats or chunks:rec.append(pats)
    if chunks:rec.append(chunks)
    out[sid(v['text'])]=rec
print('time',round(time.time()-t0,1),'sentences',len(out),'bad',bad)
data={'E':ENTL,'N':NOTEL,'C':CLBL,'T':CATS,'P':POSL,'S':out}
s=json.dumps(data,ensure_ascii=False,separators=(',',':'))
open('rd_data.json','w',encoding='utf8').write(s)
print('entries',len(ENTL),'notes',len(NOTEL),'chunk labels',len(CLBL),'pos',POSL,'cats',CATS)
print('raw bytes',len(s.encode()),'gz',len(gzip.compress(s.encode(),9)))
for nm,part in [('E',ENTL),('N',NOTEL),('S',out)]:
    b=json.dumps(part,ensure_ascii=False,separators=(',',':')).encode()
    print(nm,len(b),len(gzip.compress(b,9)))
