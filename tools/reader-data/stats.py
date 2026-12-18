import paths
import pickle,json,collections,sys,time
import analyze as A
M=pickle.load(open('morph.pkl','rb'));D=json.load(open('sents.json',encoding='utf8'))
items=[(k,v) for k,v in D['sents'].items()]+[('T'+k,v) for k,v in D['titles'].items()]
t0=time.time()
empty=collections.Counter();ents=collections.Counter();roles=collections.Counter();notes=collections.Counter()
ex_empty={}
R={}
for k,v in items:
    ms=[dict(m) for m in M[k]]
    U,ch=A.analyze_sentence(v['text'],v['toks'],ms,v['tr'])
    R[k]=(U,ch)
    for u in U:
        if u.kind=='punct':continue
        e=u.ent
        if e is not None and not e[2] and u.kind not in('p','cop','x'):
            empty[u.text]+=1;ex_empty.setdefault(u.text,v['text'])
        if e is not None and u.kind not in('p','cop','x','punct'):ents[(e[0],e[1],e[2][:60],e[3])]+=1
        if u.kind=='p' and u.note:roles[u.note]+=1
        if u.note:notes[u.note]+=1
print('time',round(time.time()-t0,1),'sentences',len(items))
print('empty gloss total',sum(empty.values()),'distinct',len(empty))
for w,c in empty.most_common(60):print(' ',w,c,ex_empty[w][:40])
print('NOTES',len(A.NOTES))
print('distinct entries',len(ents))
print(sorted(roles.items(),key=lambda x:-x[1]))
