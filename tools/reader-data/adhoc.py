import paths
import sys,json,fugashi
import analyze as A
tagger=fugashi.Tagger()
def feat(w):
    f=w.feature
    return dict(s=w.surface,lemma=f.lemma,orth=f.orth,orthBase=f.orthBase,lForm=f.lForm,kana=f.kana,pron=f.pron,
                p1=f.pos1,p2=f.pos2,p3=f.pos3,p4=f.pos4,ct=f.cType,cf=f.cForm,goshu=f.goshu)
def run(text,tr='',verbose=False):
    ms=[feat(w) for w in tagger(text)]
    U,ch=A.analyze_sentence(text,[text],ms,tr)
    print('■',text,'|',tr)
    parts=[]
    for i,u in enumerate(U):
        if u.kind=='punct':parts.append(u.text);continue
        n=A.NOTES.get(u.note) if u.note else None
        e=u.ent
        tags=[]
        if n and (u.kind in('p','cop','x') or n['cat']=='pred'):tags.append(n['short'][:34])
        if e and u.kind not in('p','cop','x'):tags.append((e[2].split(';')[0])[:26])
        s=u.text+('{'+' | '.join(tags)+'}' if tags else '')
        if u.hl:s+=f'<hl{u.hl}>'
        parts.append(s)
    print('   '+' '.join(parts))
    pats=[(p[0],''.join(U[x].text for x in range(p[1],p[2]))) for u in U for p in (u.pats or [])]
    if pats:print('   PATS',pats)
    print('   CHUNKS',[(''.join(U[x].text for x in range(a,b)),l) for a,b,l in ch])
if __name__=='__main__':
    for t in sys.argv[1:]:
        run(t)
