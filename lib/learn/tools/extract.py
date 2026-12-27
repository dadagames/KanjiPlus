"""Every Japanese text line of the lessons that carries word help, with where it comes from."""
import json,re,collections,os
L=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+os.sep
def chapters():
    for n in range(1,11): yield n,json.load(open(L+'ch%d.json'%n,encoding='utf-8'))
def block_lines(n,pid,blocks):
    """the lines of the example, scene and sign blocks (narration lines have no jp and are skipped)"""
    for b in blocks or []:
        k=b.get('k')
        if k=='ex': yield n,pid,'ex',b['jp'],b.get('en')
        elif k in('scene','chat'):
            for l in b.get('lines',[]):
                if l.get('jp'): yield n,pid,k,l['jp'],l.get('en')
        elif k=='sign':
            for r in b['jp'].split('\n'): yield n,pid,'sign',r,b.get('en')
def lines():
    """yield (chapter, part id, kind, jp, en or None)"""
    for n,c in chapters():
        for p in c['parts']:
            t=p['type'];pid=p['id']
            if t=='vocab':
                for l in (p.get('scene') or {}).get('lines',[]):
                    if l.get('jp'): yield n,pid,'scene',l['jp'],l.get('en')
                for w in p.get('items',[]):
                    if w.get('ex'): yield n,pid,'wordex',w['ex']['jp'],w['ex'].get('en')
                    yield from block_lines(n,pid,w.get('blocks'))
            elif t=='dialogue':
                for l in p.get('lines',[]):
                    if l.get('jp'): yield n,pid,'dialogue',l['jp'],l.get('en')
                for w in p.get('notes',[]) or []: yield n,pid,'note',w['jp'],w.get('en')
            elif t=='reading':
                for pi,para in enumerate(p.get('paras',[])):
                    for s in para['s']: yield n,pid,'story',s['jp'],s.get('en')
            elif t in ('grammar','kana','kanji'):
                yield from block_lines(n,pid,p.get('blocks'))
if __name__=='__main__':
    cnt=collections.Counter();per=collections.Counter()
    for n,pid,k,jp,en in lines(): cnt[k]+=1;per[n]+=1
    print(dict(cnt));print(dict(per))
    uniq={jp for _,_,_,jp,_ in lines()}
    print('lines',sum(cnt.values()),'unique',len(uniq))
    # raw samples with their spacing
    import random;random.seed(3)
    allv=[x for x in lines()]
    for x in random.sample(allv,14): print(x[0],x[1],x[2],'|',x[3],'|',x[4])
