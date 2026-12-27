"""Builds lib/learn/gloss.json, the word list behind the word help of the lessons (tap or hover over a word).

    python3 lib/learn/tools/build_gloss.py             writes lib/learn/gloss.json
    python3 lib/learn/tools/build_gloss.py out.json    writes another file

What goes in: the words of the word steps, the story word lists and the dialogue notes of ch1.json to ch10.json, the
words, particles, names and counters of gloss_words.json, and the verb forms, adjective forms and numbers that
forms.py and counters.py make. Every Japanese line of the lessons is split into words (seg.py, the same rules as the
page) and a word that no line uses is left out. The script stops with a list when a line holds something that no word
explains: add the word to the word list of a step, or to gloss_words.json, and run it again.

Format: {"v":1,"e":{key:[sense,…]},"w":{key:cost},"k":{key:[kanji spellings]}}. The key is the hiragana reading.
A sense is [meaning, note, first chapter, kanji spelling] with the end left off when it is the default (no note,
chapter 1, no spelling). w holds the cost of a word for the splitter (default 10); k lists the keys that only count
when the text shows one of these kanji (the weekdays). Raise LJ_V in index.html when this file changes.
"""
import json,sys,os,re,collections
from build import *
from seg import *

HERE=os.path.dirname(os.path.abspath(__file__))
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,'..','gloss.json')
L=finish();keys=set(L.d);W=classes(L);KO=konly(L)

used=collections.Counter();unknown=collections.Counter();lines_n=0
for n,pid,kind,jp,en in lines():
    lines_n+=1
    for r in runs(atoms(jp)):
        for t,k in tokens_of(r,best_parse(r,keys,W,KO)):
            if k: used[t]+=1
            else: unknown[t]+=1
if unknown:
    print('not explained by any word (%d):'%len(unknown),' '.join(sorted(unknown)))
    sys.exit(1)

def first(m): return re.split(r'[;,]',m)[0].strip().lower()
def senses(k):
    v=L.d[k];fn=W.get(k)==5
    v=sorted(v,key=lambda x:(0 if fn and x['src']=='man' else 1,x['c']))   # a particle's own meaning comes first, then by chapter
    out=[];seen=set()
    for x in v:
        f=first(x['m'])
        if f in seen: continue
        seen.add(f);out.append(x)
    res=[]
    for x in out:
        a=[x['m'],x['n'],x['c'],x['s']]
        while a and a[-1] in('',1,None): a.pop()
        res.append(a)
    return res

E={k:senses(k) for k in sorted(used)}
doc={'v':1,'e':E}
w={k:W[k] for k in E if k in W}
if w: doc['w']=w
ko={k:KO[k] for k in E if k in KO}
if ko: doc['k']=ko
s=json.dumps(doc,ensure_ascii=False,separators=(',',':'))
with open(OUT,'w',encoding='utf-8') as f: f.write(s)
print('%d lines, %d words, %d senses, %.0f KB -> %s'%(lines_n,len(E),sum(len(v) for v in E.values()),len(s.encode())/1024,os.path.relpath(OUT)))
