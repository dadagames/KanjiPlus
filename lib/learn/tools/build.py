"""The word list of the lessons: word steps, story lists and dialogue notes, the hand-written words (gloss_words.json), verb and adjective forms and numbers."""
import json,re,collections,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from forms import *
from extract import chapters,lines
GROUP=re.compile(r'\{([^{}|]+)\|([^{}|]+)\}')
def kata2hira(s): return ''.join(chr(ord(c)-0x60) if '\u30a1'<=c<='\u30f6' else c for c in s)
def plain(s): return GROUP.sub(lambda m:m.group(1),s)
def kana(s): return GROUP.sub(lambda m:m.group(1) if m.group(2)[0]=='~' else m.group(2),s)
def key(s): return kata2hira(kana(s)).replace('**','').replace(' ','').replace('\u3000','')
MAN=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/gloss_words.json',encoding='utf-8'))
# words that are phrases or notes, not units of a sentence
DROP_KEYS={'けんさんは？','わたしのともだちも','はい、どうぞ','いつがいいですか','どちらがすきですか','なんようびでしょう','「」','めい「…」','もち'}
# a short meaning for list entries whose text is an explanation
OV={'ありがとうございました':('thank you (for what has happened)',''),'いただきます':('I gratefully receive (said before eating)',''),'おじゃまします':('excuse me for coming in','Said when you enter somebody’s home.'),
 'おはよう':('good morning (friends)','Say おはようございます to a teacher or a stranger.'),'どうぞ':('please (go ahead, here you are)',''),'おみくじ':('a fortune slip','Drawn at a shrine or a temple.'),
 'おやすみ':('good night (short for おやすみなさい)',''),'がんじす':('Ganges (name of a curry restaurant)',''),'ねんがじょう':('a New Year’s card',''),'はま':('beach; name of a sushi restaurant',''),'ひまわり':('sunflower; name of a ramen restaurant',''),
 'さんにんで':('the three of us (together)',''),'みっかで':('for three days (in all)',''),'みん':('Min (a Korean student)',''),'やまだせんせい':('Yamada-sensei (a teacher)',''),'そうですか':('I see; is that so?','Said when you take in new information.'),
 'いらっしゃいませ':('welcome (shop staff say it)',''),'はい、どうぞ':('here you are',''),'いいですね':('that sounds nice',''),'わかりました':('understood, I see',''),'よかったですね':('that is good to hear',''),
 'いらっしゃい':('welcome (the host says it to a guest)',''),'おなじ':('the same',''),'あっ':('oh! (surprise)',''),'おつり':('change (money you get back)',''),'おべんとう':('lunch box',''),'おまわりさん':('police officer',''),'わあ':('wow!',''),
 'どういたしまして':('you’re welcome',''),'みなさん':('everyone (polite)',''),'くらす':('class','')}
ICHIDAN_I={'みます','あびます','かります','おります','います','できます','たります'}
PHRASE_MASU={'ありがとうございます','おはようございます','おめでとうございます','いただきます','いってきます','おじゃまします'}
def verb_class(k,ch,en):
    if k in PHRASE_MASU: return None
    if k=='します' or k.endswith('します') and k not in ('かします','おします','だします','けします','はなします','かえします','なくします','さします','なおします','おもいだします'): return 'vs'
    if k=='きます' and ch==3: return 'vk'
    if k=='きます': return 'v1'
    if k=='おきます': return 'v1' if ch==3 else 'v5'
    if k=='いきます': return 'v5u*'
    if k in ICHIDAN_I: return 'v1'
    st=k[:-2]
    if st and st[-1] in 'えけげせぜてでねへべぺめれ': return 'v1'
    return 'v5'
FUNC=set('はがをにへでともかねよやのなだ')|{'から','まで','より','だけ','しか','ずつ','ぐらい','くらい','ごろ','など','ので','けど','けれど','けれども','です','でした','でしょう','だろう','だった','じゃ','では','じゃありません','ではありません','じゃありませんでした','ではありませんでした','じゃない','ではない','じゃなかった','ではなかった','ちゃ','なきゃ','お','ご','たち','さん'}
PAT={'んです','んだ'}
class Lex:
    def __init__(s):
        s.d=collections.defaultdict(list)   # key -> senses
    def add(s,k,m,n='',c=1,sp='',src=''):
        k=kata2hira(k)
        if src in('form','num') and any(x['src'] in('word','extra','man','name') for x in s.d.get(k,[])): return
        for x in s.d[k]:
            if x['m']==m and x['n']==n: x['c']=min(x['c'],c);return
        s.d[k].append(dict(m=m,n=n,c=c,s=sp,src=src))
def short(en):
    return en
def build():
    L=Lex();baseverbs=[];baseadj=[]
    seen=set()
    for n,c in chapters():
        for p in c['parts']:
            ws=[]
            if p['type']=='vocab': ws=[(w['jp'],w['en'],'word') for w in p['items'] if 'jp' in w]
            elif p['type']=='reading': ws=[(w['jp'],w['en'],'extra') for w in p.get('extra',[])]
            elif p['type']=='dialogue': ws=[(w['jp'],w['en'],'note') for w in p.get('notes',[]) or []]
            for jp,en,src in ws:
                if ' ' in jp.strip() : continue
                j=jp.lstrip('〜');k=key(j)
                if k in DROP_KEYS: continue
                sp=plain(j) if plain(j)!=kana(j) else ''
                m,note=OV.get(k,(en,''))
                if src!='word' and k in L.d and any(x['src']=='word' for x in L.d[k]) : continue
                L.add(k,m,note,n,sp,src)
                if src=='word' or src=='extra':
                    if k.endswith('ます') and k not in PHRASE_MASU and not k in('いただきます','おじゃまします'):
                        baseverbs.append((k,m,n,sp))
    # extra verbs from the hand list
    for k,cls,m,ch in MAN['verbs']: L.add(k,m,'',ch,'','man');baseverbs.append((k,m,ch,'',cls))
    # adjectives
    adjI=set(MAN['adj']['i']);
    # hand words (only where the lists have none)
    for w in MAN['words']:
        k=kata2hira(w[0])
        plus=len(w)>5 and w[5]=='+'
        if not plus and k in L.d and any(x['src'] in('word','extra') for x in L.d[k]): continue
        L.add(k,w[1],w[2] if len(w)>2 else '',w[3] if len(w)>3 else 1,w[4] if len(w)>4 else '','man')
    for k,m in MAN['names']:
        L.add(k,m,'',1,'','name')
    return L,baseverbs,adjI
def expand(L,baseverbs,adjI):
    for bv in baseverbs:
        k,m,ch,sp=bv[:4]
        cls=bv[4] if len(bv)>4 else verb_class(k,ch,m)
        if cls is None: continue
        stem=k[:-2]
        for surf,note in verb_forms(stem,cls)[0:]:
            if surf==k: continue
            L.add(surf,m,note,ch,'','form')
    # adjectives
    done=set()
    for k,v in list(L.d.items()):
        if k in adjI:
            for x in list(v):
                if x['src'] not in('word','extra','man'): continue
                for surf,note in adj_forms(k)[1:]:
                    L.add(surf,x['m'],note or '',x['c'],'','form')
    for k in MAN['adj']['irregular']:
        for x in list(L.d.get(k,[])):
            for surf,note in adj_forms(k,True)[1:]: L.add(surf,x['m'],note or '',x['c'],'','form')
    return L
def numbers(L):
    import counters
    def add(r,m,n):
        k=kata2hira(r)
        if k in L.d and any(x['src'] in('word','extra') for x in L.d[k]): return
        L.add(k,m,n,1,'','num')
    counters.gen(add);counters.gen_nan(add);counters.gen_han(add)
def classes(L):
    W={}
    for k,v in L.d.items():
        if k in FUNC: W[k]=5
        elif k in PAT: W[k]=8
        elif all(x['src']=='note' for x in v) and len(k)>4: W[k]=16
    return W
def konly(L):
    """keys whose every sense needs one of its kanji spellings (the weekday kanji: 月 げつ …)"""
    return {k:sorted({x['s'] for x in v}) for k,v in L.d.items() if all(x['s'] and x['src']=='man' and len(x['s'])==1 and '(the kanji' in x['m'] for x in v)}
def finish():
    L,bv,adjI=build();expand(L,bv,adjI);numbers(L);return L
if __name__=='__main__':
    L=finish();print('keys',len(L.d),'senses',sum(len(v) for v in L.d.values()))
