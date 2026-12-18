import paths
import json,fugashi,collections,pickle
D=json.load(open('sents.json',encoding='utf8'))
tagger=fugashi.Tagger()
out={};bad=0
def feat(w):
    f=w.feature
    return dict(s=w.surface,lemma=f.lemma,orth=f.orth,orthBase=f.orthBase,lForm=f.lForm,kana=f.kana,pron=f.pron,
                p1=f.pos1,p2=f.pos2,p3=f.pos3,p4=f.pos4,ct=f.cType,cf=f.cForm,goshu=f.goshu)
allitems={**D['sents'],**{('T'+k):v for k,v in D['titles'].items()}}
for k,v in allitems.items():
    ms=[feat(w) for w in tagger(v['text'])]
    if ''.join(m['s'] for m in ms)!=v['text']:
        bad+=1;print('MISALIGN',v['text'],[m['s'] for m in ms][:8])
    out[k]=ms
pickle.dump(out,open('morph.pkl','wb'))
print(len(out),'tokenized; misaligned',bad)
c=collections.Counter()
for ms in out.values():
    for m in ms: c[(m['p1'],m['p2'])]+=1
for k,n in c.most_common(40): print(n,k)
print(sum(len(v) for v in out.values()),'morphemes')
