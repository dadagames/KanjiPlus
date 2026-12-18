import paths
import pickle,json,random,sys
import analyze as A
M=pickle.load(open('morph.pkl','rb'));D=json.load(open('sents.json',encoding='utf8'))
def show(k,verbose=True):
    v=D['sents'][k];ms=[dict(m) for m in M[k]]
    U,ch=A.analyze_sentence(v['text'],v['toks'],ms,v['tr'])
    print('■',v['text'],'|',v['tr'])
    out=[]
    for i,u in enumerate(U):
        if u.kind=='punct':continue
        e=u.ent;n=A.NOTES.get(u.note) if u.note else None
        s=f"{i}:{u.text}"
        if e: s+=f" «{e[0]}|{e[1]}|{e[2][:40]}|{e[3]}»"
        if n: s+=f" ⟨{n['short'][:38]}⟩"
        if u.hl: s+=f" hl={u.hl}"
        out.append(s)
    if verbose:print('   '+'\n   '.join(out))
    else:
        parts=[]
        for i,u in enumerate(U):
            if u.kind=='punct':continue
            n=A.NOTES.get(u.note) if u.note else None
            e=u.ent
            s=u.text
            tags=[]
            if n and (u.kind in('p','cop','x') or n['cat']=='pred'):tags.append(n['short'][:30])
            if e and u.kind not in('p','cop','x'):tags.append((e[2].split(';')[0])[:22])
            parts.append(s+('{'+' | '.join(tags)+'}' if tags else ''))
        print('   '+'  '.join(parts))
    pats=[(p[0],p[1],p[2]) for u in U for p in (u.pats or [])]
    if pats:print('   PATS',[(k,''.join(U[x].text for x in range(a,b))) for k,a,b in pats])
    print('   CHUNKS',[(''.join(U[x].text for x in range(a,b)),l) for a,b,l in ch])
if __name__=='__main__':
    random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1)
    ks=[k for k in D['sents']]
    for k in random.sample(ks,int(sys.argv[2]) if len(sys.argv)>2 else 6):show(k,verbose=(len(sys.argv)<=3))
