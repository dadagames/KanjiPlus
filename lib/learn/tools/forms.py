"""Inflected forms of the words in the lessons, and numbers with counters (kana readings)."""
import re
I2U={'い':'う','き':'く','ぎ':'ぐ','し':'す','ち':'つ','に':'ぬ','び':'ぶ','み':'む','り':'る'}
I2A={'い':'わ','き':'か','ぎ':'が','し':'さ','ち':'た','に':'な','び':'ば','み':'ま','り':'ら'}
TE={'う':('って','った'),'つ':('って','った'),'る':('って','った'),'く':('いて','いた'),'ぐ':('いで','いだ'),'す':('して','した'),'ぬ':('んで','んだ'),'ぶ':('んで','んだ'),'む':('んで','んだ')}
# the form endings: (suffix of the form, note). {pol} = stem of the ます-form, {neg} = a-stem etc.
POLITE=[('ます','polite form'),('ません','polite negative: do not …'),('ました','polite past: did …'),('ませんでした','polite past negative: did not …'),('ましょう','let’s …'),('ましょうか','shall we …?')]
def verb_forms(stem,cls,irregular=None):
    """stem = the kana before ます. cls: 'v1' ichidan, 'v5' godan, 'vs' する (stem ends in し), 'vk' くる, 'v5r*' ある, 'v5u*' いく.
    returns list of (surface, note)"""
    out=[(stem+s,n) for s,n in POLITE]
    if cls=='v1':
        dic=stem+'る';neg=stem;te=stem+'て';ta=stem+'た';ren=stem
    elif cls=='vs':
        pre=stem[:-1];dic=pre+'する';neg=pre+'し';te=pre+'して';ta=pre+'した';ren=stem
        out+=[(pre+'しない','plain negative: do not …')]
        neg=pre+'し'  # しない
    elif cls=='vk':
        dic='くる';neg='こ';te='きて';ta='きた';ren='き'
    else:
        last=stem[-1];base=stem[:-1]
        u=I2U[last];a=I2A[last]
        dic=base+u;neg=base+a  # a-stem for ない
        te,ta=[base+TE[u][0],base+TE[u][1]]
        if cls=='v5u*':  # いく
            te=base+'って';ta=base+'った'
        ren=stem
    out+=[(dic,'plain form (dictionary form)')]
    if cls=='vs':
        out+=[(pre+'しなかった','plain negative past: did not …')]
    elif cls=='vk':
        out+=[('こない','plain negative: do not …'),('こなかった','plain negative past: did not …')]
    elif cls=='v1':
        out+=[(neg+'ない','plain negative: do not …'),(neg+'なかった','plain negative past: did not …')]
    else:
        if dic=='ある' or cls=='v5r*':
            out+=[('ない','plain negative: do not have …'),('なかった','plain negative past')]
        else:
            out+=[(neg+'ない','plain negative: do not …'),(neg+'なかった','plain negative past: did not …')]
    if cls=='vs' or cls=='vk': pass
    out+=[(te,'て-form (and …, please …)'),(ta,'plain past: did …'),(ren+'たい','want to …'),(ren+'たくない','do not want to …'),(ren+'たく','want to … (たく form)'),(ren+'たくなかった','did not want to …'),(ren+'たかった','wanted to …'),(ren+'たくて','want to …, and …')]
    out+=[(ta+'り','…ing and …ing (たり form)')]
    if cls=='vs': nb=pre+'し'
    elif cls=='vk': nb='こ'
    elif cls=='v1': nb=stem
    elif cls=='v5r*': nb=''
    else: nb=neg
    if nb or cls=='v5r*':
        out+=[(nb+'ないで','without …ing; please do not …'),(nb+'なくて','not …, and …'),(nb+'なければ','if you do not … (なければ)')]
    out+=[(te+'から','after …ing')]
    out+=[(ren+'に','in order to … (before いきます, きます)'),(ren+'かた','way of …ing'),(ren+'ながら','while …ing')]
    for sfx,nt in [('すぎます','too much …'),('すぎません','not too much …'),('すぎました','did … too much'),('すぎませんでした','did not … too much'),('すぎて','…ing too much, and …'),('すぎる','…ing too much'),('すぎた','did … too much'),('すぎ','too much … (stem)')]:
        out+=[(ren+sfx,nt)]
    if nb or cls=='v5r*': out+=[(nb+'なきゃ','must …, have to … (casual; short for なければ)')]
    out+=[(te[:-1]+('ちゃ' if te[-1]=='て' else 'じゃ'),'casual short form of …ては (…ちゃ いけない: must not)')]
    return out
def adj_forms(word,irregular=False):
    """い-adjective"""
    st='よ' if irregular else word[:-1]
    out=[(word,None)]
    if irregular: out=[('いい',None)]
    out+=[(st+'く','adverb form (…ly); links to the next word'),(st+'くない','negative: not …'),(st+'かった','past: was …'),(st+'かったり','was …, and was … (たり form)'),(st+'くなかった','past negative: was not …'),(st+'くて','…, and … (て-form)')]
    for sfx,nt in [('すぎます','too …'),('すぎません','not too …'),('すぎました','was too …'),('すぎて','too …, and …'),('すぎる','too …'),('すぎた','was too …')]:
        out+=[(st+sfx,nt)]
    return out
# ---- numbers --------------------------------------------------------------
D=['','いち','に','さん','よん','ご','ろく','なな','はち','きゅう']
def num(n,*,ichi_hyaku=False,ichi_sen=False):
    """reading of 1..99999 (plain, before a counter): returns the kana string."""
    if n==0: return 'ぜろ'
    s=''
    m,n2=divmod(n,10000)
    if m: s+=num(m)+'まん'
    n=n2
    t,n=divmod(n,1000)
    if t: s+={1:'せん',3:'さんぜん',8:'はっせん'}.get(t,D[t]+'せん')
    h,n=divmod(n,100)
    if h: s+={1:'ひゃく',3:'さんびゃく',6:'ろっぴゃく',8:'はっぴゃく'}.get(h,D[h]+'ひゃく')
    te,o=divmod(n,10)
    if te: s+='じゅう' if te==1 else D[te]+'じゅう'
    if o: s+=D[o]
    return s
