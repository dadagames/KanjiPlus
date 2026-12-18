# Extract every story / short-sentence from the built page: text, ruby chunks, translation
import json,re,sys
import paths
s=open(paths.INDEX,encoding='utf8').read()
L=[l for l in s.split('\n') if l.startswith('<script>window.KNEW=')][0]
dec=json.JSONDecoder()
def get(name):
    m=re.search(r'window\.'+name+r'=',L); v,j=dec.raw_decode(L,m.end()); return v
ST=get('STORIES'); RDR=get('RDR')
def text(toks): return ''.join(t[0] if isinstance(t,list) else t for t in toks)
def fnv(t):
    h=0x811c9dc5
    for ch in t:
        for u in ch.encode('utf-16-le')[0::2] if False else [ord(ch)] if ord(ch)<0x10000 else [0xd800+((ord(ch)-0x10000)>>10),0xdc00+((ord(ch)-0x10000)&0x3ff)]:
            h^=u; h=(h*16777619)&0xffffffff
    return h
def sid(t):
    h=0x811c9dc5
    for ch in t:
        c=ord(ch)
        us=[c] if c<0x10000 else [0xd800+((c-0x10000)>>10),0xdc00+((c-0x10000)&0x3ff)]
        for u in us:
            h^=u;h=(h*16777619)&0xffffffff
    return format(h,'x')
sents={}   # id -> dict(text, ruby, tr)
order=[]
for e in ST:
    for t in e[1]: pass
    for p in e[4]:
        for s_ in p:
            tx=text(s_[0]);i=sid(tx)
            if i in sents and sents[i]['text']!=tx: raise SystemExit('collision '+tx)
            sents.setdefault(i,{'text':tx,'toks':s_[0],'tr':s_[1]})
for e in RDR:
    for s_ in e[2]:
        tx=text(s_[0]);i=sid(tx)
        if i in sents and sents[i]['text']!=tx: raise SystemExit('collision '+tx)
        sents.setdefault(i,{'text':tx,'toks':s_[0],'tr':s_[1]})
# titles too (ruby toks)
titles={}
for e in ST:
    tx=text(e[1]);titles[sid(tx)]={'text':tx,'toks':e[1],'tr':e[2]}
json.dump({'sents':sents,'titles':titles},open('sents.json','w',encoding='utf8'),ensure_ascii=False)
print(len(sents),'unique sentences',len(titles),'titles')
