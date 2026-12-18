import pickle,json,re,collections
import jm2
from jm2 import k2h,by_text,raw,pick,glosses,poscode
import texts as T

def u16(s): return len(s.encode('utf-16-le'))//2
PUNCT1=('補助記号','記号','空白')
isPunct=lambda m:m['p1'] in PUNCT1
isPart=lambda m:m['p1']=='助詞'
isAux=lambda m:m['p1']=='助動詞'
isVerb=lambda m:m['p1']=='動詞'
isAdj=lambda m:m['p1']=='形容詞'
isNa=lambda m:m['p1']=='形状詞'
isNoun=lambda m:m['p1'] in('名詞','代名詞')
isSuf=lambda m:m['p1']=='接尾辞'
isPre=lambda m:m['p1']=='接頭辞'
CHAIN_AUX={'ます','ない','ぬ','ず','た','たい','たがる','れる','られる','せる','させる','う','よう','まい','べし','てる','ちゃう','ちまう','じゃう'}
KANJI=re.compile(r'[\u3400-\u9fff々〆ヶ]')

class Unit:
    __slots__=('ms','kind','a','b','text','ent','note','pats','aux','hl','head','meta')
    def __init__(s,ms,kind): s.ms=ms;s.kind=kind;s.ent=None;s.note=None;s.aux=False;s.hl=0;s.head=None;s.meta={};s.pats=None

# ---------- grouping ----------
def take_chain(ms,i):
    """ms[i] is a verb/adjective/aux head. Absorb inflectional auxiliaries. returns end index (exclusive)."""
    j=i+1;n=len(ms)
    while j<n:
        t=ms[j];prev=ms[j-1];L=t['lemma'].split('-')[0]
        if isAux(t) and L in CHAIN_AUX: j+=1;continue
        if isAux(t) and L=='です' and prev['lemma']in('ず','ぬ') and prev['p1']=='助動詞': j+=1;continue   # ませんでした
        if isPart(t) and t['p2']=='接続助詞' and L in('て','で') and prev['cf'].startswith('連用'): j+=1;break
        if isPart(t) and L=='ば' and prev['cf'].startswith('仮定'): j+=1;break
        if isAdj(t) and t['p2']=='非自立可能' and L in('無い','ない') and prev['cf'].startswith('連用') and (isAdj(prev) or (isAux(prev) and prev['lemma']=='たい')): j+=1;continue
        if isSuf(t) and t['p2'] in('動詞的','形容詞的') and (prev['cf'].startswith('連用') or prev['cf'].startswith('語幹') or prev['cf']=='*' ): j+=1;continue
        break
    return j
def take_copula(ms,i):
    j=i+1;n=len(ms)
    while j<n and isAux(ms[j]) and ms[j]['lemma'] in('た','う'): j+=1
    return j
def take_suffixes(ms,j):
    while j<len(ms) and isSuf(ms[j]) and ms[j]['p2'] in('名詞的','形状詞的'): j+=1
    return j
def text_of(ms,i,j): return ''.join(m['s'] for m in ms[i:j])
def is_verb_entry(text):
    for i in by_text(text):
        e=raw(i)
        if e['senses'] and any('verb' in p or 'Godan' in p or 'Ichidan' in p or 'Kuru' in p for p in e['senses'][0]['pos']):return True
    return False
def is_noun_entry(text):
    for i in by_text(text):
        e=raw(i)
        if e['senses'] and any(p.startswith('noun') for p in e['senses'][0]['pos']):return True
    return False
def is_vs(text):
    for i in by_text(text):
        e=raw(i)
        if any('takes the aux. verb suru' in p for s in e['senses'] for p in s['pos']):return True
    return False
def build_units(ms):
    U=[];i=0;n=len(ms)
    while i<n:
        m=ms[i]
        if isPunct(m): U.append(Unit([i],'punct'));i+=1;continue
        j=i
        while j<n and isPre(ms[j]): j+=1
        if j>=n or isPunct(ms[j]) :  # dangling prefix
            U.append(Unit(list(range(i,max(j,i+1))),'n'));i=max(j,i+1);continue
        h=ms[j]
        if isNoun(h) and h['p2']=='数詞' and j==i:
            # numerals and their counter stay together: 九十一歳, 十年ぶり
            k=j+1
            while k<n and ms[k]['p2']=='数詞':k+=1
            if k<n and ((ms[k]['p1']=='接尾辞' and ms[k]['p2'] in('名詞的',) and ms[k]['p3'].startswith('助数詞')) or (ms[k]['p1']=='名詞' and ms[k]['p3'].startswith('助数詞'))):
                k+=1
                if k<n and ms[k]['p1']=='接尾辞' and ms[k]['lemma'].split('-')[0] in('振り','間','目'):k+=1
                U.append(Unit(list(range(i,k)),'n'));i=k;continue
        if isNoun(h):
            k=take_suffixes(ms,j+1)
            if h['p1']=='名詞':
                best=k;kk=k
                while kk<n and ms[kk]['p1']=='名詞' and ms[kk]['p2']!='助動詞語幹' and (kk-i)<5:
                    k2=take_suffixes(ms,kk+1)
                    if by_text(text_of(ms,i,k2)): best=k2
                    kk=k2
                k=best
            lastn=ms[k-1]
            if k<n and isVerb(ms[k]) and ms[k]['lemma'].split('-')[0]=='為る' and lastn['p1']=='名詞' and lastn['p2']=='普通名詞' and (lastn['p3']=='サ変可能' or is_vs(text_of(ms,i,k))) and h['p2']!='助動詞語幹':
                kk=take_chain(ms,k);u_=Unit(list(range(i,kk)),'v');u_.meta['suru']=k-i;U.append(u_);i=kk;continue
            U.append(Unit(list(range(i,k)),'n'));i=k;continue
        if isVerb(h) and j>i and h['cf'].startswith('連用') and take_chain(ms,j)==j+1 and (j+1>=n or (ms[j+1]['p1'] in('助動詞','助詞') and ms[j+1]['lemma'].split('-')[0] in('です','だ','の','が','は','を','に','も','へ','と','や','で'))) and is_noun_entry(text_of(ms,i,j+1)):
            U.append(Unit(list(range(i,j+1)),'n'));i=j+1;continue
        if isVerb(h) and j>i and ms[j]['cf'].startswith('連用') and j+1<n and isVerb(ms[j+1]) and ms[j+1]['lemma'].split('-')[0]=='為る' and is_vs(text_of(ms,i,j+1)):
            kk=take_chain(ms,j+1);u_=Unit(list(range(i,kk)),'v');u_.meta['suru']=j+1-i;U.append(u_);i=kk;continue
        if isVerb(h):
            k=take_chain(ms,j);cn=0
            if k==j+1 and j==i and k<n and ms[j]['cf'].startswith('連用') and isVerb(ms[k]) and is_verb_entry(ms[j]['s']+ms[k]['lemma'].split('-')[0]):
                k=take_chain(ms,k);cn=1
            u_=Unit(list(range(i,k)),'v')
            if cn:u_.meta['cn']=cn
            U.append(u_);i=k;continue
        if isAdj(h):
            k=take_chain(ms,j);U.append(Unit(list(range(i,k)),'a'));i=k;continue
        if isNa(h):
            k=take_suffixes(ms,j+1);U.append(Unit(list(range(i,k)),'na'));i=k;continue
        if isAux(h):
            L=h['lemma']
            if L in('だ','です'): k=take_copula(ms,j);U.append(Unit(list(range(i,k)),'cop'))
            else: k=take_chain(ms,j);U.append(Unit(list(range(i,k)),'x'))
            i=k;continue
        if isPart(h): U.append(Unit(list(range(i,j+1)),'p'));i=j+1;continue
        if isSuf(h):  # stray suffix (e.g. after a particle)
            k=take_chain(ms,j) if h['p2'] in('動詞的','形容詞的') else j+1
            U.append(Unit(list(range(i,k)),'n'));i=k;continue
        # adverb, adnominal, conjunction, interjection, other
        kind={'副詞':'adv','連体詞':'adn','接続詞':'cj','感動詞':'int'}.get(h['p1'],'n')
        U.append(Unit(list(range(i,j+1)),kind));i=j+1
    return U
LEX_MERGE={'そしたら','そうしたら','こうして','そうして','だったら','そうすると','そうなると','いつも','いつか','いつしか','いつでも','いつもと','いつもより','いつも通り','いつもどおり','どうか','どうも','どうやら','何か','どこか','どれも','どれほど','どのように','どのぐらい','どれくらい','どんなに','そんなに','こんなに','これから','あれから','それから','そこで','それで','それでも','それと','それとも','それに','それなら','それだけ','それより','それほど','それこそ','それっきり','それ以来','そのうち','そのまま','その後','そのあと','その間','その代わり','その上','そのうえ','これほど','これまでに','なぜか','なぜなら','なんだか','なんと','いずれも','もうすぐ','もう一人','まずは','少しずつ','少しも','次々に','わずかに','無事に','あまりに','あまりにも','何より','何よりも','めったに','はるかに','どこまで','どこまでも','どこにも','このたび','この上','じゃあね','かわいそうに','いたずらに','可能な限り','すぐに','あらまあ','ずらっと','ぎゅっと','ぱっと','すっと','ふっと','どんと','きゅっと','ふわっと','つんと','ぱくっと','あっと','なんだ','もしかしたら','もしかして','そして','しかし','だから','ですから','ところが','ところで','けれども','または','あるいは','すると','つまり','ただし','それゆえ','そうして','そのため','このため','このように','そのように','あのように','どうして','どうやって','いったい','まるで','たとえば','もし','もちろん','やはり','やっぱり','やっと','ようやく','ついに','とうとう','だんだん','どんどん','ますます','ずっと','ちょうど','きっと','たぶん','おそらく','なんとなく','なんて','ちっとも','まったく','ぜんぜん','全然','全く','決して','必ず','絶対'}
LEX_V={'そしたら','そうしたら','こうして','そうして','ああして','だったら','そうすると','そうなると','知らず知らず'}
LEX_MERGE|={'知らず知らず'}
LEX_SINGLE={'思わず','絶えず','我知らず','図らずも','相変わらず','思いがけず'}
def merge_lexical(U,ms):
    i=0
    while i<len(U):
        done=False
        if U[i].kind=='v' and ''.join(ms[x]['s'] for x in U[i].ms) in LEX_SINGLE:
            nu=Unit(list(U[i].ms),'adv');nu.meta['lex']=True;U[i]=nu;i+=1;continue
        for L in (4,3,2):
            if i+L>len(U):continue
            seg=U[i:i+L]
            tx=lambda u:''.join(ms[x]['s'] for x in u.ms)
            txt0=''.join(tx(u) for u in seg)
            if txt0 not in LEX_V and any(u.kind in('punct','v','a','x','cop') and not (u.kind=='cop' and tx(u) in('で','に','だ','な')) for u in seg):continue
            if any(u.kind=='punct' for u in seg):continue
            txt=''.join(''.join(ms[x]['s'] for x in u.ms) for u in seg)
            if txt in('それに','これに','あれに') and i+L<len(U) and U[i+L].kind=='v' and ms[U[i+L].ms[0]]['lemma'].split('-')[0] in NI_TE:continue
            if txt in LEX_MERGE:
                m0=ms[seg[0].ms[0]]
                allms=[x for u in seg for x in u.ms]
                kind='cj' if txt in('それで','それでも','それから','それと','それとも','それに','それなら','そして','しかし','だから','ですから','ところが','ところで','けれども','または','あるいは','すると','つまり','ただし','それゆえ','そうして','そのため','このため','それより','なぜなら','そこで','そしたら','そうしたら','だったら','そうすると') else 'adv'
                nu=Unit(allms,kind);nu.meta['lex']=True
                U[i:i+L]=[nu];done=True;break
        i+=1
    return U
def merge_names(U):
    # 「名前は、〇〇です」: whatever stands between は and です / だ is the name
    i=0
    while i<len(U)-3:
        if U[i].kind=='n' and 'name' not in U[i].meta and U[i].meta.get('txt','')==''  and False:pass
        i+=1
    return U
def merge_ruby(U,ms,ban):
    """no unit boundary may fall inside a ruby token"""
    changed=True
    while changed:
        changed=False
        for k in range(len(U)-1):
            a=U[k];b=U[k+1]
            if ms[b.ms[0]]['a'] in ban:
                a.ms=a.ms+b.ms
                if a.kind=='punct':a.kind=b.kind
                del U[k+1];changed=True;break
    return U

# ---------- surface / reading ----------
def tok_spans(toks):
    out=[];pos=0
    for t in toks:
        if isinstance(t,list): L=u16(t[0]);out.append((pos,pos+L,t[0],t[1]));pos+=L
        else: L=u16(t);out.append((pos,pos+L,t,None));pos+=L
    return out
def reading_between(spans,a,b):
    r=''
    for s,e,txt,rd in spans:
        if e<=a or s>=b: continue
        if rd is not None:
            if s<a or e>b: return None
            r+=rd
        else:
            u=txt.encode('utf-16-le');seg=u[2*(max(a,s)-s):2*(min(b,e)-s)].decode('utf-16-le')
            if KANJI.search(seg): return None
            r+=seg
    return k2h(r)
def first_ruby(spans,a,b):
    for s,e,txt,rd in spans:
        if e<=a or s>=b: continue
        if rd is not None and s>=a and e<=b: return k2h(rd)
    return None


# ---------- numerals ----------
KN={'〇':0,'零':0,'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9}
SMALL={'十':10,'百':100,'千':1000}
BIG={'万':10**4,'億':10**8,'兆':10**12}
def parse_num(s):
    s=s.translate(str.maketrans('０１２３４５６７８９','0123456789'))
    if re.fullmatch(r'[0-9]+',s):return int(s)
    total=0;sec=0;cur=None
    for ch in s:
        if ch in KN:cur=(cur or 0)*10+KN[ch] if cur is not None and False else KN[ch] if cur is None else cur*10+KN[ch]
        elif ch in SMALL:
            sec+=(cur if cur is not None else 1)*SMALL[ch];cur=None
        elif ch in BIG:
            total+=((sec+(cur or 0)) or 1)*BIG[ch];sec=0;cur=None
        elif ch.isdigit():cur=(cur or 0)*10+int(ch)
        else:return None
    return total+sec+(cur or 0)
MONTHS=['January','February','March','April','May','June','July','August','September','October','November','December']
def ordn(n):
    return str(n)+('th' if 10<=n%100<=20 else {1:'st',2:'nd',3:'rd'}.get(n%10,'th'))
def counter_gloss(n,c):
    pl=lambda w:f'{n} {w}'+('' if n==1 else 's')
    if c in('月',) and 1<=n<=12:return MONTHS[n-1]
    if c=='月':return pl('month')
    if c=='日':return f'the {ordn(n)} (day of the month); '+pl('day') if 1<=n<=31 else pl('day')
    if c=='年':return f'the year {n}' if n>=1000 else pl('year')
    if c in('歳','才'):return f'{n} years old'
    if c=='時':return f'{n} o’clock'
    if c=='分':return pl('minute')
    if c=='秒':return pl('second')
    if c=='時間':return pl('hour')
    if c=='週間':return pl('week')
    if c=='年間':return pl('year')
    if c=='日間':return pl('day')
    if c in('か月','ヶ月','ヵ月','カ月','ケ月'):return pl('month')
    if c=='人':return f'{n} person' if n==1 else f'{n} people'
    if c=='個':return pl('piece')
    if c=='本':return f'{n} (long, thin things)'
    if c=='枚':return f'{n} (flat things)'
    if c=='冊':return f'{n} (books)'
    if c=='匹':return f'{n} (small animals)'
    if c=='頭':return f'{n} (large animals)'
    if c=='台':return f'{n} (machines, vehicles)'
    if c=='回':return f'{n} time'+('' if n==1 else 's')
    if c=='度':return f'{n} time'+('' if n==1 else 's')+' / degrees'
    if c=='階':return f'floor {n}'
    if c=='円':return f'{n} yen'
    if c=='杯':return pl('cup / glass')
    if c=='番':return f'number {n}'
    if c=='つ':return f'{n} (things)'
    if c=='軒':return f'{n} (houses)'
    if c=='世紀':return f'the {ordn(n)} century'
    if c=='号':return f'No. {n}'
    if c=='点':return pl('point')
    if c=='倍':return f'{n} times as much'
    if c=='メートル':return f'{n} metre'+('' if n==1 else 's')
    if c in('キロ','キロメートル'):return f'{n} kilometre'+('' if n==1 else 's')
    if c=='キロ':return f'{n} kg / km'
    if c=='ページ':return f'page {n}'
    return None
NUMCH=re.compile(r'^[〇零一二三四五六七八九十百千万億兆0-9０-９]+')
def num_gloss(text):
    m=NUMCH.match(text)
    if not m:return None
    n=parse_num(m.group(0))
    if n is None:return None
    rest=text[m.end():]
    if not rest:return str(n)
    if rest.endswith('ぶり') and len(rest)>2:
        g=counter_gloss(n,rest[:-2])
        return ('after '+g+' (first time in '+g+')') if g else None
    if rest=='さい':return f'{n} years old'
    g=counter_gloss(n,rest)
    return g

# ---------- dictionary lookup per unit ----------
import sqlite3
_ne=jm2.cur
def ne_lookup(text,reading):
    ids=[r[0] for r in _ne.execute("select idseq from NEKanji where text=?",(text,))]+[r[0] for r in _ne.execute("select idseq from NEKana where text=?",(text,))]
    best=None
    for i in dict.fromkeys(ids):
        kana=[r[0] for r in _ne.execute("select text from NEKana where idseq=?",(i,))]
        if reading and reading not in kana: continue
        for tid, in _ne.execute("select ID from NETranslation where idseq=?",(i,)).fetchall():
            ty=[r[0] for r in _ne.execute("select text from NETransType where tid=?",(tid,))]
            g=[r[0] for r in _ne.execute("select text from NETransGloss where tid=?",(tid,))]
            if g: best=(g[0],ty);break
        if best:break
    if not best:return None
    g,ty=best
    lab='name'
    if any(x in ty for x in('given','fem','masc')) and 'surname' not in ty: lab='given name'
    elif 'surname' in ty and any(x in ty for x in('given','fem','masc')): lab='given / family name'
    elif 'surname' in ty: lab='family name'
    elif 'place' in ty: lab='place name'
    elif 'organization' in ty or 'company' in ty: lab='organization'
    elif 'person' in ty: lab='person'
    return g+' ('+lab+')'

def ctx_bonus(e):
    if not CTX:return 0
    best=0
    for s_ in e['senses'][:8]:
        best=max(best,sense_overlap(s_))
    return min(best,2)*1.5
def score2(e,texts,reading,p1,lead):
    s=jm2.score(e,texts,reading,p1)+ctx_bonus(e)
    if lead:
        ns=[k[0] for k in e['kana']]
        if any(n.startswith(lead) for n in ns): s+=4
        else: s-=3
    return s
def pick2(texts,reading,p1,lead=None):
    ids=[]
    for t in texts:
        for i in by_text(t):
            if i not in ids:ids.append(i)
    if reading:
        for i in by_text(reading):
            if i not in ids:ids.append(i)
    if not ids:return None
    return max(ids,key=lambda i:score2(raw(i),texts,reading,p1,lead))
CTX=set()
STOP=set('the a an to of in on at for and or but is are was were be been it its this that with as by from his her their our my your we you he she they them him i me not no do does did have has had will would can could may might must shall should so if then than when while who whom which what there here very just also only into out up down over under about after before during all any each some such more most other another one two three take took taken make made get got give gave put go went come came see saw let say said like long little much many old new good back away around still even really again because though don why how now way thing things something someone people person time off own same both few lot once etc esp usu'.split())
IRREG={'took':'take','taken':'take','went':'go','gone':'go','saw':'see','seen':'see','came':'come','made':'make','gave':'give','given':'give','got':'get','knew':'know','known':'know','thought':'think','told':'tell','said':'say','found':'find','felt':'feel','left':'leave','held':'hold','kept':'keep','stood':'stand','sat':'sit','ran':'run','began':'begin','wrote':'write','written':'write','spoke':'speak','broke':'break','fell':'fall','ate':'eat','drank':'drink','lost':'lose','brought':'bring','bought':'buy','caught':'catch','taught':'teach','sold':'sell','sent':'send','built':'build','heard':'hear','met':'meet','paid':'pay','led':'lead','rose':'rise','woke':'wake','chose':'choose','drew':'draw','flew':'fly','grew':'grow','threw':'throw','wore':'wear','won':'win','hid':'hide','shook':'shake','slept':'sleep','lay':'lie','forgot':'forget','understood':'understand','became':'become','sang':'sing','swam':'swim','rang':'ring','fed':'feed','hung':'hang','dug':'dig','struck':'strike'}
def stem_w(w):
    w=w.lower();w=IRREG.get(w,w)
    for suf in('ing','ed','es','s','ly'):
        if len(w)>len(suf)+2 and w.endswith(suf):w=w[:-len(suf)];break
    return w
def set_ctx(tr):
    global CTX
    CTX={stem_w(w) for w in re.findall(r"[A-Za-z]+",tr) if len(w)>2 and w.lower() not in STOP}
GENERIC={stem_w(w) for w in('become','make','take','get','know','see','come','have','give','put','set','turn','change','use','let','say','tell','think','feel','look','work','raise','post','place','person','people','thing','time')}
PROTECT_K={'為る','成る','有る','居る','来る','行く','出来る','分かる','思う','持つ','入る','帰る','見る','取る','言う','口','目','手','足','耳','鼻','頭','腕','肩','胸','腹','首','髪','指','顔','声'}
def sense_overlap(s):
    c=set()
    for g in s['gloss']:
        for w in re.findall(r"[A-Za-z]+",g):
            if len(w)>2 and w.lower() not in STOP:c.add(stem_w(w))
    return len(c&CTX)
def choose_senses(e,p1):
    f=jm2.POSMAP.get(p1)
    senses=e['senses']
    cand=[s for s in senses if not f or f(' | '.join(s['pos']))] or senses
    if CTX and len(cand)>1 and not any(k[0] in PROTECT_K for k in e['kanji']):
        scores=[sense_overlap(s) for s in cand[:12]]
        if scores and scores[0]==0 and max(scores)>0:
            b=scores.index(max(scores))
            cand=[cand[b]]+[s for k,s in enumerate(cand) if k!=b]
    return cand
def gloss_text(e,p1):
    cand=choose_senses(e,p1)
    e=dict(e);e['senses']=cand
    gs=glosses(e,None)
    out=[];tot=0
    for g in gs:
        if tot+len(g)>70 and out:break
        out.append(g);tot+=len(g)+2
    return '; '.join(out)
def entry_from(i,p1,disp,reading_hint=None):
    e=raw(i)
    cs=choose_senses(e,p1)
    p=poscode(cs,p1)
    g=gloss_text(e,p1)
    ns=[k[0] for k in e['kana']]
    r=reading_hint if reading_hint in ns else (ns[0] if ns else reading_hint)
    if disp=='人' and r=='ひと':g='person; human being; man'
    return [disp,r or '',g,p]

AUXV={ # helper verbs after a te-form: lemma -> (display, reading, short gloss)
 '居る':('いる','いる','helper verb: ～ている (is …ing; state)'),'有る':('ある','ある','helper verb: ～てある (state left by an action)'),
 '来る':('来る','くる','helper verb: ～てくる (comes to; starts to)'),'行く':('行く','いく','helper verb: ～ていく (keeps on; goes away)'),
 '見る':('見る','みる','helper verb: ～てみる (try doing)'),'仕舞う':('しまう','しまう','helper verb: ～てしまう (finish; end up doing)'),
 '置く':('置く','おく','helper verb: ～ておく (do in advance; leave as is)'),'呉れる':('くれる','くれる','helper verb: ～てくれる (does it for me)'),
 '上げる':('あげる','あげる','helper verb: ～てあげる (do it for someone)'),'遣る':('やる','やる','helper verb: ～てやる (do it for someone)'),
 '貰う':('もらう','もらう','helper verb: ～てもらう (get someone to do it)'),'頂く':('いただく','いただく','helper verb: ～ていただく (receive the favour of)'),
 '下さる':('くださる','くださる','helper verb: ～てください (please do …)'),'欲しい':('ほしい','ほしい','helper: ～てほしい (want you to …)'),
 '御座る':('ございます','ございます','helper verb (very polite)'),
}
def unit_info(u,ms,spans):
    ms_=[ms[i] for i in u.ms]
    u.a=ms_[0]['a'];u.b=ms_[-1]['b'];u.text=''.join(m['s'] for m in ms_)
    hi=0
    while hi<len(ms_)-1 and isPre(ms_[hi]):hi+=1
    if 'cn' in u.meta:hi=u.meta['cn']
    if 'suru' in u.meta and u.meta['suru']<len(ms_):hi=u.meta['suru']
    u.head=u.ms[hi];hm=ms_[hi]
    u.meta['hm']=hm;u.meta['last']=ms_[-1];u.meta['ms']=ms_
    u.meta['reading']=reading_between(spans,u.a,u.b)
    u.meta['lead']=first_ruby(spans,u.a,u.b)
STATIC_N={ # grammatical nouns whose dictionary entry is misleading
 'よう':('様','よう','like; as if; the way (of); in order to','na'),'そう':('そう','そう','looks like; seems (after a stem); I hear that (after a plain form)','na'),
 'みたい':('みたい','みたい','like; seems like','na'),'はず':('筈','はず','should be; expected to be','n'),'つもり':('積もり','つもり','intention; plan','n'),
 'ため':('為','ため','sake; benefit; purpose; because of','n'),'わけ':('訳','わけ','reason; meaning; situation','n'),'こと':('事','こと','thing; matter; fact (also: turns a clause into a noun)','n'),
 'もの':('物','もの','thing; object (also: turns a clause into a noun)','n'),'ところ':('所','ところ','place; point; the moment (when)','n'),'ほう':('方','ほう','direction; side; (in comparisons) the one that …','n'),
 'とき':('時','とき','time; when','n'),'うち':('内','うち','inside; while; among','n'),
}
def lookup_kw(texts,reading,p1,lead,disp):
    i=pick2(texts,reading,p1,lead)
    if not i:return None
    return entry_from(i,p1,disp,reading)
def reading_ok(i,rd):
    if not rd:return True
    return rd in [k[0] for k in raw(i)['kana']]
def resolve0(u,ms,spans):
    k=u.kind;hm=u.meta['hm'];L=hm['lemma'].split('-')[0]
    if k=='punct':return None
    if k=='p':
        e=T.PART_ENTRY.get(L)
        if not e:e=(L,k2h(hm['lForm']),'')
        return [e[0],e[1],e[2],'p']
    if k in('cop','x'):
        e=T.AUX_ENTRY.get(L)
        if not e:e=(L,k2h(hm['lForm']),'')
        return [e[0],e[1],e[2],'ax']
    p1=hm['p1'];rd=u.meta['reading'];lead=u.meta['lead']
    if k=='v' and u.aux and L in AUXV:
        a=AUXV[L];return [a[0],a[1],a[2],'v']
    if k=='v' and L=='上げる' and u.text.startswith('あげ') and 'suru' not in u.meta:
        return ['あげる','あげる','to give (to someone); to do (something) for someone','v1']
    if k=='v' and 'suru' in u.meta:
        npart=u.meta['ms'][:u.meta['suru']];nt=''.join(m['s'] for m in npart);nh=npart[-1]
        nrd=reading_between(spans,npart[0]['a'],npart[-1]['b'])
        texts=[t for t in dict.fromkeys([nt,nh['lemma'].split('-')[0],nh['orthBase']]) if t]
        i=pick2(texts,nrd,'名詞',None)
        if i:
            en=entry_from(i,'名詞サ変',nt+'する',nrd)
            en[1]=((nrd or en[1]) or '')+'する';en[3]='vs'
            return en
        return [nt+'する',(nrd or '')+'する','','vs']
    if k in('v','a'):
        orth=hm['orthBase'] or L
        pms=u.meta['ms'][:u.meta['cn']] if 'cn' in u.meta else [m for m in u.meta['ms'][:u.meta['ms'].index(hm)] if isPre(m)]
        pre=''.join(m['s'] for m in pms)
        texts=[t for t in dict.fromkeys(([pre+L,pre+orth] if pre else [])+[L,orth]) if t]
        lf=k2h(hm['lForm']) if hm['lForm'] else None
        if pre and lf:
            plf=''.join(k2h(m['lForm'] or '') for m in pms)
            lf=plf+lf
        i=pick2(texts,lf,p1,lead)
        if i:
            en=entry_from(i,p1,(pre+orth) if pre else orth,lf)
            en[1]=en[1] or lf or ''
            return en
        return [pre+orth,lf or '','',('v5' if k=='v' else 'a')]
    # nominal & other
    surf=u.text
    # numerals
    if hm['p2']=='数詞' or (u.meta['ms'][0]['p2']=='数詞'):
        ng=num_gloss(surf)
        if ng and hm['p2']=='数詞' or (ng and u.meta['ms'][0]['p2']=='数詞'):
            # a dictionary entry with a matching reading wins (一人, 二十歳 ...)
            if rd:
                for i in by_text(surf):
                    if reading_ok(i,rd) and 'numeric' not in ' '.join(p for s in raw(i)['senses'][:1] for p in s['pos']) :
                        return entry_from(i,'名詞',surf,rd)
            return [surf,rd or '',ng,'nu']
    if k=='n' and surf=='一方':return ['一方','いっぽう','on the other hand; while; meanwhile; one side','n']
    if k=='n' and STATIC_N.get(surf) and hm['p1'] in('名詞','形状詞'):
        e=STATIC_N[surf];return [surf,rd or e[1],e[2],e[3]]
    if surf in STATIC_N and k=='na':
        e=STATIC_N[surf];return [surf,rd or e[1],e[2],e[3]]
    if u.meta.get('lex'):
        p1={'cj':'接続詞','adv':'副詞'}.get(k,p1)
        best=pick2([surf],rd,p1,None)
        if best and (surf in [x[0] for x in raw(best)['kanji']] or surf in [x[0] for x in raw(best)['kana']]):
            return entry_from(best,p1,surf,rd)
    if len(u.ms)>1:
        best=pick2([surf],rd,hm['p1'],None)
        if best and (surf in [x[0] for x in raw(best)['kanji']] or surf in [x[0] for x in raw(best)['kana']]):return entry_from(best,hm['p1'],surf,rd)
    # proper nouns
    if hm['p2']=='固有名詞':
        if hm['p3']=='人名' and rd:
            ne=ne_lookup(surf,rd)
            if ne:return [surf,rd,ne,'nm']
        r1=rd if rd else (k2h(hm['kana']) if hm['kana'] else None)
        i=pick2([surf],r1,hm['p1'],None) if r1 or True else None
        if i and reading_ok(i,r1) and surf in [x[0] for x in raw(i)['kanji']]+[x[0] for x in raw(i)['kana']]:
            return entry_from(i,hm['p1'],surf,rd)
        if rd:
            ne=ne_lookup(surf,rd)
            if ne:return [surf,rd,ne,'nm']
        if len(u.ms)>1:
            s2=[m for m in u.meta['ms'] if isSuf(m)]
            sg=SUFFIX_GLOSS.get(lem(s2[-1])) if s2 else None
            return [surf,rd or '','(name)'+(' + '+s2[-1]['s']+' '+sg if sg else ''),'nm']
        return [surf,rd or '','(name)','nm']
    texts=[t for t in dict.fromkeys([L,hm['orthBase'],hm['s'],hm['orth']]) if t]
    r0=rd if len(u.ms)==1 else reading_between(spans,hm['a'],hm['b'])
    i=pick2(texts,r0 if r0 else (k2h(hm['kana']) if hm['kana'] else None),p1,None if len(u.ms)==1 else lead)
    if i:
        p1x=p1
        if k=='n' and hm['p3']=='副詞可能' and any('adverb' in ' '.join(s_['pos']) for s_ in raw(i)['senses']):p1x='副詞'
        en=entry_from(i,p1x,surf if len(u.ms)==1 else hm['s'],r0)
        if len(u.ms)>1 and rd:en[0]=surf;en[1]=rd
        elif rd:en[1]=rd
        return en
    return [surf,rd or '', '', 'n']

# ---------- fallbacks for words JMdict does not list ----------
GODAN_END={'い':'う','き':'く','ぎ':'ぐ','し':'す','ち':'つ','に':'ぬ','び':'ぶ','み':'む','り':'る'}
def stem_to_dict(a):
    out=[]
    if a and a[-1] in GODAN_END:out.append(a[:-1]+GODAN_END[a[-1]])
    out.append(a+'る')
    return out
LATIN={'SNS':'social networking service','TV':'television','PC':'personal computer','OL':'office lady (female office worker)','CD':'compact disc','DVD':'DVD','AI':'artificial intelligence','NHK':'Japan Broadcasting Corporation','JR':'Japan Railways','ATM':'cash machine (ATM)','IT':'information technology','SF':'science fiction','CM':'TV commercial','DNA':'DNA','USB':'USB','LINE':'LINE (messaging app)'}
def first_gloss(word,p1):
    i=pick2([word],None,p1,None)
    if not i:return None
    e=raw(i)
    if word not in [x[0] for x in e['kanji']]+[x[0] for x in e['kana']]:return None
    g=gloss_text(e,p1)
    if not g:return None
    return g.split('; ')[0]
COMP2={'合う':'each other / together','続ける':'continue to','始める':'begin to','出す':'start to / out','込む':'into / thoroughly','直す':'redo','切る':'completely','終わる':'finish','過ぎる':'too much','掛ける':'half- / start to','忘れる':'forget to','損なう':'fail to','尽くす':'completely','回る':'around','返す':'back / again','換える':'replace','替える':'replace','上げる':'finish / up','落とす':'drop / miss','抜く':'through / out','付ける':'attach','合わせる':'together'}
NSUF={'立て':'just / freshly …','掛け':'half-… / in the middle of …','終わり':'after finishing …','づくり':'-making','作り':'-making','過ぎ':'too much …','手':'one who …','始め':'beginning to …','出し':'taking out …','続け':'continuing …','込み':'… in','合い':'each other','返し':'doing again','直し':'redoing','足し':'adding','損ない':'failing to …','終わり':'after finishing …','かけ':'half-… / in the middle of …'}
PASS_MAP=[('われる','う'),('かれる','く'),('がれる','ぐ'),('される','す'),('たれる','つ'),('なれる','ぬ'),('ばれる','ぶ'),('まれる','む'),('られる','る')]
CAUS_MAP=[('わす','う'),('かす','く'),('がす','ぐ'),('たす','つ'),('ばす','ぶ'),('ます','む'),('らす','る'),('なす','ぬ')]
def fallback(u,e0,ms,spans):
    k=u.kind;hm=u.meta['hm'];L=hm['lemma'].split('-')[0];surf=u.text
    rd=u.meta['reading'] or ''
    disp=e0[0] if e0 else surf
    if re.fullmatch(r"[A-Za-z0-9&.\-]+",surf):
        return [surf,'',LATIN.get(surf.upper(),'(Latin letters / English word)'),'n']
    if re.fullmatch(r"[ぁ-んァ-ヴーッっ々〜～゛゜]+",surf) and k in('n','adv','int'):
        return [surf,rd or '','(sound / mimetic word)','n']
    if k=='v':
        base=hm['orthBase'] or L
        for suf,rep in PASS_MAP:
            if base.endswith(suf):
                b=base[:-len(suf)]+rep
                if is_verb_entry(b):
                    g=first_gloss(b,'動詞')
                    if g:return [b,k2h(rd) if False else '',g+' (passive)','v']
        for suf,rep in CAUS_MAP:
            if base.endswith(suf):
                b=base[:-len(suf)]+rep
                if is_verb_entry(b):
                    g=first_gloss(b,'動詞')
                    if g:return [b,'',g+' (causative form)','v1']
        best=None
        for c in range(1,len(base)):
            a_,b_=base[:c],base[c:]
            if not is_verb_entry(b_):continue
            for cand in stem_to_dict(a_):
                if is_verb_entry(cand):
                    sc=min(len(a_),len(b_))
                    if best is None or sc>best[0]:best=(sc,cand,b_)
        if best:
            _,ca,cb=best
            g1=first_gloss(ca,'動詞');g2=first_gloss(cb,'動詞')
            if g1:
                g=g1+' + ('+COMP2[cb]+')' if cb in COMP2 else (g1+' + '+g2 if g2 else g1)
                return [base,'',g,'v']
    if k in('n','na','adv','a'):
        base=hm['orthBase'] or L
        for suf,sg in NSUF.items():
            if base.endswith(suf) and len(base)>len(suf):
                a_=base[:-len(suf)]
                cands=stem_to_dict(a_)
                for cand in cands:
                    if is_verb_entry(cand):
                        g=first_gloss(cand,'動詞')
                        if g:return [surf,rd,g+' + '+sg,'n']
                g=first_gloss(a_,'名詞')
                if g:return [surf,rd,g+' + '+sg,'n']
        for cand in stem_to_dict(surf):
            if is_verb_entry(cand):
                g=first_gloss(cand,'動詞')
                if g:return [surf,rd,'(noun form of) '+g,'n']
        # two known words
        best=None
        for c in range(1,len(base)):
            a_,b_=base[:c],base[c:]
            ga=first_gloss(a_,'名詞');gb=first_gloss(b_,'名詞')
            if ga and gb:
                sc=min(len(a_),len(b_))
                if best is None or sc>best[0]:best=(sc,ga,gb)
        if best:return [surf,rd,best[1]+' + '+best[2],'n']
    return None
MANUAL={'思いがけず':['思いがけず','おもいがけず','unexpectedly; by chance','adv'],'思いがけない':['思いがけない','おもいがけない','unexpected; unforeseen','a'],
 '補彩':['補彩','ほさい','colour retouching (filling in lost paint)','ns'],'思わず':['思わず','おもわず','unintentionally; instinctively; without thinking','adv']}
FORCE_NAME={'めいさん':['めいさん','めいさん','Mei (given name) + さん Mr./Ms.','nm']}
def resolve(u,ms,spans):
    if u.kind=='n' and u.text in FORCE_NAME:return list(FORCE_NAME[u.text])
    e=resolve0(u,ms,spans)
    if (e is None or not e[2]) and u.text in MANUAL:return list(MANUAL[u.text])
    if u.kind in('n','v','a','na','adv','adn','cj','int') and (e is None or not e[2]):
        try:
            f=fallback(u,e,ms,spans)
        except Exception:
            f=None
        if f:
            if e and e[1] and not f[1]:f[1]=e[1]
            return f
    return e
def first_ruby_hm(u,spans):
    hm=u.meta['hm'];return reading_between(spans,hm['a'],hm['b'])

# ---------- verb / adjective form tags ----------
CF0=('未然','連用','終止','連体','仮定','命令','意志','語幹')
def cf0(m):
    c=m['cf']
    for k in CF0:
        if c.startswith(k):return k
    return ''
def lem(m): return m['lemma'].split('-')[0]
TE_HINT={'五段-カ行':'く → いて / いた (書く → 書いて)','五段-ガ行':'ぐ → いで / いだ (泳ぐ → 泳いで)','五段-サ行':'す → して / した (話す → 話して)',
 '五段-タ行':'つ → って / った (待つ → 待って)','五段-ナ行':'ぬ → んで / んだ (死ぬ → 死んで)','五段-バ行':'ぶ → んで / んだ (遊ぶ → 遊んで)',
 '五段-マ行':'む → んで / んだ (読む → 読んで)','五段-ラ行':'る → って / った (帰る → 帰って)','五段-ワア行':'う → って / った (買う → 買って)',
 'サ行変格':'する → して / した','カ行変格':'来る → 来て / 来た (きて / きた)'}
def te_hint(ct,lemma):
    if lemma in('行く','逝く'):return '行く is an exception: 行く → 行って / 行った'
    if ct.startswith('五段'):return 'Godan verb: '+TE_HINT.get(ct,'')
    if ct.startswith('上一段') or ct.startswith('下一段'):return 'Ichidan verb: drop る and add て / た (食べる → 食べて / 食べた)'
    return TE_HINT.get(ct,'')
def verb_class_label(ct):
    if ct.startswith('五段'):return 'godan'
    if ct.startswith('上一段') or ct.startswith('下一段'):return 'ichidan'
    if ct=='サ行変格':return 'suru'
    if ct=='カ行変格':return 'kuru'
    return ''
def chain_tags(ms_,hi,kind):
    head=ms_[hi];tags=[];rest=ms_[hi+1:]
    hc=cf0(head)
    if kind=='a':
        base={'終止':'adj_dict','連体':'adj_dict','連用':'adj_ku','仮定':'adj_kere','語幹':'adj_stem'}.get(hc,'adj_dict')
        if hc=='連用' and head['cf'].endswith('促音便'): base='adj_katt'
    else:
        base={'終止':'dict','連体':'dict','連用':'stem','未然':'neg_stem','仮定':'cond_stem','命令':'imp','意志':'vol_stem','語幹':'dict'}.get(hc,'dict')
    tix=[];last_k=hi
    for rk,t in enumerate(rest):
        while len(tix)<len(tags):tix.append(last_k)
        last_k=hi+1+rk
        L=lem(t);c=cf0(t)
        if t['p1']=='助詞':
            if L in('て','で'):tags.append('cha' if t['s'] in('ちゃ','じゃ') else 'te')
            elif L=='ば':tags.append('ba')
            continue
        if t['p1']=='接尾辞':tags.append('suf:'+L);continue
        if L=='ます':tags.append({'未然':'mase','連用':'mashi','終止':'masu','連体':'masu','意志':'mashou','命令':'mase_i'}.get(c,'masu'))
        elif L in('ぬ','ず'):tags.append('nn' if tags and tags[-1]=='mase' else 'zu')
        elif L=='です':tags.append('deshi')
        elif L=='た':tags.append('tara' if c=='仮定' else 'ta')
        elif L in('ない','無い'):
            tags.append({'連用':('nakat' if t['cf'].endswith('促音便') else 'naku'),'仮定':'nake'}.get(c,'nai'))
        elif L=='たい':tags.append({'連用':('takat' if t['cf'].endswith('促音便') else 'taku'),'仮定':'take'}.get(c,'tai'))
        elif L in('れる','られる'):tags.append('rareru_suru' if lem(head)=='為る' else 'rareru')
        elif L in('せる','させる'):tags.append('saseru')
        elif L in('う','よう'):tags.append('vol')
        elif L=='まい':tags.append('mai')
        elif L=='べし':tags.append('beki')
        elif L=='たがる':tags.append('tagaru')
        elif L=='てる':tags.append('teru')
        elif L in('ちゃう','ちまう','じゃう'):tags.append('chau')
        else:tags.append('x:'+L)
    while len(tix)<len(tags):tix.append(last_k)
    chain_tags.last_ix=tix
    return base,tags
COMBO=[('mase,nn,deshi,ta','masen_deshita'),('mase,nn','masen'),('mashi,ta','mashita'),('mashi,te','mashite'),('nakat,ta','nakatta'),('naku,te','nakute'),('naku,cha','nakucha'),('nake,ba','nakereba'),
       ('takat,ta','takatta'),('taku,nakat,ta','takunakatta'),('taku,nai','takunai'),('taku,te','takute'),('take,ba','takereba'),('nai,te','naide')]
def _repl(seq,pat,rep):
    n=len(pat);out=[];i=0
    while i<len(seq):
        if [t for t,_ in seq[i:i+n]]==pat:
            out.append((rep,sum((ix for _,ix in seq[i:i+n]),[])));i+=n
        else:out.append(seq[i]);i+=1
    return out
def reduce2(base,tags,tix,hi):
    seq=[(t,[k]) for t,k in zip(tags,tix)]
    if base.startswith('adj'):
        full=[(base,[hi])]+seq
        names=[t for t,_ in full]
        for pat,rep in [('adj_ku,nai','adj_kunai'),('adj_ku,nakat,ta','adj_kunakatta'),('adj_ku,te','adj_kute'),('adj_kere,ba','adj_kereba'),('adj_katt,ta','adj_katta'),('adj_katt,tara','adj_tara')]:
            pl=pat.split(',')
            if names[:len(pl)]==pl:
                merged=(rep,sum((ix for _,ix in full[:len(pl)]),[]))
                return [merged]+full[len(pl):]
        if full[0][0]=='adj_katt':full[0]=('adj_katta',full[0][1])
        return full
    for pat,rep in COMBO:seq=_repl(seq,pat.split(','),rep)
    out=seq
    if base=='stem' and not out:out=[('stem',[hi])]
    if base=='imp':out=[('imp',[hi])]+out
    if base=='vol_stem' and not out:out=[('vol',[hi])]
    if not out:out=[('dict',[hi])]
    return out
def reduce(base,tags):
    s=','.join(tags)
    if base.startswith('adj'):
        full=base+(','+s if s else '')
        for a,b in [('adj_ku,nai','adj_kunai'),('adj_ku,nakat,ta','adj_kunakatta'),('adj_ku,te','adj_kute'),('adj_kere,ba','adj_kereba'),('adj_katt,ta','adj_katta'),('adj_katt,tara','adj_tara')]:
            if full.startswith(a):
                rest=full[len(a):].lstrip(',');return [b]+([x for x in rest.split(',') if x] if rest else [])
        out=full.split(',')
        if out[0]=='adj_katt':out[0]='adj_katta'
        return out
    for a,b in COMBO: s=s.replace(a,b)
    out=[x for x in s.split(',') if x]
    if base=='stem' and not out: out=['stem']
    if base=='imp': out=['imp']+out
    if base=='vol_stem' and not out: out=['vol']
    if not out: out=['dict']
    return out
SUF_FORM={'易い':('easy to (やすい)','やすい after a verb stem = “easy to …”.'),'難い':('hard to (にくい / がたい)','にくい / づらい / がたい after a verb stem = “hard to …”.'),
 'がる':('shows signs of (がる)','がる after an adjective stem = “shows signs of feeling …”, “acts …”.'),
 '過ぎる':('too much (すぎる)','すぎる after a stem = “… too much”.')}
def form_parts(tags,verbclass,ct,lemma):
    parts=[]
    for t in tags:
        if t.startswith('suf:'):
            s=SUF_FORM.get(t[4:],(t[4:],''));parts.append((s[0],s[1]));continue
        if t.startswith('x:'):parts.append((t[2:],''));continue
        f=T.FORM.get(t)
        if not f:
            parts.append((t,''));continue
        label,expl=f
        if t in('te','ta','mashite') and verbclass in('godan','ichidan','suru','kuru'):
            h=te_hint(ct,lemma)
            if h:expl=expl+' '+h+'.'
        parts.append((label,expl))
    return parts

# ---------- roles ----------
NOTES={}   # key -> dict(cat,short,long,parts)
def addnote(key,cat,short,long='',parts=None,chunk=None):
    if key not in NOTES:NOTES[key]=dict(cat=cat,short=short,long=long,parts=parts or [],chunk=chunk)
    return key
for k,(cat,chunk,short,long) in T.ROLE.items(): addnote('R:'+k,cat,short,long,chunk=chunk)
def ul(u):return lem(u.meta['hm'])
def ulem(u):
    if 'suru' in u.meta:return ''.join(m['s'] for m in u.meta['ms'][:u.meta['suru']])
    return lem(u.meta['hm'])
SENT_END=set('。！？!?')
def next_nonpunct(U,i):
    j=i+1
    while j<len(U) and U[j].kind=='punct':j+=1
    return j if j<len(U) else None
def prev_nonpunct(U,i):
    j=i-1
    return j if j>=0 and U[j].kind!='punct' else None
def next_pred(U,i,limit=14):
    j=i+1;c=0
    while j<len(U) and c<limit:
        u=U[j]
        if u.kind=='punct':
            if any(ch in SENT_END for ch in u.text):return None
        elif u.kind in('v','a','cop','x'):
            nx=j+1
            attributive=(u.kind=='a' and nx<len(U) and U[nx].kind in('n','na','adn') and cf0(u.meta['last']) in('連体','終止')) or (u.kind=='cop' and u.text in('な','の')) 
            if not attributive:
                while j+1<len(U) and U[j].kind=='v' and fin(U[j])==['stem'] and U[j+1].kind in('v','a') :
                    j+=1
                return j
        elif u.kind=='na' and ul(u) in('好き','嫌い','大好き','大嫌い','上手','下手','得意','苦手','必要','可能','不可能','無理'):return j
        j+=1;c+=1
    return None
def has_tag(u,*tg):
    t=u.meta.get('tags') or []
    return any(x in t for x in tg)
def neg_after(U,i):
    for j in range(i+1,len(U)):
        u=U[j]
        if u.kind=='punct' and any(ch in SENT_END for ch in u.text):break
        if has_tag(u,'nai','nakat','naku','nake','masen','masen_deshita','zu','naide','nakatta','nakute','nakereba'):return True
        if u.kind in('v','a','x','cop') and ul(u) in('無い','ない'):return True
        if u.kind=='cop' and u.text in('では','じゃ'):pass
    return False
QWORD={'何','誰','何処','何時','何れ','何方','幾つ','幾ら','何人','何度','何回','何日','何個','何故'}
TIME_LEM={'朝','昼','夜','晩','夕方','午前','午後','今朝','今夜','今晩','週末','正月','春','夏','秋','冬','誕生日','明け方','真夜中','頃','時','翌日','翌朝','休み','夕','深夜','早朝','最初','最後','初め','昔','平日','祝日','日曜','土曜'}
TIME_RE=re.compile(r'(?:たび|度|間|うち|あいだ|[0-9０-９〇一二三四五六七八九十百千万]+(?:時|分|秒|日|月|年|歳|世紀|月日)|曜日|時|頃|ごろ|朝|昼|夜|晩|夕方|午前|午後|週末|正月|春|夏|秋|冬|誕生日|昔|明け方|深夜|早朝)$')
TIME_WORDS={'今日','昨日','明日','毎日','毎朝','毎晩','毎年','毎週','毎月','今朝','今夜','今晩','去年','今年','来年','先週','今週','来週','先月','今月','来月','今','さっき','昨夜','昨晩','一昨日','明後日','最近','昔','近年','普段','先日','今度','当時','以前','以後','午前','午後','夕方','昼間','夜中'}
PER_UNITS={'週','月','年','日','一日','一週間','一年','一か月','ひと月','毎日','一ヶ月','1日','1週間'}
COUNT_RE=re.compile(r'^(?:[0-9０-９〇一二三四五六七八九十百]+(?:度|回|日|時間|冊|本|杯|個|人|枚|回目)|何度|何回|数回|数度|二、三回)')
ADV_NI={'一緒','いっしょ','別々','べつべつ','大切','大事','無事','特別','自由','正直','本当','実際','十分','充分','簡単','静か','丁寧','突然','急','必死','夢中','立派','普通','自然','確か','特に','主に','ふたり','ひとり'}
MOTION={'行く','来る','帰る','戻る','入る','着く','向かう','出掛ける','通う','引っ越す','上がる','登る','上る','近づく','近付く','訪れる','到着','移る','進む','出る','走る','飛ぶ','歩く','帰ってくる','向かう','寄る','降りる','下りる','帰す','連れる','送る'}
EXIST={'居る','有る','住む','座る','泊まる','勤める','残る','止まる','停まる','立つ','寝る','暮らす','働く','載る','生える','咲く','落ちる','隠れる','集まる','並ぶ','眠る','置く','掛かる','付く','溜まる','浮かぶ','見える','映る','貼る','入れる','写る'}
TARGET={'触れる','触る','当たる','ぶつかる','寄りかかる','会う','聞く','頼む','渡す','上げる','呉れる','貰う','教える','言う','話す','電話','答える','似る','勝つ','負ける','頼る','慣れる','気付く','驚く','見せる','贈る','与える','伝える','知らせる','尋ねる','訊く','叱る','褒める','相談','質問','手紙','連絡','話し掛ける','付き合う','従う','逆らう','負ける','挨拶','感謝','礼','謝る','祈る','合う','選ぶ','見える','聞こえる','出会う','出合う','頂く','差し上げる','やる','遣る','渡る','分かる'}
RESULT={'成る','変わる','決まる','決める','為る','至る','達する','変える','変化','化ける','似る'}
PURPOSE_V={'行く','来る','帰る','戻る','出掛ける','通う','向かう','出る','寄る'}
PATH_V={'歩く','走る','渡る','通る','出る','降りる','下りる','飛ぶ','曲がる','過ぎる','越える','離れる','散歩','通り過ぎる','上る','登る','下る','進む','泳ぐ','辿る','流れる','抜ける','離す','出発','卒業','過ごす','横切る'}
QUOTE_V={'指摘','説明','主張','報告','発表','紹介','予想','予告','宣言','注意','警告','忠告','提案','要求','要請','命令','質問','返事','返答','回答','言う','思う','考える','聞く','叫ぶ','答える','呼ぶ','感じる','信じる','決める','知る','分かる','書く','気付く','言える','思える','呟く','頼む','訊く','尋ねる','告げる','伝える','命じる','名付ける','称する','約束','決まる','誓う'}
QUOTE_V|={'言い聞かせる','言い聞かす','言い含める','言い訳','言い返す','言い残す','問いかける','問う','呼びかける','呼び掛ける','ささやく','つぶやく','うなずく','頷く','直感','確信','判断','推測','推察','想像','期待','納得','実感','痛感','察する','悟る','理解','認識','述べる','語る','話す','論じる','断言','断定','強調','示す','訴える','求める','怒鳴る','囁く','応じる','説く','告白','打ち明ける','申す','申し上げる','存じる','存ずる','仰る','おっしゃる','願う','祈る','思い込む','勘違い','誤解','想定','仮定','見なす','判明','発覚','確認','確かめる','記す','記録','唱える','知らせる','報じる','見える','聞こえる','感じられる','気づく','疑う','恐れる','心配','予測','見込む','主張する','見る','覚える','思い出す','噂','言い切る','言い張る','名乗る','評価','評する','認める','決意','決心','誓い','信じ込む','悔やむ','嘆く','願い','祈り','願う'}
LOC_PASSIVE={'置く','掛ける','書く','貼る','飾る','描く','刻む','掲げる','並べる','積む','載せる','吊る','立てる','植える','埋める','隠す','止める','張る','敷く','付ける','添える','留める','彫る','記す','収める','しまう','仕舞う','入れる','詰める','結ぶ','記す','綴る','記す','刻まれる','印刷','表示','掲示'}
COST_N={'時間','お金','費用','金','手間','日数','労力','コスト','料金','税金','経費','年月','月日','歳月','日にち'}
CAUSE_V={'驚く','喜ぶ','怒る','悲しむ','感動','感激','感心','困る','悩む','苦しむ','苦労','戸惑う','興奮','緊張','失望','落胆','びっくり','安心','満足','恐れる','怯える','おびえる','震える','慌てる','あわてる','泣く','疲れる','酔う','悩まされる','苦しめられる','感謝'}
PLACE_DEM={'此処','其処','彼処','何処','ここ','そこ','あそこ','どこ','此方','其方','彼方','何方','こちら','そちら','あちら','どちら'}
def is_person_unit(u):
    if u is None:return False
    hm=u.meta.get('hm') or {}
    if hm.get('p3')=='人名' or (u.ent and len(u.ent)>3 and u.ent[3]=='nm'):return True
    if ulem(u) in PERSON_LEM or u.text in PERSON_LEM:return True
    return u.text.endswith(('さん','様','さま','ちゃん','君','くん','先生','氏','たち','達','者','人','師','員','兄','姉','弟','妹','母','父','親'))
LIKE_P={'好き','嫌い','大好き','大嫌い','上手','下手','得意','苦手','分かる','判る','出来る','欲しい','見える','聞こえる','要る','必要','怖い','恐い','嬉しい','悲しい','欲しがる','痛い','かゆい','痒い','ある'}
JOINT_V={'行く','来る','会う','話す','遊ぶ','住む','食べる','見る','歩く','帰る','出掛ける','戦う','結婚','相談','暮らす','働く','過ごす','出かける','付き合う','別れる','喧嘩','競争','協力','旅行','散歩','勉強','練習','比べる','一緒','対話','会話','話し合う','遊ぶ','出かける'}
PERSON_LEM={'人間','友達','家族','先生','母','父','兄','姉','弟','妹','彼','彼女','子供','皆','恋人','仲間','私','自分','人','お母さん','お父さん','祖母','祖父','両親','夫','妻','息子','娘','友人','同僚','上司','犬','猫','君','あなた','僕','俺','みんな','隣人','客','先輩','後輩','赤ちゃん','お兄さん','お姉さん','おばあさん','おじいさん'}
MEANS=('バス','電車','車','自転車','飛行機','船','タクシー','地下鉄','新幹線','徒歩','箸','ペン','鉛筆','手','足','目','口','携帯','スマホ','パソコン','日本語','英語','中国語','言葉','声','現金','カード','メール','手紙','ナイフ','鍵','電話','紙','道具','機械','筆','チョーク','刀','火','水','お湯','塩','砂糖','油','バター','紐','縄','網','手伝い','自分','これ','それ','あれ','何','この','その','あの','方法','やり方','インターネット','ネット')
CAUSE=('病気','風邪','雨','雪','風','事故','地震','火事','台風','病','疲れ','寒さ','暑さ','忙しさ','混雑','熱','怪我','悲しみ','怒り','恐怖','不安','興奮','原因','理由','寝不足','雷','嵐','洪水','渋滞','遅れ')
def phrase_len(U,i):
    j=i-1;cnt=0
    # a minor particle (だけ, まで, さえ …) right before a case particle belongs to the phrase
    if j>0 and U[j].kind=='p' and U[j].meta['hm']['p2'] in('副助詞','係助詞') and ul(U[j]) in('だけ','ばかり','まで','さえ','しか','ほど','くらい','ぐらい','など','のみ','こそ','すら','なんて','なんか') and U[j-1].kind in('n','na','adn','punct'):
        cnt+=1;j-=1
    # a nominalising の (…のは, …のが, …のを): the clause before it is the phrase
    elif j>=0 and U[j].kind=='p' and ul(U[j])=='の' and U[j].meta['hm']['p2']=='準体助詞':
        cnt+=1;j-=1
        if j>=0 and U[j].kind in('v','a') and cf0(U[j].meta['last']) in('連体','終止'):
            cnt+=1;j-=1
            if U[j+1].kind=='v' and U[j+1].aux and j>=0 and U[j].kind in('v','a') and te_end(U[j]):cnt+=1;j-=1
    while j>=0:
        u=U[j]
        if u.kind=='punct':
            # a closing quote: the whole quotation belongs to the phrase
            if u.text in('」','』'):
                op={'」':'「','』':'『'}[u.text];m=j-1
                while m>=0 and U[m].text!=op:m-=1
                if m>=0 and j-m<=40:
                    cnt+=j-m+1;j=m-1;continue
                break
            # a comma right after a modifier (の, a word before a noun, a verb or adjective in the attributive form) does not end the phrase
            if cnt>0 and u.text in('、',',') and j>0:
                pu=U[j-1];ok=False
                if pu.kind=='p' and ul(pu)=='の' and pu.meta['hm']['p2'] in('格助詞','準体助詞'):ok=True
                elif pu.kind=='adn':ok=True
                elif pu.kind in('v','a') and cf0(pu.meta['last'])=='連体' and not te_end(pu):ok=True
                elif pu.kind=='cop' and pu.text=='な':ok=True
                if ok:cnt+=1;j-=1;continue
            break
        if u.kind in('n','na','adn','adv') and u.kind!='adv':
            hm=u.meta['hm']
            if u.kind=='n' and hm['p2']=='副詞可能' and cnt>0 and not (j+1<len(U) and U[j+1].kind=='p' and ul(U[j+1])=='の'):break
            cnt+=1;j-=1;continue
        if u.kind=='p' and ul(u)=='の' and u.meta['hm']['p2'] in('格助詞','準体助詞') and cnt>0:
            cnt+=1;j-=1
            if j>=0 and U[j].kind=='adv':cnt+=1;j-=1
            continue
        if u.kind=='p' and ul(u)=='と' and u.meta['hm']['p2']=='格助詞' and cnt>0 and j+1<len(U) and U[j+1].kind=='v' and ul(U[j+1])=='言う' and U[j+1].text in('いう','言う'):cnt+=1;j-=1;continue
        if u.kind in('v','a') and cnt>0 and cf0(u.meta['last']) in('連体','終止'):
            cnt+=1;j-=1
            if u.kind=='v' and u.aux and j>=0 and U[j].kind in('v','a') and te_end(U[j]):cnt+=1;j-=1
            continue
        if u.kind=='cop' and u.text in('な','の') and cnt>0 and j>0:cnt+=1;j-=1;continue
        break
    return cnt
def role_for_particle(U,i):
    u=U[i];m=u.meta['hm'];L=lem(m);p2=m['p2']
    pi=prev_nonpunct(U,i);prev=U[pi] if pi is not None else None
    ph=''.join(U[k].text for k in range(i-u.hl,i) if U[k].kind!='punct') if u.hl else ''
    ni=next_nonpunct(U,i);nxt=U[ni] if ni is not None else None
    pj=next_pred(U,i);pred=U[pj] if pj is not None else None
    pl=ulem(pred) if pred else ''
    plast_prev=U[i-1].text if i>0 else ''
    if L=='は':
        if prev and prev.kind=='p' and prev.meta['hm']['p2'] in('格助詞','副助詞') and lem(prev.meta['hm']) not in('の',):return 'wa_c'
        if prev and prev.kind in('v','a') and cf0(prev.meta['last'])=='連用' or (prev and has_tag(prev,'te')):return 'wa_neg'
        return 'wa' if ph else 'wa0'
    if L=='も':
        pu=ul(U[i-1]) if i>0 else ''
        if prev is not None and prev.kind=='v' and cf0(prev.meta['last'])=='連用' and not te_end(prev) and pred is not None and ulem(pred)=='為る':return 'mo_stem'
        if ph and re.fullmatch(r'(何|幾)(回|度|人|個|年|日|時間|分|枚|杯|冊|匹|台|つ|本|か月|ヶ月|ヵ月|カ月|週間|十)',ph):return 'mo_nan'
        if ph and any(q in ph for q in('何','誰','どこ','いつ','どれ','どちら','どっち','どの','どんな','いくつ','いくら')) and neg_after(U,i):return 'mo_neg'
        if prev and (prev.meta['hm']['p2']=='数詞' or re.search(r'[0-9０-９〇一二三四五六七八九十百千万数何幾](回|度|人|個|円|年|日|時間|分|枚|杯|冊|匹|台|つ|本)$',ph or '')) and not any(q in ph for q in('何',)):return 'mo_cnt'
        return 'mo'
    if L=='が':
        if p2=='接続助詞':return 'ga_but'
        if pred and (pl in LIKE_P or has_tag(pred,'tai','takat','taku','take') ) and pl not in('有る',): 
            if pl in('有る','居る') :return 'ga'
            return 'ga_obj'
        if pred and pl in('有る','居る','在る') and pred.kind=='v':return 'ga_exist'
        return 'ga'
    if L=='を':
        if pred and pl in PATH_V and not (has_tag(pred,'rareru') and False):return 'wo_path'
        return 'wo'
    if L=='に':
        if p2=='格助詞' or True:
            if prev is not None and prev.text in('ため','為'):return 'ni_tame'
            if ph and TIME_RE.search(ph):return 'ni_time'
            if prev and prev.kind in('v',) and cf0(prev.meta['last'])=='連用' and not has_tag(prev,'ta','te','mashi','nai') and pl in PURPOSE_V:return 'ni_purpose'
            if prev and prev.kind=='n' and prev.meta['last']['p3']=='サ変可能' and prev.meta['last']['p1']=='名詞' and pl in('行く','来る','帰る','戻る','出掛ける','通う') and ph not in ADV_NI:return 'ni_purpose'
            if pl in RESULT and pred.kind in('v',):return 'ni_result'
            if ph in PER_UNITS and nxt is not None and COUNT_RE.match(nxt.text):return 'ni_per'
            if prev is not None and (prev.kind=='na' or ph in ADV_NI) and ph:return 'ni_adv'
            if ph.endswith('ぶり'):return 'ni_adv'
            if pl=='掛かる' and any(x.kind=='n' and x.text in COST_N for x in U):return 'ni_cost'
            if pl in('行く','来る','帰る','戻る','着く','向かう','出掛ける','通う','入る','近づく','近付く','引っ越す','上がる','登る','上る','訪れる','移る','進む','走る','飛ぶ','寄る','立ち寄る','辿り着く','たどり着く','参る','降り立つ'):return 'ni_dest'
            if pl in('居る','有る','住む','座る','泊まる','勤める','残る','止まる','停まる','寝る','暮らす','働く','載る','生える','咲く','隠れる','集まる','並ぶ','置く','掛かる','付く','浮かぶ','映る','貼る','入れる','写る') :return 'ni_loc'
            if prev is not None and (ul(prev) in PLACE_DEM or ph in PLACE_DEM):return 'ni_loc'
            if pl in LOC_PASSIVE and not (prev is not None and is_person_unit(prev)):return 'ni_loc'
            if pl in CAUSE_V or (pl=='上げる' and any(x.text in('歓声','悲鳴','声','叫び','どよめき') for x in U)):return 'ni_cause'
            if pred and has_tag(pred,'rareru') and pred.kind=='v' and prev and is_person_unit(prev) and not (ph and TIME_RE.search(ph)):return 'ni_agent'
            if pl in TARGET:return 'ni_target'
            return 'ni_gen'
    if L=='へ':return 'he'
    if L=='で':
        if ph and re.search('('+'|'.join(MEANS)+')$',ph) and pl not in('有る','居る'):return 'de_means'
        if ph and any(ph.endswith(c) for c in CAUSE):return 'de_cause'
        if ph and re.search(r'(歳|才|時間|分|秒|週間|年間|日間|か月|ヶ月|日|年)$',ph) and re.search(r'[0-9０-９〇一二三四五六七八九十百千万]',ph):return 'de_time'
        if ph and re.search(r'([0-9０-９〇一二三四五六七八九十百千万]+|幾|何)(円|人|個|つ|匹|台|枚|冊|本|杯|回)$',ph):return 'de_total'
        if pred and pred.kind=='v':return 'de_place'
        return 'de_gen'
    if L=='と':
        plain_prev=prev is not None and prev.kind in('v','a','cop','x') and i>0 and U[i-1] is prev and any(x in fin(prev) for x in('dict','ta','nai','nakatta','adj_dict','adj_katta','adj_kunai','masu','mashita','masen','tai','takatta','cop','mashou','vol')) and not te_end(prev) and not (prev.kind=='cop' and prev.text in('で','に','な'))
        if p2=='接続助詞':
            # UniDic tags both the conditional と and the quoting と after a plain form as 接続助詞: the verb that follows tells them apart
            if plain_prev and pred is not None and pl in QUOTE_V and pred.kind in('v','x'):return 'to_quote'
            if plain_prev and (any(x in fin(prev) for x in('ta','nakatta','adj_katta','mashita','takatta')) or (prev.kind=='cop' and prev.text in('だった','でした')) or (prev.kind=='cop' and prev.text in('だ','です') and not (pi is not None and pi>0 and U[pi-1].kind=='na'))):return 'to_quote'
            return 'to_cond'
        if plain_prev:return 'to_quote'
        if prev and prev.text.endswith(('」','』')) or (i>0 and U[i-1].kind=='punct' and U[i-1].text in('」','』')):return 'to_quote'
        if pred and pl in QUOTE_V and pred.kind=='v':return 'to_quote'
        if prev and any(ph.endswith(x) for x in ('と思','と言')):return 'to_quote'
        if nxt is not None and nxt.kind=='v' and ni==i+1 and ulem(nxt)=='為る' and 'suru' not in nxt.meta and te_end(nxt):return 'to_as'
        if prev is not None and prev.ent and prev.ent[3]=='advto' and prev.kind in('n','adv','na'):return 'to_adv'
        if prev is not None and prev.text.endswith(('々','っと','りと','んと')) and prev.kind in('n','adv','na'):return 'to_adv'
        if nxt and nxt.kind in('n','adn') and not (pred and pl in JOINT_V and ph and ul(prev) in PERSON_LEM):return 'to_and'
        if pred and pl in JOINT_V:return 'to_with'
        return 'to_gen'
    if L=='から':return 'kara_because' if p2=='接続助詞' else 'kara_from'
    if L=='まで':return 'made'
    if L=='より':return 'yori'
    if L=='の':
        if p2=='準体助詞':
            if nxt and nxt.kind=='cop' and ul(nxt) in('だ','です') and nxt.text in('だ','です','だった','でした','でしょう','だろう','だっ','でし','なら'):return 'no_expl'
            if (nxt is None or (nxt.kind=='p' and nxt.meta['hm']['p2']=='終助詞')) and prev is not None and prev.kind in('v','a','cop'):return 'no_end'
            return 'no_nom'
        if p2=='終助詞':return 'no_end'
        return 'no_gen'
    if L=='か':
        if p2=='終助詞':return 'ka_q'
        if prev and any(q in ph for q in('何','誰','どこ','いつ','どれ')):return 'ka_some'
        return 'ka_some'
    if L=='な':
        if p2=='終助詞':
            if prev and prev.kind in('v',) and cf0(prev.meta['last']) in('終止','連体') and (nxt is None or nxt.kind=='punct'):return 'na_proh'
            return 'na_end'
    MAP={'だけ':'dake','しか':'shika','ばかり':'bakari','ほど':'hodo','くらい':'kurai','ぐらい':'kurai','ずつ':'zutsu','など':'nado','なんて':'nado','なんか':'nado',
         'さえ':'sae','こそ':'koso','や':'ya','たり':'tari','って':'tte','ながら':'nagara','つつ':'tsutsu','けれど':'kedo','けれども':'kedo','けど':'kedo','し':'shi',
         'て':'te_p','とも':'tomo','よ':'yo','ね':'ne','わ':'wa_end','ぞ':'zo','ぜ':'zo','さ':'sa','かしら':'kana','かな':'kana','もの':'mono','い':'sa','じゃん':'ne'}
    return MAP.get(L,'part_gen')

# ---------- copula / stray auxiliaries ----------
COP={'cop_desu':('is (polite)','です is the polite “to be”: A は B です = “A is B”. です is the only difference from the plain だ: it makes the sentence polite.'),
 'cop_da':('is (plain)','だ is the plain, casual “to be”: A は B だ = “A is B”. It is dropped after い-adjectives and verbs.'),
 'cop_desu_past':('was (polite)','でした = “was / were”: the polite past of です.'),
 'cop_da_past':('was (plain)','だった = “was / were”: the plain past of だ.'),
 'cop_darou':('probably / right?','でしょう / だろう = “probably …” (a guess), or “…, right?” when you expect the listener to agree.'),
 'cop_de':('is … and (で)','Here で is the て-form of だ: it links “is … and …”. With ある it forms である (formal “is”); with は + ない it forms ではない (“is not”).'),
 'cop_ni':('に (adverb / result)','に after a na-adjective or noun makes an adverb or a result: 静かに = quietly; 〜になる = become 〜.'),
 'cop_na':('な (links to a noun)','な links a na-adjective (or a noun, before ので / のに) to what follows: 静かな町 = a quiet town.'),
 'cop_nara':('if (なら)','なら = “if it is …” / “if that is the case …”: a conditional made from だ.'),
 'cop_ja':('じゃ (= では)','じゃ is the casual short form of では: じゃない = is not.'),
 'x_rashii':('seems / apparently','らしい after a word = “it seems / apparently …” (based on what you heard); after a noun it can mean “typical of”: 男らしい = manly.'),
 'x_other':('auxiliary','An auxiliary ending that adds a nuance to the word before it.')}
for k,(s,l) in COP.items(): addnote(k,'cop',s,l)
def cop_key(u):
    hm=u.meta['hm'];L=lem(hm);c=cf0(hm);cf=hm['cf'];txt=u.text
    if L=='です':
        if c=='意志':return 'cop_darou'
        if c=='連用' and any(lem(x)=='た' for x in u.meta['ms'][1:]):return 'cop_desu_past'
        return 'cop_desu'
    if L=='だ':
        if c=='意志':return 'cop_darou'
        if c=='連用':
            if cf.endswith('促音便'):return 'cop_da_past'
            if cf.endswith('ニ'):return 'cop_ni'
            if cf.endswith('融合'):return 'cop_ja'
            return 'cop_de'
        if c=='連体':return 'cop_na'
        if c=='仮定':return 'cop_nara'
        return 'cop_da'
    return 'x_other'
def part_spans(ms_,r2):
    chars=[u16(m['s']) for m in ms_]
    idxs=[sorted(ix) for _,ix in r2]
    allidx=[k for ix in idxs for k in ix]
    if allidx!=sorted(allidx) or len(set(allidx))!=len(allidx):return None
    first=allidx[0]
    # parts must be contiguous
    if allidx!=list(range(first,first+len(allidx))):return None
    stem=sum(chars[:first]);lens=[sum(chars[k] for k in ix) for ix in idxs]
    tail=sum(chars[first+len(allidx):])
    if tail:lens[-1]+=tail
    if stem+sum(lens)!=sum(chars):return None
    return (stem,lens)
def assign_forms(U):
    for u in U:
        ms_=u.meta['ms']
        if u.kind in('v','a'):
            hi=u.head-u.ms[0]
            hm=u.meta['hm'];base,tags=chain_tags(ms_,hi,u.kind)
            tix=list(chain_tags.last_ix)
            final=reduce(base,tags)
            u.meta['tags']=tags;u.meta['final']=final
            try:
                r2=reduce2(base,tags,tix,hi)
                assert [t for t,_ in r2]==final
                u.meta['pspan']=part_spans(ms_,r2)
            except Exception:
                u.meta['pspan']=None
            cls=verb_class_label(hm['ct']) if u.kind=='v' else ''
            at='@'+hm['ct'] if cls and any(t in final for t in('te','ta','mashita','mashite','naide')) else ''
            key='C:'+','.join(final)+at
            if key not in NOTES:
                parts=form_parts(final,cls,hm['ct'],lem(hm))
                short=' · '.join(p[0] for p in parts) if parts else ''
                addnote(key,'pred',short,'',parts)
            u.note=key
        elif u.kind=='cop':
            u.note=cop_key(u);u.meta['final']=['cop']
        elif u.kind=='x':
            L=lem(u.meta['hm'])
            if L=='らしい':u.note='x_rashii'
            else:
                base,tags=chain_tags(ms_,0,'v');final=reduce(base,tags)
                parts=form_parts(final,'',u.meta['hm']['ct'],L)
                key='X:'+L+':'+','.join(final)
                addnote(key,'pred',' · '.join(p[0] for p in parts),'',parts);u.note=key
            u.meta['final']=[]

# ---------- grammar patterns ----------
PAT={
 'te_iru':('～ている','～ている shows an action in progress (“is doing …”) or a state that continues after an action (“has done / is in the state of …”).'),
 'te_aru':('～てある','～てある describes a state that exists because someone did it on purpose: ドアが開けてある = the door has been opened (and is still open).'),
 'te_kuru':('～てくる','～てくる means the action or change comes toward you, begins, or is done and then you come back: 持ってくる = bring; 暖かくなってくる = it is getting warmer.'),
 'te_iku':('～ていく','～ていく means the action or change moves away from you or carries on into the future: 持っていく = take along; 増えていく = keeps increasing.'),
 'te_miru':('～てみる','～てみる = “try doing …” (to see what happens).'),
 'te_shimau':('～てしまう','～てしまう = “finish doing completely” or “end up doing” (often with regret). In casual speech it shortens to ちゃう / じゃう.'),
 'te_oku':('～ておく','～ておく = “do … in advance / for later”, or “leave it that way”.'),
 'te_kureru':('～てくれる','～てくれる = “(someone) does … for me / us”. The favour comes toward the speaker.'),
 'te_ageru':('～てあげる','～てあげる = “do … for (someone)”. The favour goes away from the speaker.'),
 'te_yaru':('～てやる','～てやる = “do … for (someone, casually)”, or “go ahead and …!”.'),
 'te_morau':('～てもらう','～てもらう = “get / have (someone) do … for me”: you receive a favour.'),
 'te_itadaku':('～ていただく','～ていただく is the humble form of ～てもらう: “receive the favour of (someone) doing …”.'),
 'te_kudasai':('～てください','～てください = “please do …”. For a softer request use ～ていただけませんか.'),
 'te_hoshii':('～てほしい','～てほしい = “I want (someone) to do …”.'),
 'temo':('～ても','～ても = “even if / even though …”.'),
 'temo_ii':('～てもいい','～てもいい = “it is OK to …”; with か, “may I …?”.'),
 'tewa_ikenai':('～てはいけない','～てはいけない / ～てはならない = “must not …”.'),
 'nakereba_naranai':('～なければならない','～なければならない = “must / have to …” (literally “if you don’t …, it won’t do”). ～なければいけない and ～なくてはならない mean the same.'),
 'nakutemo_ii':('～なくてもいい','～なくてもいい = “don’t have to …”.'),
 'naide_kudasai':('～ないでください','～ないでください = “please don’t …”.'),
 'koto_dekiru':('～ことができる','Verb (dictionary form) + ことができる = “can / be able to …”. Literally “the act of … is possible”.'),
 'koto_aru_ta':('～たことがある','Verb (past form) + ことがある = “have … before”: it talks about experience.'),
 'koto_aru':('～ことがある','Verb (dictionary form) + ことがある = “it sometimes happens that …”.'),
 'koto_ni_suru':('～ことにする','Verb + ことにする = “decide to …”. (～ことにした = “decided to …”.)'),
 'koto_ni_naru':('～ことになる','Verb + ことになる = “it has been decided / it turns out that …”.'),
 'you_ni_naru':('～ようになる','Verb + ようになる = “come to … / get to the point where …”.'),
 'you_ni_suru':('～ようにする','Verb + ようにする = “make an effort to … / make sure to …”.'),
 'you_ni_so':('～ように','～ように after a verb = “so that … / in such a way that …”, or a wish: “I hope that …”.'),
 'you_ni_like':('Nのように','A のように B = “B like A / B as A does” (a comparison).'),
 'you_da':('ようだ / ような','ようだ / ような / ように = “looks like / seems / as if / like”: a judgement based on what you see or hear.'),
 'tame_ni':('～ために','～ために = “in order to …” (purpose) after a verb, or “because of / for the sake of …” after a noun + の.'),
 'kamoshirenai':('～かもしれない','～かもしれない = “might / may / perhaps”. (Literally “I can’t know whether it is …”.)'),
 'sou_look':('～そう (looks like)','A stem or adjective stem + そう = “looks like / seems about to …”: a judgement from appearance.'),
 'sou_hear':('～そうだ (I hear)','Plain form + そうだ = “I hear that … / they say …” (hearsay).'),
 'hazu':('～はず','～はずだ = “should be / is expected to be …”.'),
 'tsumori':('～つもり','～つもりだ = “intend to …”.'),
 'hou_ga_ii':('～ほうがいい','Verb (past form or ない form) + ほうがいい = “had better / it is better to …”.'),
 'sugiru':('～すぎる','Stem + すぎる = “do … too much”.'),
 'hajimeru':('～始める','Stem + 始める = “begin to …”.'),
 'tsuzukeru':('～続ける','Stem + 続ける = “keep on …ing”.'),
 'owaru':('～終わる','Stem + 終わる = “finish …ing”.'),
 'dasu':('～出す','Stem + 出す = “start to … suddenly”, “burst out …ing”.'),
 'wasureru':('～忘れる','Stem + 忘れる = “forget to …”.'),
 'tekara':('～てから','～てから = “after doing …”.'),
 'node':('～ので','～ので = “because / so …”: a reason, stated more softly and objectively than から.'),
 'noni':('～のに','～のに = “even though … / although …” (also “in order to …” or “when …”).'),
 'to_iu':('～という','X という Y = “a Y called X / a Y that says X”: it introduces a name, a quote or an explanation.'),
 'to_shite':('～として','N として = “as N / in the role of N”.'),
 'ni_tsuite':('～について','N について = “about / concerning N”.'),
 'ni_yotte':('～によって','～によって = “by (means of) / depending on / due to …”.'),
 'ni_taishite':('～に対して','～に対して = “toward / against / in contrast to …”.'),
 'ni_totte':('～にとって','N にとって = “for N / from N’s point of view”.'),
 'ni_oite':('～において','～において = “in / at / on (formal)”.'),
 'masen_ka':('～ませんか','～ませんか = “won’t you …?”: a polite invitation or offer.'),
 'mashou_ka':('～ましょうか','～ましょうか = “shall I / shall we …?”.'),
 'dewa_nai':('～ではない','～ではない / ～じゃない = “is not …”: the negative of だ / です.'),
 'demo_conj':('でも','At the start of a sentence, でも = “but / however”.'),
 'demo_even':('Nでも','N でも = “even N”, or “N or something” (a mild suggestion).'),
 'ku_naru':('～くなる','い-adjective (く form) + なる = “become …”: 寒くなる = get cold.'),
 'ku_suru':('～くする','い-adjective (く form) + する = “make it …”: 小さくする = make it small.'),
 'rel_clause':('describes the noun','The part before a noun describes it: {w}{n} = “the {n} that …”. Japanese puts the description first, where English would say “that / who / which” after the noun.'),
 'rel_formal':('turns a clause into a noun','{n} after a verb or adjective (こと, の, もの, ところ, とき …) lets the whole clause act as a noun: {w}{n} = “the fact / act / time that …”.'),
 'bakari_ta':('～たばかり','Verb (past form) + ばかり = “just did …”: something has only just happened. (～たばかりだ / ～たばかりの = “has just …”.)'),
 'de_aru':('～である','である = the formal, written “is” (plain style): 雄弁である = “is eloquent”. です is the spoken polite form.'),
 'no_da':('～のだ / ～んです','Plain form + のだ / んです explains or gives the background (“it is that …”). In speech it is very common.'),
}
SWALLOW={'node','noni','no_da','kamoshirenai','tame_ni','you_ni_so','you_ni_like','you_ni_naru','you_ni_suru','you_da','to_iu','to_shite','ni_tsuite','ni_yotte','ni_taishite','ni_totte','ni_oite','koto_dekiru','koto_aru','koto_aru_ta','koto_ni_suru','koto_ni_naru','tekara','temo','temo_ii','tewa_ikenai','masen_ka','mashou_ka','dewa_nai','demo_conj','demo_even','bakari_ta','de_aru','nakereba_naranai','nakutemo_ii','naide_kudasai','hou_ga_ii','sou_look','sou_hear','hazu','tsumori'}
for k,(s,l) in PAT.items(): addnote('P:'+k,'pat',s,l); NOTES['P:'+k]['sw']=1 if k in SWALLOW else 0
PAT['to_iu_hear']=('～という (at the end)','Plain form + という at the end of a sentence = “it is said that … / I hear that …”: the writer reports what someone said or what is known.')
PAT['tame_no']=('～ための','A ための B = “B for (the purpose of) A”: ための links a purpose to the noun that follows. 守るための事業 = a project for protecting.')
PAT['ni_kanshite']=('～に関して / ～に関する','N に関して / N に関する = “about / concerning / regarding N” (a little more formal than について).')
PAT['ni_kurabete']=('～に比べて','N に比べて = “compared to N”.')
PAT['ni_motozuite']=('～に基づいて','N に基づいて / に基づく = “based on N”.')
PAT['ni_tomonatte']=('～に伴って','N に伴って / に伴う = “along with / as N happens”: two things change together.')
PAT['ni_oujite']=('～に応じて','N に応じて = “in accordance with / depending on N”.')
PAT['ni_kuwaete']=('～に加えて','N に加えて = “in addition to N”.')
PAT['ni_sotte']=('～に沿って','N に沿って = “along / in line with N”: following a river, a plan or a rule.')
PAT['ni_watatte']=('～にわたって','N にわたって = “over / throughout / across N”: a span of time, space or range.')
PAT['ni_mukete']=('～に向けて','N に向けて = “toward / aimed at / in preparation for N”.')
PAT['ni_yoru']=('～による','N による N2 = “N2 caused by / by means of N”. (Also によって = “by / depending on / due to”.)')
PAT['ni_yoru_to']=('～によると','N によると = “according to N”: it names the source of the information.')
PAT['ni_chigainai']=('～に違いない','A に違いない = “must be A / there is no doubt that …”: a strong conclusion.')
PAT['ni_mo_kakawarazu']=('～にもかかわらず','N にもかかわらず = “in spite of / despite N”.')
PAT['tewa_dou']=('～てはどうですか','V-て + はどうですか / はどうでしょう = “how about …ing?”, “why don’t you …?”: a gentle suggestion. (Literally “as for doing …, how is it?”)')
PAT['wo_tooshite']=('～を通して / ～を通じて','N を通して / を通じて = “through / by means of / throughout N”.')
for k in('tewa_dou','to_iu_hear','tame_no','ni_kanshite','ni_kurabete','ni_motozuite','ni_tomonatte','ni_oujite','ni_kuwaete','ni_sotte','ni_watatte','ni_mukete','ni_yoru','ni_yoru_to','ni_chigainai','ni_mo_kakawarazu','wo_tooshite'):
    addnote('P:'+k,'pat',PAT[k][0],PAT[k][1]);NOTES['P:'+k]['sw']=1
NI_TE={'付く':'ni_tsuite','就く':'ni_tsuite','つく':'ni_tsuite','つい':'ni_tsuite','対する':'ni_taishite','因る':'ni_yotte','取る':'ni_totte','於く':'ni_oite','置く':'ni_oite','関する':'ni_kanshite','比べる':'ni_kurabete','基づく':'ni_motozuite','伴う':'ni_tomonatte','応ずる':'ni_oujite','応じる':'ni_oujite','加える':'ni_kuwaete','沿う':'ni_sotte','渡る':'ni_watatte','向ける':'ni_mukete'}
NI_ANY={'関する':'ni_kanshite','対する':'ni_taishite','基づく':'ni_motozuite','伴う':'ni_tomonatte','沿う':'ni_sotte','比べる':'ni_kurabete'}
def fin(u):return u.meta.get('final') or []
def isform(u,*f):return u.kind in('v','a','cop','x') and any(x in fin(u) for x in f)
def te_end(u):return u.kind in('v','a') and any(x in fin(u) for x in('te','mashite','cha'))
def lemma_in(u,s):return u.kind in('v','a','n','na','x') and ul(u) in s
def add_pat(U,start,end,key):
    U[start].pats=(U[start].pats or [])+[(key,start,end)]
def detect_patterns(U):
    n=len(U)
    def nxt(i,k=1):
        j=i;c=0
        while c<k:
            j+=1
            while j<n and U[j].kind=='punct':j+=1
            if j>=n:return None
            c+=1
        return j
    def adjacent(i,j):  # no punctuation between
        return all(U[k].kind!='punct' for k in range(i+1,j))
    for i,u in enumerate(U):
        if u.kind=='punct':continue
        j=nxt(i)
        # --- te-form + helper verb ---
        if te_end(u) and j is not None and adjacent(i,j):
            v=U[j]
            if v.kind=='v' and v.aux and ul(v)=='行く' and v.text.startswith('いけ'):
                if u.text.endswith(('ちゃ','じゃ')):add_pat(U,i,j+1,'tewa_ikenai')
            elif v.kind=='v' and v.aux:
                key={'居る':'te_iru','有る':'te_aru','来る':'te_kuru','行く':'te_iku','見る':'te_miru','仕舞う':'te_shimau','置く':'te_oku','呉れる':'te_kureru','上げる':'te_ageru','遣る':'te_yaru','貰う':'te_morau','頂く':'te_itadaku','下さる':'te_kudasai'}.get(ul(v))
                if key:add_pat(U,i,j+1,key)
            elif v.kind=='a' and ul(v)=='欲しい':add_pat(U,i,j+1,'te_hoshii')
            elif v.kind=='p' and ul(v)=='から' and v.meta['hm']['p2']=='格助詞':add_pat(U,i,j+1,'tekara')
            elif v.kind=='p' and ul(v)=='も':
                k2=nxt(j)
                if k2 is not None and U[k2].kind in('a','v') and ul(U[k2]) in('良い','好い','宜しい','構う'):add_pat(U,i,k2+1,'temo_ii')
                else:add_pat(U,i,j+1,'temo')
            elif v.kind=='p' and ul(v)=='は':
                k2=nxt(j)
                if k2 is not None and U[k2].kind in('a','v') and ul(U[k2]) in('いけない','成る','為る','駄目','ならない') or (k2 is not None and U[k2].kind in('v','a') and U[k2].text.startswith(('いけ','なら','ならな','なりま','だめ'))):
                    add_pat(U,i,k2+1,'tewa_ikenai')
                elif k2 is not None and U[k2].kind=='adv' and U[k2].text in('どう','いかが'):
                    k3=nxt(k2)
                    add_pat(U,i,(k3+1) if (k3 is not None and U[k3].kind=='cop') else (k2+1),'tewa_dou')
        # --- negative te / ba + naranai ---
        if u.kind in('v','a') and u.text.endswith(('なくちゃ','なくっちゃ')) and j is not None and adjacent(i,j) and U[j].kind in('v','a','n','na') and U[j].text.startswith(('いけ','なら','だめ','ダメ','駄目')):
            add_pat(U,i,j+1,'nakereba_naranai')
        if isform(u,'nakereba','nake') and j is not None and U[j].kind in('n','na') and ul(U[j])=='駄目':add_pat(U,i,j+1,'nakereba_naranai')
        if isform(u,'nakereba','nake') and j is not None and U[j].kind=='v' and ul(U[j])=='成る' and any(x in fin(U[j]) for x in('nai','masen','nakatta','masen_deshita')):
            add_pat(U,i,j+1,'nakereba_naranai')
        if isform(u,'nakereba','nake') and j is not None and U[j].kind in('v','a') and U[j].text.startswith(('いけ',)):
            add_pat(U,i,j+1,'nakereba_naranai')
        if isform(u,'nakute') and j is not None and U[j].kind=='p' and ul(U[j])=='は':
            k2=nxt(j)
            if k2 is not None and U[k2].kind in('v','a') and (ul(U[k2])=='成る' or U[k2].text.startswith('いけ')):add_pat(U,i,k2+1,'nakereba_naranai')
        if isform(u,'nakute') and j is not None and U[j].kind=='p' and ul(U[j])=='も':
            k2=nxt(j)
            if k2 is not None and U[k2].kind in('a','v') and ul(U[k2]) in('良い','好い'):add_pat(U,i,k2+1,'nakutemo_ii')
        if isform(u,'naide') and j is not None and U[j].kind=='v' and U[j].aux and ul(U[j])=='下さる':add_pat(U,i,j+1,'naide_kudasai')
        # --- こと patterns ---
        if u.kind=='n' and ul(u)=='事' and i>0:
            p=U[i-1] if U[i-1].kind!='punct' else None
            j1=nxt(i)
            if p is not None and j1 is not None and U[j1].kind=='p' and ul(U[j1]) in('が','に'):
                j2=nxt(j1)
                if j2 is not None and U[j2].kind in('v','a'):
                    L2=ul(U[j2])
                    if ul(U[j1])=='が' and L2=='出来る':add_pat(U,i-1,j2+1,'koto_dekiru')
                    elif ul(U[j1])=='が' and L2=='有る':add_pat(U,i-1,j2+1,'koto_aru_ta' if 'ta' in fin(p) else 'koto_aru')
                    elif ul(U[j1])=='に' and L2=='為る':add_pat(U,i-1,j2+1,'koto_ni_suru')
                    elif ul(U[j1])=='に' and L2=='成る':add_pat(U,i-1,j2+1,'koto_ni_naru')
        # --- よう patterns ---
        if u.kind=='na' and u.text in('よう','様') and ul(u)=='様':
            j1=nxt(i)
            prev=U[i-1] if i>0 and U[i-1].kind!='punct' else None
            if j1 is not None and U[j1].kind=='cop' and U[j1].text in('に','な','だ','です','だった','でした','では','で'):
                j2=nxt(j1)
                if U[j1].text=='に' and j2 is not None and U[j2].kind=='v' and ul(U[j2])=='成る':add_pat(U,i,j2+1,'you_ni_naru')
                elif U[j1].text=='に' and j2 is not None and U[j2].kind=='v' and ul(U[j2])=='為る':add_pat(U,i,j2+1,'you_ni_suru')
                elif U[j1].text=='に' and prev is not None and prev.kind=='p' and ul(prev)=='の':add_pat(U,i-1,j1+1,'you_ni_like')
                elif U[j1].text=='に' and prev is not None and prev.kind in('v','a'):add_pat(U,i-1,j1+1,'you_ni_so')
                else:add_pat(U,i,j1+1,'you_da')
        # --- ため ---
        if u.kind=='n' and ul(u)=='為' and u.text=='ため':
            j1=nxt(i)
            if j1 is not None and U[j1].kind=='p' and ul(U[j1])=='に':
                s=i-1 if i>0 and U[i-1].kind!='punct' else i
                add_pat(U,s,j1+1,'tame_ni')
            elif j1 is not None and U[j1].kind=='p' and ul(U[j1])=='の' and adjacent(i,j1) and i>0 and U[i-1].kind in('v','a','n'):
                add_pat(U,i-1,j1+1,'tame_no')
        # --- かもしれない ---
        if u.kind=='p' and ul(u)=='か' and j is not None and U[j].kind=='p' and ul(U[j])=='も':
            j2=nxt(j)
            if j2 is not None and U[j2].kind=='v' and ul(U[j2])=='知れる':add_pat(U,i,j2+1,'kamoshirenai')
        # --- そう ---
        if u.kind=='n' and u.text=='そう' and '伝聞' in u.meta['hm']['lemma']:
            j1=nxt(i);prev=U[i-1] if i>0 and U[i-1].kind!='punct' else None
            if j1 is not None and U[j1].kind=='cop' and prev is not None:add_pat(U,i-1,j1+1,'sou_hear')
        if u.kind=='na' and u.text=='そう':
            j1=nxt(i);prev=U[i-1] if i>0 and U[i-1].kind!='punct' else None
            if j1 is not None and U[j1].kind=='cop':
                hear=prev is not None and prev.kind in('v','a','cop') and any(x in fin(prev) for x in('dict','ta','nai','nakatta','masu','adj_dict','adj_katta','adj_kunai'))
                if hear and prev.kind!='cop' and cf0(prev.meta['last']) in('終止','連体'):add_pat(U,i-1,j1+1,'sou_hear')
                elif prev is not None:add_pat(U,i-1,j1+1,'sou_look')
        # --- はず/つもり ---
        if u.kind=='n' and ul(u)=='筈' and j is not None and U[j].kind=='cop':add_pat(U,max(i-1,0) if i>0 and U[i-1].kind!='punct' else i,j+1,'hazu')
        if u.kind=='n' and ul(u)=='積もり' and u.text in('つもり','積もり') and j is not None and U[j].kind=='cop':add_pat(U,i,j+1,'tsumori')
        # --- ほうがいい ---
        if u.kind=='n' and ul(u) in('方',) and u.text in('方','ほう') and j is not None and U[j].kind=='p' and ul(U[j])=='が':
            j2=nxt(j)
            if j2 is not None and U[j2].kind=='a' and ul(U[j2]) in('良い','好い'):
                s=i-1 if i>0 and U[i-1].kind!='punct' and ('ta' in fin(U[i-1]) or 'nai' in fin(U[i-1]) or 'dict' in fin(U[i-1])) else i
                add_pat(U,s,j2+1,'hou_ga_ii')
        # --- verb stem + helper ---
        if u.kind=='v' and u.aux is False and i>0:
            pass
        if u.kind=='v' and i>0 and ul(u) in('過ぎる','始める','続ける','終わる','出す','忘れる') and U[i-1].kind in('v','a') and cf0(U[i-1].meta['last'])=='連用' and not te_end(U[i-1]) and adjacent(i-1,i):
            key={'過ぎる':'sugiru','始める':'hajimeru','続ける':'tsuzukeru','終わる':'owaru','出す':'dasu','忘れる':'wasureru'}[ul(u)]
            add_pat(U,i-1,i+1,key)
        if u.kind=='a' and i>0 and False:pass
        if u.kind=='p' and ul(u)=='ばかり' and i>0 and U[i-1].kind in('v','a') and 'ta' in fin(U[i-1]) and adjacent(i-1,i):add_pat(U,i-1,i+1,'bakari_ta')
        # --- ので / のに / のだ ---
        if u.kind=='p' and ul(u)=='の' and u.meta['hm']['p2']=='準体助詞' and j is not None:
            v=U[j]
            if v.kind=='cop' and v.text=='で' :
                j2=nxt(j)
                if j2 is None or not (U[j2].kind in('v','a') and ul(U[j2]) in('有る','無い','ない')) and not (U[j2].kind=='p' and ul(U[j2]) in('は','も')):
                    add_pat(U,i,j+1,'node')
            elif v.kind=='p' and ul(v)=='に' and v.meta['hm']['p2']=='格助詞':
                add_pat(U,i,j+1,'noni')
            elif v.kind=='cop' and ul(v) in('だ','です'):
                add_pat(U,i,j+1,'no_da')
        # --- という etc ---
        if u.kind=='p' and ul(u)=='と' and u.meta['hm']['p2']=='格助詞' and j is not None:
            v=U[j]
            if v.kind=='v' and ul(v)=='言う' and v.meta['hm']['cf'].startswith(('連体','終止')) and v.text in('いう','言う') and adjacent(i,j):
                k3=nxt(j)
                hear=(k3 is None) and i>0 and U[i-1].kind in('v','a','cop') and adjacent(i-1,i)
                add_pat(U,i,j+1,'to_iu_hear' if hear else 'to_iu')
            elif v.kind=='v' and ul(v)=='為る' and te_end(v) and 'suru' not in v.meta and adjacent(i,j):add_pat(U,i,j+1,'to_shite')
        if u.kind=='p' and ul(u)=='に' and u.meta['hm']['p2']=='格助詞' and j is not None:
            v=U[j]
            if v.kind=='v' and adjacent(i,j) and 'suru' not in v.meta and not v.aux:
                L2=ul(v);key=NI_TE.get(L2) if te_end(v) else NI_ANY.get(L2)
                if L2=='因る' and not te_end(v):
                    k2=nxt(j)
                    if k2 is not None and U[k2].kind=='p' and ul(U[k2])=='と':add_pat(U,i,k2+1,'ni_yoru_to');key=None
                    else:key='ni_yoru'
                if key:add_pat(U,i,j+1,key)
            elif v.kind=='n' and ul(v)=='違い' and adjacent(i,j):
                k2=nxt(j)
                if k2 is not None and U[k2].kind=='a' and ul(U[k2]) in('無い','ない'):add_pat(U,i,k2+1,'ni_chigainai')
            elif v.kind=='p' and ul(v)=='も' and adjacent(i,j):
                k2=nxt(j)
                if k2 is not None and U[k2].kind=='v' and ul(U[k2])=='関わる' and any(x in fin(U[k2]) for x in('zu','nai','neg')) or (k2 is not None and U[k2].kind=='v' and ul(U[k2])=='関わる' and U[k2].text.endswith('ず')):add_pat(U,i,k2+1,'ni_mo_kakawarazu')
        if u.kind=='p' and ul(u)=='を' and j is not None:
            v=U[j]
            if v.kind=='v' and te_end(v) and adjacent(i,j) and 'suru' not in v.meta and ul(v) in('通す','通ずる','通じる') :add_pat(U,i,j+1,'wo_tooshite')
        # --- ませんか / ましょうか ---
        if u.kind=='p' and ul(u)=='か' and u.meta['hm']['p2']=='終助詞' and i>0 and U[i-1].kind=='v':
            f=fin(U[i-1])
            if 'masen' in f and f[-1]=='masen':add_pat(U,i-1,i+1,'masen_ka')
            elif 'mashou' in f:add_pat(U,i-1,i+1,'mashou_ka')
        # --- ではない ---
        if u.kind=='cop' and u.text=='で' and j is not None and U[j].kind=='p' and ul(U[j])=='は':
            j2=nxt(j)
            if j2 is not None and U[j2].kind in('a','v') and (ul(U[j2]) in('無い','ない') or U[j2].text.startswith('あり')) and (ul(U[j2])!='有る' or 'masen' in fin(U[j2])):add_pat(U,i,j2+1,'dewa_nai')
        if u.kind=='cop' and u.text=='じゃ' and j is not None and U[j].kind in('a','v') and ul(U[j]) in('無い','ない'):add_pat(U,i,j+1,'dewa_nai')
        if u.kind=='cop' and u.text=='で' and j is not None and U[j].kind=='v' and ul(U[j])=='有る' and adjacent(i,j):add_pat(U,i,j+1,'de_aru')
        # --- でも ---
        if u.kind=='p' and ul(u)=='で' and j is not None and U[j].kind=='p' and ul(U[j])=='も' and u.meta['hm']['p2']=='格助詞':
            first=all(U[k].kind=='punct' for k in range(0,i))
            if first:add_pat(U,i,j+1,'demo_conj')
            elif i>0 and U[i-1].kind in('n',) :add_pat(U,i,j+1,'demo_even')
        # --- adjective ku + naru/suru ---
        if u.kind=='a' and 'adj_ku' in fin(u)[:1] and j is not None and U[j].kind=='v' and adjacent(i,j):
            if ul(U[j])=='成る':add_pat(U,i,j+1,'ku_naru')
            elif ul(U[j])=='為る':add_pat(U,i,j+1,'ku_suru')
        # --- relative clauses ---
        if u.kind in('v','a') and j is not None and U[j].kind=='n' and adjacent(i,j) and '伝聞' not in U[j].meta['hm']['lemma'] and cf0(u.meta['last']) in('連体','終止') and not te_end(u) and ('dict' in fin(u) or 'ta' in fin(u) or 'nai' in fin(u) or 'adj_dict' in fin(u) or 'masu' in fin(u) or 'nakatta' in fin(u) or 'adj_katta' in fin(u) or 'tai' in fin(u) or 'rareru' in fin(u) or 'saseru' in fin(u) or 'teru' in fin(u)):
            nm=U[j].meta['hm']
            # an adjective right before a noun is plain description, so only clauses (verbs, or adjectives that carry their own subject) get a note
            if u.kind=='v':
                formal=ul(U[j]) in('事','物','所','時','筈','積もり','訳','様','方','為','間','内','中','後','前') and U[j].text in('こと','もの','ところ','とき','はず','つもり','わけ','よう','ほう','ため','あいだ','うち','あと','まえ','事','物','所','時','為','間','内')
                key='rel_formal' if (ul(U[j]) in('事','物','所','時','筈','積もり','訳') and U[j].text in('こと','もの','ところ','とき','はず','つもり','わけ','事','物','所','時')) else 'rel_clause'
                add_pat(U,i,j+1,key)
    return U
for u_ in []:pass

# ---------- chunks (sentence structure strip) ----------
CH_LABELS={ # label key -> (display, category)
 'topic':('topic','top'),'also':('also','top'),'subject':('subject','subj'),'object':('object','obj'),'time':('time','rel'),'place':('place','rel'),'destination':('destination','rel'),
 'target':('target','rel'),'result':('result','rel'),'purpose':('purpose','rel'),'doer':('doer','rel'),'direction':('direction','rel'),'means':('means','rel'),'cause':('cause','rel'),
 'amount':('amount','rel'),'together with':('together with','rel'),'and':('and','rel'),'quote':('quote','rel'),'from':('from','rel'),'until':('until','rel'),'than':('than','rel'),'path':('path','obj'),
 'verb':('verb','pred'),'adjective':('adjective','pred'),'is':('is …','pred'),'adverb':('adverb','adv'),'connector':('connector','cnj'),'exclamation':('exclamation','end'),
 'because':('because','cnj'),'but':('but','cnj'),'while':('while','cnj'),'when / if':('when / if','cnj'),'and also':('and also','cnj'),'examples':('examples','cnj'),'question':('question','qst'),'as':('as','rel'),'frequency':('frequency','rel'),'manner':('manner','rel'),
}
CH_LABELS.update({'quote':('quote','rel'),'hearsay':('they say','pred'),'none':('none','top'),'suggestion':('suggestion','pred'),'duration':('duration','rel'),'about':('about','rel'),'according to':('according to','rel'),'despite':('despite','rel'),'compared to':('compared to','rel'),'based on':('based on','rel'),'along with':('along with','rel'),'depending on':('depending on','rel'),'in addition to':('in addition to','rel'),'along':('along','rel'),'throughout':('throughout','rel'),'toward':('toward','rel'),'by':('by','rel'),'for':('for','rel'),'at (formal)':('at (formal)','rel'),'through':('through','rel'),'must be':('must be','pred')})
PAT_CHUNK={'ni_tsuite':'about','ni_taishite':'toward','ni_yotte':'by','ni_totte':'for','ni_oite':'at (formal)','ni_kanshite':'about','ni_kurabete':'compared to','ni_motozuite':'based on','ni_tomonatte':'along with','ni_oujite':'depending on','ni_kuwaete':'in addition to','ni_sotte':'along','ni_watatte':'throughout','ni_mukete':'toward','ni_yoru':'by','ni_yoru_to':'according to','ni_chigainai':'must be','ni_mo_kakawarazu':'despite','wo_tooshite':'through'}
PRED_PATS={'nakereba_naranai','nakutemo_ii','temo_ii','tewa_ikenai','naide_kudasai','tewa_dou'}
CLOSERS={'top','subj','obj','rel'}
def role_cat(key):return NOTES['R:'+key]['cat']
def build_chunks(U):
    n=len(U);chunks=[];last=0
    def emit_small(a,b):
        for k in range(a,b):
            u=U[k]
            if u.kind=='adv':chunks.append((k,k+1,'adverb'))
            elif u.kind=='cj':chunks.append((k,k+1,'connector'))
            elif u.kind=='int':chunks.append((k,k+1,'exclamation'))
            elif u.kind=='n' and u.meta['hm']['p3']=='副詞可能' and (k+1>=n or U[k+1].kind!='p') and (TIME_RE.search(u.text) or u.text in TIME_WORDS):chunks.append((k,k+1,'time'))
            elif u.kind=='n' and (k+1>=n or U[k+1].kind not in('p','n')) and (u.meta['hm']['p2']=='数詞' or u.text in('半日','半年','半月','終日')) and not (k>0 and U[k-1].kind=='n') and len(u.text)>1:
                lab='frequency' if re.search('[回度]$',u.text) else ('duration' if (re.search('(年|か月|ヶ月|ヵ月|週間|日間|時間|分間|秒間|年間|晩|泊|ぶり)$',u.text) or u.text in('半日','半年','半月','終日')) else 'amount')
                chunks.append((k,k+1,lab))
    def widen(st,lo):
        # a pattern that starts before the chunk and runs into it pulls the chunk start back to the pattern start
        again=True
        while again:
            again=False
            for k in range(max(lo,st-8),st):
                for (pk,ps,pe) in (U[k].pats or []):
                    if ps<st<pe and ps>=lo and pk not in('rel_clause','rel_formal'):st=ps;again=True
        return st
    def pred_end(i):
        u=U[i]
        for (pk,ps,pe) in (u.pats or []):
            if pk in PRED_PATS and pe-1>i:return False
        if i>0:
            for (pk,ps,pe) in (U[i-1].pats or []):
                if pk=='to_iu' and pe==i+1:return False
        j0=i+1
        while j0<n and U[j0].kind=='punct' and U[j0].text in('、',','):j0+=1
        if j0<n and any(pk=='to_iu' and ps==j0 for (pk,ps,pe) in (U[j0].pats or [])):return False
        if u.kind=='cop' and cf0(u.meta['last']) not in('終止','意志') and not (cf0(u.meta['last'])=='連用' and u.meta['last']['cf'].endswith('促音便')) and u.text not in('だった','でした'):return False
        j=i+1
        while j<n and U[j].kind=='punct' and not any(ch in SENT_END for ch in U[j].text) and U[j].text in('、',','):j+=1
        if j>=n:return True
        v=U[j]
        if U[i+1].kind=='punct' if i+1<n else True:
            pass
        adjacent=(j==i+1)
        if adjacent and v.kind in('v','a','x') and (v.aux or v.kind=='x'):return False
        if adjacent and v.kind=='n':return False
        if adjacent and v.kind=='p' and (ul(v)=='の' and v.meta['hm']['p2']=='準体助詞'):
            j2=next_nonpunct(U,j)
            if j2 is not None and (U[j2].kind=='cop' or (U[j2].kind=='p' and U[j2].meta['hm']['p2'] in('格助詞','係助詞','副助詞'))):return False
            # a sentence-final の (…のよ, …の？) stays with the predicate
        if adjacent and v.kind=='cop' and cf0(v.meta['last']) in('終止','連体') and v.text in('な',):return False
        if v.kind in('n','adn') and u.kind in('v','a') and cf0(u.meta['last'])=='連体' and not te_end(u) and not any(ch in SENT_END for k2 in range(i+1,j) for ch in U[k2].text):
            # an attributive clause or adjective: the phrase it modifies runs on (across commas) until a particle closes it
            k3=j
            while k3<n and (U[k3].kind in('n','adn','na') or (U[k3].kind=='p' and ul(U[k3])=='の') or (U[k3].kind=='punct' and U[k3].text in('、',','))):k3+=1
            if k3<n and U[k3].kind=='p' and U[k3].note and U[k3].note.startswith('R:') and role_cat(U[k3].note[2:]) in CLOSERS:return False
        return True
    i=0
    while i<n:
        u=U[i]
        if u.kind=='punct':i+=1;continue
        if u.kind=='p' and u.pats:
            pc=[(pk,ps,pe) for (pk,ps,pe) in u.pats if pk in PAT_CHUNK]
            if pc:
                pk,ps,pe=pc[0]
                st=widen(max(last,i-u.hl),last) if u.hl else i
                if pk=='ni_chigainai':st=widen(st,last)
                emit_small(last,st)
                chunks.append((st,pe,CH_LABELS[PAT_CHUNK[pk]][0] if False else PAT_CHUNK[pk]));last=pe;i=pe;continue
        if u.kind=='p' and u.note and u.note.startswith('R:'):
            key=u.note[2:];cat=role_cat(key)
            bq=(key=='to_quote' and i>0 and U[i-1].kind=='punct' and U[i-1].text in('」','』') and u.hl>0)
            if (cat in CLOSERS and key not in('to_quote','to_cond') and u.hl>0) or bq:
                st=(i-u.hl) if bq else widen(max(last,i-u.hl),last);end=i+1
                while end<n and U[end].kind=='p' and U[end].note and U[end].note[2:] in('wa','wa_c','mo','mo_neg','mo_cnt','mo','wa0','wa_neg') :end+=1
                if key=='to_as':
                    for (pk,ps,pe) in (u.pats or []):
                        if pk=='to_shite':end=max(end,pe)
                emit_small(last,st)
                chunks.append((st,end,T.ROLE[key][1] or 'topic'));last=end;i=end;continue
        if u.kind=='cop' and u.note=='cop_ni' and u.hl>0 and not any(pk in PAT_CHUNK for (pk,ps,pe) in (u.pats or [])):
            st=widen(max(last,i-u.hl),last);end=i+1
            pj_=next_pred(U,i);pl_=ulem(U[pj_]) if pj_ is not None else ''
            emit_small(last,st);chunks.append((st,end,'result' if pl_ in('成る','為る') else 'adverb'));last=end;i=end;continue
        if u.kind in('v','a','cop','x') and pred_end(i):
            # extend start over the predicate run (te-form + helper verbs, noun + copula)
            st=i
            while st-1>=last and U[st-1].kind in('v','a','x') and (U[st].aux or U[st].kind=='x') and U[st-1].kind!='punct':st-=1
            if u.kind=='cop':
                k=phrase_len(U,i) if True else 0
                st=widen(max(last,i-k),last)
                if i>0 and U[i-1].kind=='p' and U[i-1].note=='R:no_expl':
                    st=i-1
                    while st-1>=last and U[st-1].kind in('v','a','cop','x'):st-=1
                # a noun directly before です / だ belongs to the predicate
            end=i+1
            lab={'v':'verb','a':'adjective','cop':'is','x':'verb'}[u.kind]
            while end<n and U[end].kind=='p' and U[end].note and U[end].note.startswith('R:') and role_cat(U[end].note[2:]) in('end','qst','cnj') :
                rk=U[end].note[2:]
                if role_cat(rk)=='cnj':lab=T.ROLE[rk][1] if T.ROLE[rk][1] in CH_LABELS else lab
                elif rk=='ka_q':lab=lab
                end+=1
            if end+1<n and U[end].kind=='p' and any(pk=='to_iu_hear' for (pk,ps,pe) in (U[end].pats or [])):
                end+=2;lab='hearsay'
            elif end<n and U[end].kind=='p' and U[end].note=='R:to_quote':
                end+=1;lab='quote';st=last
                while st<i and U[st].kind=='punct':st+=1
            st=widen(st,last)
            if U[st].kind=='p' and any(pk=='kamoshirenai' and ps==st for (pk,ps,pe) in (U[st].pats or [])):
                st0=st
                while st-1>=last:
                    p_=U[st-1]
                    if p_.kind in('v','a','x'):st-=1;continue
                    if p_.kind=='p' and ul(p_)=='の' and p_.meta['hm']['p2']=='準体助詞':st-=1;continue
                    if p_.kind=='cop':st=max(last,st-1-phrase_len(U,st-1));continue
                    if p_.kind in('n','na','adn'):
                        k_=phrase_len(U,st)
                        if k_==0:break
                        st=max(last,st-k_);continue
                    break
                if any(U[k_].kind=='cop' for k_ in range(st,st0)) or (st<st0 and U[st0-1].kind in('n','na')):lab='is'
            if st<i and U[st].kind=='cop':
                st=max(last,st-phrase_len(U,st));lab='is'
            for k in range(st,end):
                if any(pk=='sou_hear' for (pk,ps,pe) in (U[k].pats or [])):lab='hearsay'
                if any(pk=='tewa_dou' for (pk,ps,pe) in (U[k].pats or [])):lab='suggestion'
            emit_small(last,st)
            chunks.append((st,end,lab));last=end;i=end;continue
        i+=1
    emit_small(last,n)
    chunks.sort()
    # drop overlaps
    out=[];e=0
    for a,b,l in chunks:
        if a<e:continue
        while a<b-1 and U[a].kind=='punct' and U[a].text in('、',',','」','』','。','，'):a+=1
        out.append((a,b,l));e=b
    return out

# ---------- main per-sentence analysis ----------
SUFFIX_GLOSS={'さん':'Mr./Ms.','ちゃん':'(affectionate)','君':'(suffix)','くん':'(suffix)','様':'(respectful)','達':'(plural)','たち':'(plural)','的':'-like','屋':'shop','人':'person','者':'person',
              '歳':'years old','さ':'-ness','目':'(ordinal)','方':'(polite “person”)','中':'during','後':'after','生':'student','化':'-ization','性':'-ity','員':'member','館':'building','室':'room','街':'town','所':'place','店':'shop'}
def analyze_sentence(text,toks,ms,tr=''):
    set_ctx(tr)
    for m in ms:
        for key in ('lemma','orthBase','orth'):
            if not m.get(key):m[key]=m['s']
        for key in ('lForm','kana','pron','p1','p2','p3','p4','ct','cf','goshu'):
            if m.get(key) is None:m[key]='*' if key in('p1','p2','p3','p4','ct','cf') else ''
    pos=0
    for m in ms:m['a']=pos;pos+=u16(m['s']);m['b']=pos
    spans=tok_spans(toks)
    ban=set()
    for s,e,txt,rd in spans:
        if rd is not None:
            for k in range(s+1,e):ban.add(k)
    U=build_units(ms)
    U=merge_lexical(U,ms)
    U=merge_ruby(U,ms,ban)
    for u in U:unit_info(u,ms,spans)
    assign_forms(U)
    # helper verbs after a te-form
    prev=None
    for i,u in enumerate(U):
        if u.kind=='punct':continue
        if u.kind=='v' and u.meta['hm']['p2']=='非自立可能' and prev is not None and prev.kind in('v','a') and ('te' in fin(prev) or 'mashite' in fin(prev)) and lem(u.meta['hm']) in AUXV and (i==0 or all(U[k].kind!='punct' or U[k].text in('、',',') for k in range(U.index(prev)+1,i))):
            u.aux=True
        prev=u
    # entries
    for u in U:
        u.ent=resolve(u,ms,spans)
        if u.kind=='n' and len(u.ms)>1 and u.ent is not None:
            sufs=[m for m in u.meta['ms'] if isSuf(m)]
            if sufs and not (u.ent[0]==u.text and u.ent[2] and False):
                s=sufs[-1];g=SUFFIX_GLOSS.get(lem(s))
                if g and u.ent[0]==u.text and g not in u.ent[2] and u.meta['hm']['p2']!='数詞' and len(sufs)==1 and lem(s) in('さん','ちゃん','君','くん','様','達','たち','的') and not by_text(u.text) and not by_text(k2h(u.meta['reading'] or '')) :
                    u.ent=[u.ent[0],u.ent[1],(u.ent[2]+' + ' if u.ent[2] else '')+s['s']+' '+g,u.ent[3]] if u.ent[2] else u.ent
    # 掛かる with a length of time or an amount of money means “to take (time / money)”
    for u in U:
        if u.kind=='v' and u.ent and ul(u)=='掛かる' and 'take (a resource' not in u.ent[2] and any(x.kind=='n' and (x.text in COST_N or re.search(r'(時間|日|年|月|分|秒|週間|円|半日|半年|間)$',x.text) or x.meta['hm']['p2']=='数詞') for x in U):
            u.ent=[u.ent[0],u.ent[1],'to take (a resource, e.g. time or money); to cost; to require',u.ent[3]]
    # で after a noun that is really the place/means particle (UniDic sometimes reads it as the copula)
    for i,u in enumerate(U):
        if u.kind=='cop' and u.text=='で' and i>0 and U[i-1].kind in('n','na') :
            pj=next_pred(U,i)
            if pj is not None and U[pj].kind=='v' and ulem(U[pj]) not in('居る','有る','成る','為る') and not (U[i+1].kind=='p' if i+1<len(U) else False):
                hm=dict(u.meta['hm']);hm.update(lemma='で',p1='助詞',p2='格助詞',cf='*');u.meta['hm']=hm;u.kind='p';u.note=None;u.meta['final']=[]
                u.ent=None
    for i,u in enumerate(U):
        if u.kind=='p' and u.meta['hm']['lemma']=='で' and u.meta['hm']['p2']=='格助詞' and i+2<len(U) and U[i+1].kind=='p' and ul(U[i+1])=='は' and U[i+2].kind in('a','v') and (ul(U[i+2]) in('無い','ない') or (ul(U[i+2])=='有る' and has_tag(U[i+2],'masen'))):
            hm=dict(u.meta['hm']);hm.update(lemma='だ',p1='助動詞',p2='*',cf='連用形-一般',ct='助動詞-ダ');u.meta['hm']=hm;u.kind='cop';u.note=cop_key(u);u.meta['final']=['cop'];u.ent=None
    for u in U:
        if u.ent is None and u.kind in('p','cop'):u.ent=resolve(u,ms,spans)
    # phrase lengths and particle roles
    for i,u in enumerate(U):
        if u.kind=='p':
            u.hl=phrase_len(U,i)
        elif u.kind=='cop' and u.note in('cop_ni','cop_na'):
            u.hl=phrase_len(U,i)
    for i,u in enumerate(U):
        if u.kind=='p':
            key=role_for_particle(U,i)
            u.note='R:'+key
            if key=='to_quote' and u.hl==0:pass
    detect_patterns(U)
    for k_,u in enumerate(U):
        for (pk,ps,pe) in (u.pats or []):
            if pk=='to_iu' and U[pe-1].ent and U[pe-1].kind=='v':
                t=U[pe-1];t.ent=[t.ent[0],t.ent[1],'to say; to be called (～という)',t.ent[3]]
            if pk=='koto_ni_suru' and U[pe-1].ent and ul(U[pe-1])=='為る':
                t=U[pe-1];t.ent=[t.ent[0],t.ent[1],'to decide on; to choose (～ことにする)',t.ent[3]]
        if u.kind=='v' and ul(u)=='為る' and u.ent and 'suru' not in u.meta and k_>=2 and U[k_-1].kind=='p' and ul(U[k_-1])=='が' and U[k_-2].kind=='n':
            w_=U[k_-2].text
            if w_ in('匂い','臭い','におい','音','声','味','気配','香り','響き','物音','悪寒','寒気','吐き気','めまい','頭痛','気','予感','感じ','香'):
                t=u;t.ent=[t.ent[0],t.ent[1],'to feel; to be sensed (of a smell, sound, taste, feeling)' if w_!='気' else 'to have a feeling (気がする)',t.ent[3]]
    ch=build_chunks(U)
    return U,ch
