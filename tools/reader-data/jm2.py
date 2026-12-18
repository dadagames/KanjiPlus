# JMdict lookup with scoring; entries returned as plain dicts (w=display, r=reading, g=gloss, p=pos code)
import sqlite3,re,functools
import os,paths
if not os.path.exists(paths.JAMDICT):
    raise SystemExit('Dictionary file not found: '+paths.JAMDICT+'\nRun  python3 tools/reader-data/get_dictionary.py  first (see README.md).')
con=sqlite3.connect(paths.JAMDICT);cur=con.cursor()
def k2h(t): return ''.join(chr(ord(c)-0x60) if '\u30a1'<=c<='\u30f6' else c for c in t)
KANJI_RE=re.compile(r'[\u4e00-\u9fff\u3400-\u4dbf々〆ヶ]')
@functools.lru_cache(None)
def raw(idseq):
    ks=[]
    for kid,text in cur.execute("select ID,text from Kanji where idseq=? order by ID",(idseq,)).fetchall():
        ks.append((text,[r[0] for r in cur.execute("select text from KJP where kid=?",(kid,))],[r[0] for r in cur.execute("select text from KJI where kid=?",(kid,))]))
    ns=[]
    for kid,text,nk in cur.execute("select ID,text,nokanji from Kana where idseq=? order by ID",(idseq,)).fetchall():
        ns.append((text,[r[0] for r in cur.execute("select text from KNP where kid=?",(kid,))],[r[0] for r in cur.execute("select text from KNR where kid=?",(kid,))],[r[0] for r in cur.execute("select text from KNI where kid=?",(kid,))]))
    ss=[];lastpos=[]
    for sid, in cur.execute("select ID from Sense where idseq=? order by ID",(idseq,)).fetchall():
        pos=[r[0] for r in cur.execute("select text from pos where sid=?",(sid,))]
        if pos: lastpos=pos
        misc=[r[0] for r in cur.execute("select text from misc where sid=?",(sid,))]
        gl=[r[0] for r in cur.execute("select text from SenseGloss where sid=? and (lang='eng' or lang is null or lang='') order by rowid",(sid,))]
        sk=[r[0] for r in cur.execute("select text from stagk where sid=?",(sid,))]
        sr=[r[0] for r in cur.execute("select text from stagr where sid=?",(sid,))]
        ss.append(dict(pos=list(lastpos),misc=misc,gloss=gl,stagk=sk,stagr=sr))
    return dict(id=idseq,kanji=ks,kana=ns,senses=ss)
@functools.lru_cache(None)
def by_text(text):
    a=[r[0] for r in cur.execute("select idseq from Kanji where text=?",(text,))]
    b=[r[0] for r in cur.execute("select idseq from Kana where text=?",(text,))]
    return tuple(dict.fromkeys(a+b))
def pri_score(pri):
    s=0
    for p in pri:
        if p in('ichi1','news1','spec1','gai1'):s+=3
        elif p in('ichi2','news2','spec2','gai2'):s+=1
        m=re.match(r'nf(\d+)',p)
        if m:s+=max(0,4-int(m.group(1))//6)
    return s
POSMAP={ # UniDic p1 -> predicate on joined jm pos string
 '接尾辞':lambda p:'suffix' in p or 'counter' in p,
 '接頭辞':lambda p:'prefix' in p,
 '名詞サ変':lambda p:'takes the aux. verb suru' in p,
 '動詞':lambda p:any(x in p for x in('verb','Godan','Ichidan','Kuru')) and 'noun' not in p.split('|')[0][:5],
 '形容詞':lambda p:'adjective (keiyoushi)' in p,
 '形状詞':lambda p:'adjectival nouns' in p or "'taru'" in p,
 '副詞':lambda p:'adverb' in p,
 '連体詞':lambda p:'pre-noun' in p,
 '接続詞':lambda p:'conjunction' in p,
 '感動詞':lambda p:'interjection' in p,
 '代名詞':lambda p:'pronoun' in p,
 '名詞':lambda p:('noun' in p or 'numeric' in p or 'pronoun' in p or 'counter' in p or 'suffix' in p or 'prefix' in p),
 '接尾辞':lambda p:'suffix' in p or 'counter' in p or 'noun' in p,
 '接頭辞':lambda p:'prefix' in p,
}
HINTMAP={'副詞':'adv','名詞':None,'代名詞':'pn','形状詞':'na','連体詞':'pa','接続詞':'cj','感動詞':'in'}
def poscode(senses,hint=None):
    c=poscode0(senses)
    if hint and senses:
        allp=' | '.join(p for p in senses[0]['pos'])
        if hint=='副詞' and "adverb taking the 'to' particle" in allp:return 'advto'
        if hint=='副詞' and 'adverb' in allp:return 'adv'
        if hint=='代名詞' and 'pronoun' in allp:return 'pn'
        if hint=='名詞':
            if 'noun or participle which takes the aux. verb suru' in allp:return 'ns'
            if 'pronoun' in allp and 'noun (common)' not in allp and 'adverb' in allp:return 'pn'
            if 'noun (common)' in allp:return 'n'
        if hint=='形状詞' and 'adjectival nouns' in allp:return 'na'
        if hint=='連体詞' and 'pre-noun' in allp:return 'pa'
    return c
def poscode0(senses):
    ps=' | '.join(' | '.join(s['pos']) for s in senses[:1]) if senses else ''
    allp=' | '.join(p for s in senses for p in s['pos'])
    tr='t' if 'transitive verb' in ps and 'intransitive' not in ps else ('i' if 'intransitive verb' in ps and 'transitive verb' not in ps.replace('intransitive','') else '')
    if "Ichidan" in ps: return 'v1'+tr
    if "Godan" in ps: return 'v5'+tr
    if 'Kuru' in ps: return 'vk'
    if 'suru verb' in ps: return 'vs'
    if 'adjective (keiyoushi)' in ps: return 'a'
    if 'adjectival nouns' in ps: return 'na'
    if "adverb taking the 'to' particle" in ps: return 'advto'
    if 'adverb (fukushi)' in ps: return 'adv'
    if 'pronoun' in ps: return 'pn'
    if 'conjunction' in ps: return 'cj'
    if 'interjection' in ps: return 'in'
    if 'counter' in ps: return 'ct'
    if 'numeric' in ps: return 'nu'
    if 'pre-noun' in ps: return 'pa'
    if 'prefix' in ps: return 'pf'
    if 'suffix' in ps: return 'sf'
    if 'noun or participle which takes the aux. verb suru' in ps or 'noun or participle which takes the aux. verb suru' in allp: return 'ns'
    if 'noun' in ps: return 'n'
    if 'expressions' in ps: return 'x'
    if 'particle' in ps: return 'p'
    if 'auxiliary' in ps or 'copula' in ps: return 'ax'
    return 'n'
BADMISC=('obsolete term','archaism','rare','obscure term','poetical term','historical term','dated term')
def score(e,texts,reading,p1):
    s=0;ks=[k[0] for k in e['kanji']];ns=[k[0] for k in e['kana']]
    for i,t in enumerate(texts):
        if t in ks:s+=10-2*i
        if t in ns:s+=4-i
    if reading and reading in ns:s+=5
    elif reading and ns and reading not in ns: s-=5
    ps=' | '.join(p for s_ in e['senses'][:2] for p in s_['pos'])
    f=POSMAP.get(p1)
    if f:
        s+=5 if f(ps) else -4
    # priority of matched forms
    pr=0
    for k in e['kanji']:
        if k[0] in texts: pr=max(pr,pri_score(k[1]))
    for k in e['kana']:
        if k[0]==reading or k[0] in texts: pr=max(pr,pri_score(k[1]))
    s+=min(pr,4)
    m0=e['senses'][0]['misc'] if e['senses'] else []
    if any(x in BADMISC for x in m0): s-=3
    if len(e['senses'])>=3:s+=0.5
    return s
def pick(texts,reading,p1):
    ids=[]
    for t in texts:
        for i in by_text(t):
            if i not in ids:ids.append(i)
    if reading:
        for i in by_text(reading):
            if i not in ids:ids.append(i)
    if not ids:return None
    best=max(ids,key=lambda i:score(raw(i),texts,reading,p1))
    return best
def glosses(e,p1=None,maxn=3):
    f=POSMAP.get(p1)
    out=[]
    senses=e['senses']
    cand=[s for s in senses if not f or f(' | '.join(s['pos']))] or senses
    for si,s in enumerate(cand[:4]):
        gs=[g for g in s['gloss'] if g]
        gs=[g for g in gs if len(g)<=48] or gs[:1]
        if si==0:take=gs[:3]
        else:take=gs[:1]
        tot=sum(len(x) for x in out)
        if si>0 and (tot>=26 or len(out)>=3):break
        for g in take:
            if g not in out: out.append(g)
        if sum(len(x) for x in out)>=50: break
    return out[:4]
if __name__=='__main__':
    for t,r,p in [(['食べる'],'たべる','動詞'),(['見詰める','見つめる'],'みつめる','動詞'),(['居る'],'いる','動詞'),(['私'],'わたし','代名詞'),(['其の'],'その','連体詞'),(['有る'],'ある','動詞'),(['成る'],'なる','動詞'),(['上司'],'じょうし','名詞'),(['御輿','神輿'],'みこし','名詞')]:
        i=pick(t,r,p);e=raw(i) if i else None
        print(t,i,poscode(e['senses']) if e else None,glosses(e,p) if e else None)
