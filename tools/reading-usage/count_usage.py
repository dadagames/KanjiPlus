# How much is each reading of each kanji really used?
# Words: JmdictFurigana (kanji -> reading alignment of every JMdict word) weighted by JMdict's frequency tags.
# Names: JmnedictFurigana, one count per name entry.
import json,sqlite3,re,collections,sys,math,time
import argparse,os
ap=argparse.ArgumentParser(description='Count how much each on\'yomi, kun\'yomi and nanori of every kanji in index.html is really used.')
ap.add_argument('--page',default='../../index.html',help='the built KanjiPlus page (its KRN and KNEW data gives the readings)')
ap.add_argument('--furigana',required=True,help='JmdictFurigana.json from github.com/Doublevil/JmdictFurigana (latest release)')
ap.add_argument('--names',required=True,help='JmnedictFurigana.json from the same release')
ap.add_argument('--jamdict-db',required=True,help='jamdict.db, the SQLite file of the jamdict-data package (JMdict with its priority tags)')
ap.add_argument('--out',default='.',help='folder for ru_raw.json')
A=ap.parse_args()
HOME=A.page;JF=A.furigana;NF=A.names;DB=A.jamdict_db
t0=time.time()
S=open(HOME,encoding='utf8').read();dec=json.JSONDecoder()
def blk(name):
    i=S.index('window.'+name+'=')+len('window.'+name+'=');return dec.raw_decode(S[i:])[0]
KRN=blk('KRN');KNEW=blk('KNEW')
KANJI={}   # ch -> {'on':[...], 'kun':[stems in data order], 'rawkun':[...], 'nan':[...]}
def stems(raw):
    # same rules as baseKun() in the page: one entry per base reading, suffix-only forms left out
    L=[x.lstrip('!') for x in raw if x]
    dotted={x.replace('.','').replace('-','') for x in L if '.' in x and not x.startswith('-')}
    def run(plain):
        out=[];seen=set()
        for r in L:
            if plain and r.startswith('-'):continue
            if plain and '.' not in r and r.replace('-','') in dotted:continue
            b=re.sub(r'-','',re.sub(r'^-+','',r).split('.')[0])
            if b and b not in seen:seen.add(b);out.append(b)
        return out
    a=run(True);return a if a else run(False)
for ch,v in KRN.items():
    p=v.split('|')+['','','']
    KANJI[ch]={'on':[x for x in p[0].split(',') if x],'rawkun':[x for x in p[1].split(',') if x],'nan':[x for x in p[2].split(',') if x]}
for a in KNEW:   # extra kanji: the page uses these rows first, nanori still come from KRN
    ch=a[0];nan=KANJI.get(ch,{}).get('nan',[])
    KANJI[ch]={'on':list(a[6]),'rawkun':list(a[7]),'nan':nan}
for ch,d in KANJI.items():d['kun']=stems(d['rawkun'])
print('kanji',len(KANJI),'on',sum(len(d['on']) for d in KANJI.values()),'kun stems',sum(len(d['kun']) for d in KANJI.values()),'nanori',sum(len(d['nan']) for d in KANJI.values()))
# --- sound changes
V={'か':'が','き':'ぎ','く':'ぐ','け':'げ','こ':'ご','さ':'ざ','し':'じ','す':'ず','せ':'ぜ','そ':'ぞ','た':'だ','ち':'じぢ','つ':'ずづ','て':'で','と':'ど','は':'ばぱ','ひ':'びぴ','ふ':'ぶぷ','へ':'べぺ','ほ':'ぼぽ'}
def voiced(r):return [v+r[1:] for v in V.get(r[0],'')]
def variants(r,on):
    out={r:0}
    for v in voiced(r):out[v]=1
    if on:
        last=r[-1]
        if last in 'きくちつ' and len(r)>=2:
            s=r[:-1]+'っ';out.setdefault(s,1)
            for v in voiced(s):out.setdefault(v,2)
    return out
def table(ch):
    d=KANJI[ch];T=collections.defaultdict(list)   # chunk -> [(cost,type,label)]
    for lab in d['on']:
        for c,cost in variants(lab,True).items():T[c].append((cost,'on',lab))
    for lab in d['kun']:
        for c,cost in variants(lab,False).items():T[c].append((cost,'kun',lab))
    for raw in d['rawkun']:
        r=raw.lstrip('!');st=re.sub(r'-','',re.sub(r'^-+','',r).split('.')[0]);full=r.replace('.','').replace('-','')
        if st in d['kun'] and full!=st:
            for c,cost in variants(full,False).items():T[c].append((cost+3,'kun',st))
        elif st not in d['kun'] and st:
            # a suffix-only form (-づ.ける): it belongs to the base reading it is a variant of
            for lab in d['kun']:
                if st in variants(lab,False):T[st].append((2,'kun',lab));break
    return T
TAB={ch:table(ch) for ch in KANJI}
def hit(ch,chunk):
    c=TAB.get(ch,{}).get(chunk)
    if not c:return None
    best=min(x[0] for x in c);return [x for x in c if x[0]==best]
# --- priorities from JMdict
con=sqlite3.connect(DB);cur=con.cursor()
kj={};kn={}
for idseq,text,tags in cur.execute("select k.idseq,k.text,group_concat(p.text) from Kanji k left join KJP p on p.kid=k.ID group by k.ID"):kj.setdefault(idseq,[]).append((text,tags.split(',') if tags else []))
restr=collections.defaultdict(set)
for kid,text in cur.execute("select kid,text from KNR"):restr[kid].add(text)
for kid,idseq,text,nokanji,tags in cur.execute("select a.ID,a.idseq,a.text,a.nokanji,group_concat(p.text) from Kana a left join KNP p on p.kid=a.ID group by a.ID"):kn.setdefault(idseq,[]).append((kid,text,tags.split(',') if tags else []))
def rank_of(tags):
    best=None
    nf=[int(t[2:]) for t in tags if re.fullmatch(r'nf\d\d',t)]
    if nf:best=min(nf)*500-250
    if any(t in('news1','ichi1','spec1','gai1') for t in tags):best=min(best,10000) if best else 10000
    elif any(t in('news2','ichi2','spec2','gai2') for t in tags):best=min(best,20000) if best else 20000
    return best
PR={}   # (text,reading) -> best rank
for idseq,ks in kj.items():
    for text,kt in ks:
        rk=rank_of(kt)
        for kid,rt,rtags in kn.get(idseq,[]):
            if kid in restr and text not in restr[kid]:continue
            rr=rank_of(rtags)
            r=min(rk,rr) if (rk and rr) else ((rk or rr)*3 if (rk or rr) else 150000)
            key=(text,rt)
            if key not in PR or r<PR[key]:PR[key]=r
print('priority table',len(PR),round(time.time()-t0,1),'s')
# --- count
isk=lambda c:'\u4e00'<=c<='\u9fff' or '\u3400'<=c<='\u4dbf' or c in '\uf900\ufa6d' or '\U00020000'<=c<='\U0002ffff'
score=collections.defaultdict(lambda:collections.defaultdict(float))   # ch -> (type,label) -> sum weight
nword=collections.defaultdict(lambda:collections.defaultdict(int))
best=collections.defaultdict(lambda:collections.defaultdict(list))     # ch -> (type,label) -> [(weight,word,reading)]
other=collections.defaultdict(float);tot=collections.defaultdict(float)
JD=json.load(open(JF,encoding='utf-8-sig'))
nseg=nmiss=0
for e in JD:
    text,reading,fur=e['text'],e['reading'],e['furigana']
    rank=PR.get((text,reading),150000);w=1.0/rank
    prev=None
    for seg in fur:
        ruby=seg['ruby'];rt=seg.get('rt')
        if rt is None:prev=None;continue
        if len(ruby)==1 and isk(ruby):
            ch=ruby;prev=ch
        elif ruby=='々' and prev:ch=prev
        else:prev=None;continue
        if ch not in KANJI:continue
        nseg+=1;tot[ch]+=w
        h=hit(ch,rt)
        if not h:other[ch]+=w;nmiss+=1;continue
        for cost,typ,lab in h:
            ww=w/len(h)
            score[ch][(typ,lab)]+=ww;nword[ch][(typ,lab)]+=1
            L=best[ch][(typ,lab)];L.append((ww,text,reading))
            if len(L)>12:L.sort(reverse=True);del L[4:]
print('word segments',nseg,'unmatched',nmiss,round(time.time()-t0,1),'s')
# --- names (counted per entry)
NANORI={ch:{lab:i for i,lab in enumerate(d['nan'])} for ch,d in KANJI.items()}
ncount=collections.defaultdict(lambda:collections.defaultdict(int))
nn=0
ND=json.load(open(NF,encoding='utf-8-sig'))
for e in ND:
    prev=None
    for seg in e['furigana']:
        ruby=seg['ruby'];rt=seg.get('rt')
        if rt is None:prev=None;continue
        if len(ruby)==1 and isk(ruby):ch=ruby;prev=ch
        elif ruby=='々' and prev:ch=prev
        else:prev=None;continue
        if ch not in KANJI:continue
        nn+=1
        if rt in NANORI[ch]:ncount[ch][('nan',rt)]+=1
        else:
            # a voiced form of a nanori reading
            for lab in NANORI[ch]:
                if rt in voiced(lab):ncount[ch][('nan',lab)]+=1;break
            else:
                h=hit(ch,rt)
                if h:
                    for cost,typ,lab in h:ncount[ch][(typ,lab)]+=1/len(h)
print('name segments',nn,round(time.time()-t0,1),'s')
out={}
for ch,d in KANJI.items():
    o={'on':[[l,round(score[ch].get(('on',l),0)*1e4,3),nword[ch].get(('on',l),0),[x[1]+'('+x[2]+')' for x in sorted(best[ch].get(('on',l),[]),reverse=True)[:3]],round(ncount[ch].get(('on',l),0),1)] for l in d['on']],
       'kun':[[l,round(score[ch].get(('kun',l),0)*1e4,3),nword[ch].get(('kun',l),0),[x[1]+'('+x[2]+')' for x in sorted(best[ch].get(('kun',l),[]),reverse=True)[:3]],round(ncount[ch].get(('kun',l),0),1)] for l in d['kun']],
       'nan':[[l,ncount[ch].get(('nan',l),0)] for l in d['nan']],
       'rawkun':d['rawkun'],'other':round(other[ch]*1e4,3),'total':round(tot[ch]*1e4,3)}
    out[ch]=o
json.dump(out,open(os.path.join(A.out,'ru_raw.json'),'w',encoding='utf8'),ensure_ascii=False)
print('done',len(out),round(time.time()-t0,1),'s')
