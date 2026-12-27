"""Numbers and counters, as kana readings with their meanings."""
from forms import num,D
def tens_units(n,SC):
    """n=1..99 with a counter whose irregular endings are in SC (digit 1..9 and 10)"""
    t,d=divmod(n,10)
    pre=('' if t==0 else ('じゅう' if t==1 else D[t]+'じゅう'))
    if d==0:
        # ten, twenty …: the じゅう takes the counter's ten form
        return ('' if t<=1 else D[t])+SC[10]
    return pre+SC[d]
def simple(c,over=None,ten=None):
    """counter that just follows the number; over = {digit: full reading of the last digit with the counter}"""
    SC={d:D[d]+c for d in range(1,10)};SC[10]='じゅう'+c
    if over: SC.update(over)
    return SC
COUNTERS={
 # name: (SC table, unit label function, range)
 'じ':(simple('じ',{4:'よじ',7:'しちじ',9:'くじ'}),lambda n:"%d o’clock"%n,range(1,25)),
 'ふん':(simple('ふん',{1:'いっぷん',3:'さんぷん',4:'よんぷん',6:'ろっぷん',8:'はっぷん',10:'じゅっぷん'}),lambda n:"%d minute%s"%(n,'' if n==1 else 's'),range(1,60)),
 'じかん':(simple('じかん',{4:'よじかん',7:'しちじかん',9:'くじかん'}),lambda n:"%d hour%s"%(n,'' if n==1 else 's'),range(1,25)),
 'にん':(simple('にん',{1:'ひとり',2:'ふたり',4:'よにん',7:'しちにん',9:'きゅうにん'}),lambda n:"%d people"%n if n>1 else '1 person',range(1,100)),
 'さい':(simple('さい',{1:'いっさい',8:'はっさい',10:'じゅっさい'}),lambda n:"%d years old"%n if n>1 else '1 year old',range(1,100)),
 'ねん':(simple('ねん',{4:'よねん',7:'しちねん',9:'くねん'}),lambda n:"%d year%s"%(n,'' if n==1 else 's'),range(1,100)),
 'がつ':(simple('がつ',{4:'しがつ',7:'しちがつ',9:'くがつ'}),None,range(1,13)),
 'かげつ':(simple('かげつ',{1:'いっかげつ',6:'ろっかげつ',8:'はっかげつ',10:'じゅっかげつ'}),lambda n:"%d month%s"%(n,'' if n==1 else 's'),range(1,25)),
 'しゅうかん':(simple('しゅうかん',{1:'いっしゅうかん',8:'はっしゅうかん',10:'じゅっしゅうかん'}),lambda n:"%d week%s"%(n,'' if n==1 else 's'),range(1,13)),
 'かい':(simple('かい',{1:'いっかい',3:'さんかい',6:'ろっかい',8:'はっかい',10:'じゅっかい'}),lambda n:"%d time%s"%(n,'' if n==1 else 's'),range(1,30)),
 'ほん':(simple('ほん',{1:'いっぽん',3:'さんぼん',6:'ろっぽん',8:'はっぽん',10:'じゅっぽん'}),lambda n:"%d long thin thing%s"%(n,'' if n==1 else 's'),range(1,100)),
 'まい':(simple('まい'),lambda n:"%d flat thing%s (sheets, tickets)"%(n,'' if n==1 else 's'),range(1,100)),
 'はい':(simple('はい',{1:'いっぱい',3:'さんばい',6:'ろっぱい',8:'はっぱい',10:'じゅっぱい'}),lambda n:"%d cup%s, glass%s"%(n,'' if n==1 else 's','' if n==1 else 'es'),range(1,30)),
 'ひき':(simple('ひき',{1:'いっぴき',3:'さんびき',6:'ろっぴき',8:'はっぴき',10:'じゅっぴき'}),lambda n:"%d small animal%s"%(n,'' if n==1 else 's'),range(1,30)),
 'だい':(simple('だい'),lambda n:"%d machine%s, vehicle%s"%(n,'' if n==1 else 's','' if n==1 else 's'),range(1,30)),
 'さつ':(simple('さつ',{1:'いっさつ',8:'はっさつ',10:'じゅっさつ'}),lambda n:"%d book%s"%(n,'' if n==1 else 's'),range(1,30)),
 'こ':(simple('こ',{1:'いっこ',6:'ろっこ',8:'はっこ',10:'じゅっこ'}),lambda n:"%d small thing%s (pieces)"%(n,'' if n==1 else 's'),range(1,30)),
 'ど':(simple('ど'),lambda n:"%d time%s"%(n,'' if n==1 else 's'),range(1,20)),
 'ばん':(simple('ばん'),lambda n:"number %d"%n,range(1,100)),
 'えん':(simple('えん',{4:'よえん'}),None,None),
}
MONTHS=['January','February','March','April','May','June','July','August','September','October','November','December']
DAYS={1:'ついたち',2:'ふつか',3:'みっか',4:'よっか',5:'いつか',6:'むいか',7:'なのか',8:'ようか',9:'ここのか',10:'とおか',14:'じゅうよっか',20:'はつか',24:'にじゅうよっか'}
THINGS=['ひとつ','ふたつ','みっつ','よっつ','いつつ','むっつ','ななつ','やっつ','ここのつ','とお']
def gen(add):
    """add(reading, meaning, note)"""
    # plain numbers
    for n in range(0,1000): add(num(n),str(n),'number')
    for n in range(1000,100000,10 if True else 1):
        if n%10==0: add(num(n),'{:,}'.format(n),'number')
    for name,(SC,lab,rng) in COUNTERS.items():
        if name=='えん':
            for n in list(range(1,1000))+list(range(1000,100000,10)):
                r=num(n)+'えん' if n!=4 else 'よえん'
                add(r,'{:,} yen'.format(n),'')
            continue
        for n in rng:
            if n<=10 or n<100 and name not in('じ','じかん'): pass
            if n<10: r=SC[n]
            elif n==10: r=SC[10]
            elif n<100:
                r=tens_units(n,SC)
                if n%10==0 and n>10: add(D[n//10]+'じゅう'+name,lab(n) if lab else '',''); 
            else: continue
            if name=='さい' and n==20: r='はたち'
            if name=='がつ': add(r,MONTHS[n-1],'month')
            else: add(r,lab(n),'')
            if name=='にん' and n in(7,9): add(D[n].replace('なな','なな')+'にん','%d people'%n,'')
    # years
    for y in range(1900,2101): add(num(y)+('よねん' if y%10==4 else 'ねん'),'the year %d'%y,'')
    # days of the month, and days
    for n in range(1,32):
        r=DAYS.get(n) or (num(n)+'にち')
        add(r,'the %d%s (of the month)'%(n,'st' if n%10==1 and n!=11 else 'nd' if n%10==2 and n!=12 else 'rd' if n%10==3 and n!=13 else 'th'),'')
        if n>1: add(r,'%d days'%n,'')
    add('いちにち','1 day','')
    for i,r in enumerate(THINGS,1): add(r,str(i)+(' thing' if i==1 else ' things'),'counting things')
    add('はたち','20 years old','')

NAN={'じ':'what time','ふん':'how many minutes','じかん':'how many hours','にん':'how many people','さい':'how old','ねん':'which year; how many years','がつ':'which month','にち':'which day of the month; how many days','かげつ':'how many months','しゅうかん':'how many weeks','かい':'which floor; how many times','ほん':'how many long thin things','まい':'how many flat things','はい':'how many cups','ひき':'how many small animals','だい':'how many machines','さつ':'how many books','こ':'how many small things','ど':'how many times','ばん':'which number'}
def gen_nan(add):
    for c,m in NAN.items():
        r={'ふん':'なんぷん','ほん':'なんぼん','はい':'なんばい','ひき':'なんびき','かい':'なんがい'}.get(c,'なん'+c)
        add(r,m,'')
        if c=='かい': add('なんかい','how many times','')
        if c=='ふん': add('なんふん','how many minutes','')

def gen_han(add):
    SC=COUNTERS['じ'][0]
    for n in range(1,13): add(SC[n]+'はん' if n<10 else tens_units(n,SC)+'はん','%d:30, half past %d'%(n,n),'')
