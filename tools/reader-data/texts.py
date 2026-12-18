# Static learner-facing text for particles, auxiliaries, verb-form tags and grammar patterns.
# Placeholders in long texts: {w} this unit, {p} the phrase before it, {n} the word after it, {l} dictionary form.
# Every entry: key -> (category, chunk label, short label, long explanation)
PART_ENTRY={ # lemma -> (display, reading, gloss) for the hover card
 'は':('は','は','topic marker'),'が':('が','が','subject marker; “but”'),'を':('を','を','object marker'),
 'に':('に','に','to, at, in, for'),'へ':('へ','え','toward, to'),'で':('で','で','at, in, by, with'),
 'と':('と','と','and; with; quote marker'),'も':('も','も','also, too; even'),'の':('の','の','of, ’s; the one that'),
 'から':('から','から','from; because'),'まで':('まで','まで','until, up to; even'),'より':('より','より','than; from'),
 'か':('か','か','question marker; or; some-'),'よ':('よ','よ','emphasis (“you know”)'),'ね':('ね','ね','“right?”, “isn’t it?”'),
 'な':('な','な','don’t! (after a verb); emphasis'),'わ':('わ','わ','soft emphasis'),'ぞ':('ぞ','ぞ','strong emphasis (masculine)'),'ぜ':('ぜ','ぜ','casual emphasis (masculine)'),
 'さ':('さ','さ','casual emphasis'),'かしら':('かしら','かしら','I wonder (feminine)'),'かな':('かな','かな','I wonder'),'もの':('もの','もの','because (casual)'),
 'だけ':('だけ','だけ','only, just'),'しか':('しか','しか','only (with a negative)'),'ばかり':('ばかり','ばかり','only, just; about'),'ほど':('ほど','ほど','about; to the extent of'),
 'くらい':('くらい','くらい','about; at least; as … as'),'ぐらい':('ぐらい','ぐらい','about; at least; as … as'),'ずつ':('ずつ','ずつ','each, at a time'),
 'など':('など','など','such as, and so on'),'なんて':('なんて','なんて','such a thing as; “what!”'),'なんか':('なんか','なんか','things like; “something like”'),
 'さえ':('さえ','さえ','even'),'こそ':('こそ','こそ','precisely (emphasis)'),'や':('や','や','and (a partial list)'),'たり':('たり','たり','doing things like … and …'),
 'って':('って','って','quote / topic (casual)'),'ながら':('ながら','ながら','while doing'),'つつ':('つつ','つつ','while; even though'),'ば':('ば','ば','if'),
 'けれど':('けれど','けれど','but, although'),'けれども':('けれども','けれども','but, although'),'けど':('けど','けど','but, although'),'し':('し','し','and what’s more; since'),
 'て':('て','て','te-form (and, then)'),'とも':('とも','とも','even if; all of'),'のみ':('のみ','のみ','only (formal)'),'きり':('きり','きり','only; since'),'だに':('だに','だに','even (literary)'),
 'なり':('なり','なり','as soon as; or'),'やら':('やら','やら','or something'),'しも':('しも','しも','(not) necessarily'),'たって':('たって','たって','even if'),'にて':('にて','にて','at, in (formal)'),
 'じゃん':('じゃん','じゃん','isn’t it (casual)'),'い':('い','い','casual ending'),'ん':('ん','ん','(short for の)'),'ぞ':('ぞ','ぞ','strong emphasis (masculine)'),
 'ず':('ず','ず','not (literary)'),'ども':('ども','ども','although (literary)'),'とて':('とて','とて','even'),
}
AUX_ENTRY={ # copula and strays
 'だ':('だ','だ','is, am, are (plain)'),'です':('です','です','is, am, are (polite)'),
 'ます':('ます','ます','(polite ending)'),'ない':('ない','ない','not (negative)'),'ぬ':('ぬ','ぬ','not (literary)'),'ず':('ず','ず','not (literary)'),
 'た':('た','た','(past tense)'),'たい':('たい','たい','want to'),'れる':('れる','れる','passive / potential'),'られる':('られる','られる','passive / potential'),
 'せる':('せる','せる','causative: make/let'),'させる':('させる','させる','causative: make/let'),'らしい':('らしい','らしい','seems, apparently; typical of'),
 'う':('う','う','let’s; probably'),'よう':('よう','よう','let’s; probably'),'まい':('まい','まい','will not; probably not'),'べし':('べし','べし','should; must'),
}
# category -> colour class used by the reader
# cat: top subj obj rel (relation: に へ で と から まで より) lnk (の) end qst cnj adv pred cop
ROLE={}
def R(key,cat,chunk,short,long): ROLE[key]=(cat,chunk,short,long)
# ---------------- particles ----------------
R('wa','top','topic','topic marker','は marks the topic: what the sentence is about, like “as for {p}…”. The rest of the sentence tells you something about {p}.')
R('wa0','top','topic','topic marker','は marks the topic: what the sentence is about, like “as for …”. The rest of the sentence tells you something about it.')
R('wa_c','top','topic','topic / contrast','は after another particle ({p}) keeps that particle’s job and adds “as for …”, often with a touch of contrast: this one, if not others.')
R('wa_neg','top','topic','topic / contrast','は after a verb stem or て-form adds emphasis or contrast, and is common before a negative: “doesn’t (even)…”.')
R('mo','top','also','also / too','も means “also” or “too”: {p}も = “{p} as well”. It takes the place of は, が or を, and follows other particles (にも, でも, とも).')
R('mo_neg','top','none','not any (with negative)','A question word + も with a negative verb means “not any”: 何も…ない = nothing, 誰も…ない = no one, どこにも…ない = nowhere.')
R('mo_nan','top','amount','many (何～も)','何 + counter + も = “many …, again and again”: 何度も = many times, 何年も = for many years, 何人も = many people.')
R('mo_cnt','top','amount','as many as','After an amount, も stresses that it is a lot: {p}も = “as many as {p}”, “even {p}”.')
R('mo_ev','top','also','even / both','も can also mean “even” or “both … and …”: {p}も = “even {p}”.')
R('ga','subj','subject','subject marker','が marks the subject of the action or state: the one who does it or is that way. {p}が points to {p}; it often introduces something new or specific.')
R('ga_exist','subj','subject','subject (what exists)','With ある / いる, が marks what exists: {p}が = “there is {p}”. Compare は, which would make {p} the topic.')
R('ga_obj','subj','subject','marks the thing liked / known','With words like 好き, 上手, 分かる, できる, ほしい and ～たい, が marks the thing that is liked, understood, possible or wanted. It acts like an object marker here.')
R('ga_but','cnj','but','but / and','が after a clause means “but” (sometimes just “and”): it links two clauses, and the second one often contrasts with the first.')
R('wo','obj','object','object marker','を marks the direct object: the thing the action is done to. {p}を + verb = “do it to {p}”.')
R('wo_path','obj','path','place passed through / left','With verbs of movement, を marks the place you move through or leave: {p}を歩く = walk along {p}; {p}を出る = leave {p}.')
R('ni_time','rel','time','at (a time)','に after a time word means “at / on / in”: {p}に = when it happens.')
R('ni_dest','rel','destination','to (destination)','に marks where you are heading: {p}に行く = go to {p}.')
R('ni_loc','rel','place','at / in (where something is)','に marks where something exists or stays: {p}にある / {p}にいる = is at {p}. (For where an action happens, Japanese uses で.)')
R('ni_target','rel','target','to / from (the other party)','に marks the person or thing the action is aimed at: the one you meet, ask, give to, or receive from. {p}に = “to / from / with {p}”.')
R('ni_result','rel','result','into (a result)','に marks what something turns into: {p}になる = become {p}; {p}にする = make it {p} / decide on {p}.')
R('ni_purpose','rel','purpose','in order to','After a verb stem (or a noun like 買い物), に + 行く / 来る = “go / come in order to …”. Here {p}に = “to {p}”.')
R('ni_agent','rel','doer','by (in a passive sentence)','In a passive sentence, に marks who does the action to the subject: {p}に = “by {p}”. (In a causative sentence it marks the person made to do something.)')
R('ni_adv','rel','adverb','makes an adverb','に turns a な-adjective or a noun into an adverb: {p}に = “in a {p} way”, “{p}-ly”. It describes how the action happens.')
R('ni_cost','rel','purpose','for (what it takes … for)','に marks what the time, money or effort is needed for: {p}に時間がかかる = it takes time for {p}.')
R('ni_cause','rel','cause','at / over (the cause)','に marks what causes a feeling or a reaction: {p}に驚く = be surprised at {p}; {p}に歓声を上げる = cheer at {p}.')
R('ni_per','rel','frequency','per (how often)','After a period (週, 月, 年, 日), に means “per / every”: {p}に + number = “… times per {p}”.')
R('ni_gen','rel','target','to / at / in / for','に marks the point the action is aimed at or lands on: a place, a time, a person or a goal. {p}に. Which English word fits (to, at, in, on, for) depends on the verb.')
R('he','rel','direction','toward','へ marks the direction of movement: {p}へ = toward {p}. (Written へ, but read “e”.)')
R('de_place','rel','place','at / in (where it happens)','で marks the place where an action happens: {p}で = at / in {p}. (Compare に, which marks where something exists.)')
R('de_means','rel','means','by / with (means)','で marks the tool, method or vehicle: {p}で = by {p}, using {p}.')
R('de_cause','rel','cause','because of','で after a cause (illness, weather, an accident…) means “because of”: {p}で = due to {p}.')
R('de_total','rel','amount','in total / as a group','で after an amount means “in total”, “for”, or “as a group of”: {p}で.')
R('de_gen','rel','place','at / in / by / with','で marks where an action takes place, or the means or reason for it: {p}で = at, in, by or with {p}.')
R('to_with','rel','together with','together with','と after a person means “together with”: {p}と = with {p}.')
R('to_and','rel','and','and','と links nouns: A と B = “A and B” (a complete list).')
R('to_quote','rel','quote','quote marker','と marks what was said, thought or heard: 「…」と言う = say that …, …と思う = think that …. Everything before と is the content of the quote.')
R('to_adv','rel','manner','adverb marker','と after a descriptive or mimetic word turns it into an adverb: {p}と = “in a … way” (うっすらと = faintly, ゆっくりと = slowly).')
R('de_time','rel','time','at (an age / time limit)','で after an age or a span of time means “at” or “within / in”: {p}で = at {p}, in {p}.')
R('to_as','rel','as','as (と + して)','と + して = “as …”: と marks what something is treated as: {p}として = “as {p}”, “in the role of {p}”.')
R('ni_tame','rel','purpose','for the purpose of','ために = “for the sake of / in order to / because of”: に marks the purpose or reason that ため points to.')
R('mo_stem','top','also','even (verb stem + も)','Verb stem + も + する / しない: 洗いもしない = “doesn’t even wash”. も adds emphasis (“even”) to the action itself.')
R('to_gen','rel','together with','and / with','と links nouns (“and”), shows who you do something with (“with”), or marks a quote.')
R('to_cond','cnj','when / if','when / if','と after a plain-form verb means “when / whenever / if”: what comes next follows naturally or automatically, or happens right after.')
R('kara_from','rel','from','from','から marks a starting point in place or time: {p}から = from / since {p}.')
R('kara_because','cnj','because','because / so','から after a clause means “because / so”: the reason comes first, then the result.')
R('made','rel','until','until / up to','まで marks an end point: {p}まで = until / as far as {p}. Sometimes it means “even”: even {p}.')
R('yori','rel','than','than','より marks what you compare against: A は B より … = A is more … than B.')
R('no_gen','lnk','of','of / ’s','の links two nouns: A の B = “B of A” or “A’s B”. The noun after の is the main one; A tells you whose or what kind.')
R('no_nom','lnk','the one','the one that… / the act of…','This の turns what comes before it into a noun: “the one that …” or “the fact / act of …”. It lets a whole clause act as a noun.')
R('no_expl','lnk','explanation','explaining (のです)','の + です / だ (also んです) presents what you say as an explanation, a reason or the background: “it’s that …”.')
R('no_end','end','ending','softly asking / explaining','At the end of a casual sentence, の gently asks for an explanation (as a question, with rising voice) or states one.')
R('ka_q','qst','question','question marker','か at the end turns a sentence into a question. No question mark is needed.')
R('ka_some','qst','some','some- / or','か after a question word means “some-”: 何か = something, 誰か = someone, どこか = somewhere. Between two choices it means “or”: A か B.')
R('ka_whether','qst','whether','whether','か inside a sentence marks an uncertain or embedded question: 〜かどうか = whether or not; 何を〜か = what …; and 〜かもしれない = might.')
R('yo','end','ending','I’m telling you','よ at the end informs or stresses: “you know”, “I tell you”.')
R('ne','end','ending','right? / isn’t it','ね at the end asks for agreement or softens a statement: “isn’t it?”, “right?”.')
R('na_proh','end','ending','don’t! (casual)','A plain-form verb + な is a strong, casual “don’t …!”.')
R('na_end','end','ending','casual emphasis','な at the end of a casual sentence adds emphasis or a feeling: “I wonder”, “isn’t it”, “I wish”.')
R('wa_end','end','ending','soft emphasis','わ at the end softens or emphasises a statement (common in women’s speech).')
R('zo','end','ending','strong emphasis','ぞ / ぜ add strong, casual emphasis (usually masculine): “I tell you!”.')
R('sa','end','ending','casual statement','さ at the end gives a casual, matter-of-fact tone.')
R('kana','end','ending','I wonder','かな / かしら = “I wonder …”, a soft way to ask yourself or to ask casually.')
R('mono','end','ending','because (casual)','もの at the end gives a reason in a casual or childlike way: “because …”.')
R('dake','adv','only','only / just','だけ = only, just: {p}だけ = only {p}.')
R('shika','adv','only','only (with a negative)','しか always goes with a negative verb: {p}しか…ない = nothing but {p}, “only {p}”.')
R('bakari','adv','only','only / just / about','ばかり = only, nothing but ({p}ばかり); after a number it means “about”; after a た-form verb it means “just did”.')
R('hodo','adv','extent','about / to the extent of','ほど marks an extent or a rough amount: {p}ほど = about {p}, or “as … as {p}” in comparisons.')
R('kurai','adv','extent','about / as much as','くらい / ぐらい = about, approximately; “at least”; or “as … as”: {p}くらい.')
R('zutsu','adv','each','each / at a time','ずつ after an amount means “each” or “at a time”: {p}ずつ = {p} each.')
R('nado','adv','such as','such as','など / なんか / なんて = “such as”, “things like”, or a dismissive “something like”: {p}など.')
R('sae','adv','even','even','さえ = “even”: {p}さえ = even {p}; with ば it means “if only”.')
R('koso','adv','emphasis','precisely','こそ stresses a word: {p}こそ = “{p} above all”, “precisely {p}”.')
R('ya','lnk','and','and (and others)','や links nouns in an incomplete list: A や B = “A and B (among other things)”.')
R('tari','cnj','examples','doing things like …','Verb (past form) + り: 〜たり〜たりする = “do things like A and B”. Two or more actions are given as examples.')
R('tte','end','quote','quote (casual)','って is the casual form of と or という: it marks a quote or a topic (“they say …”, “as for …”).')
R('nagara','cnj','while','while doing','Verb stem + ながら = “while doing …”: two actions happen at the same time, by the same person.')
R('tsutsu','cnj','while','while / although','つつ (formal) after a verb stem = “while doing”, or “although …”.')
R('kedo','cnj','but','but / although','けど / けれど / けれども at the end of a clause means “but” or “although”: it links the clause to a contrasting one.')
R('shi','cnj','and also','and what’s more','し lists reasons or facts that add up: 〜し、〜し = “…, and besides, …”.')
R('te_p','cnj','and','te-form (and)','て links this to what comes next: “and”, “and then”, “because”, or the way something is done.')
R('tomo','adv','even','even if / all','とも = “even if” (after a verb or adjective) or “all of / both” (after a number).')
R('part_gen','adv','','particle','A small word that adds meaning to the word before it.')
# ---------------- verb / adjective forms (components) ----------------
FORM={}
def F(key,label,expl): FORM[key]=(label,expl)
F('dict','dictionary form','The plain, dictionary form of the verb, used in casual speech and before nouns.')
F('stem','stem (連用形)','The stem (the form that ます attaches to). On its own it links clauses (“…, and …”) or acts as a noun.')
F('neg_stem','negative stem','The form that ない, れる, せる attach to.')
F('masu','polite (ます)','ます makes the verb polite.')
F('masen','polite negative (ません)','ませ + ん = polite negative.')
F('mashita','polite past (ました)','まし + た = polite past.')
F('masen_deshita','polite past negative (ませんでした)','ませんでした = polite negative in the past.')
F('mashou','let’s… (ましょう)','ましょう = “let’s …” or “shall we …?”, the polite volitional.')
F('nai','negative (ない)','ない makes the verb negative (“doesn’t / don’t …”).')
F('nakatta','past negative (なかった)','なかった = “didn’t …”: negative in the past.')
F('nakute','negative te-form (なくて)','なくて = “not doing, and …” or “because (it) doesn’t …”.')
F('naide','without doing (ないで)','ないで = “without doing …” or “please don’t …”.')
F('nake','if not (なきゃ / なけりゃ)','なきゃ / なけりゃ is the casual contraction of なければ: “if (I) don’t …”. With いけない / ならない it means “must”: 行かなきゃ(いけない) = “I have to go”.')
F('cha','contracted ては (ちゃ)','ちゃ / じゃ is the casual contraction of ては / では: 食べちゃいけない = 食べてはいけない “must not eat”.')
F('nakucha','if not (なくちゃ)','なくちゃ is the casual contraction of なくては: “if (I) don’t …”. With いけない / ならない it means “must”: 行かなくちゃ = “I have to go”.')
F('nakereba','if not (なければ)','なければ = “if (it) isn’t …”. With ならない / いけない it means “must”.')
F('ta','past (た)','た marks the past tense (“did …”), or a finished state.')
F('tara','if / when (たら)','たら = “if / when …”: the condition is thought of as already happened.')
F('te','te-form (て)','The て-form links actions (“…and then …”), gives reasons, makes requests (てください) and builds many patterns (ている, てから).')
F('tai','want to (たい)','たい = “want to …”. It behaves like an い-adjective (たくない, たかった).')
F('takunai','don’t want to (たくない)','たくない = “don’t want to …”.')
F('takatta','wanted to (たかった)','たかった = “wanted to …”.')
F('rareru','passive / potential (れる / られる)','れる / られる mean “be done to” (passive: 食べられる = be eaten), “can do” (potential: 食べられる = can eat), or are respectful.')
F('saseru','causative (せる / させる)','せる / させる mean “make / let someone do …”.')
F('vol','let’s / will (う・よう)','う / よう = “let’s …”, “I will …”, or “probably …”.')
F('ba','if (ば)','ば = “if …”: the conditional form, from the conditional stem + ば.')
F('zu','not (ず)','ず is a literary “not”; ずに = “without doing”.')
F('imp','command','The command form: “do …!”.')
F('rareru_suru','passive (される)','される is the passive of する: “be done”. (The potential “can do” of する is できる.)')
F('tagaru','wants to (たがる)','たがる = “(someone else) wants to …”.')
F('beki','should (べき)','べき = “should / ought to”.')
F('teru','is doing (てる)','てる is the casual short form of ている.')
F('chau','end up doing (ちゃう)','ちゃう is the casual short form of てしまう: “do completely / do (regrettably)”.')
F('mai','will not (まい)','まい = “will not”, “probably not” (literary).')
F('adj_dict','dictionary form','The plain form of the adjective.')
F('adj_ku','adverb form (く)','The く form turns an い-adjective into an adverb (“in an … way”), and it is the base for くて / くない / くなる.')
F('adj_kunai','negative (くない)','くない makes an い-adjective negative: “isn’t …”.')
F('adj_katta','past (かった)','かった is the past of an い-adjective: “was …”.')
F('adj_kunakatta','past negative (くなかった)','くなかった = “wasn’t …”.')
F('adj_kute','te-form (くて)','くて links an い-adjective to what follows: “… and …”, “because it is …”.')
F('adj_kereba','if (ければ)','ければ = “if it is …”.')
F('adj_tara','if / when (かったら)','かったら = “if it was / when it is …”.')
F('sou_look','looks like (そう)','そう after a stem = “looks like / seems about to”.')

F('mashite','polite te-form (まして)','まして = the polite て-form, used to link polite clauses.')
F('deshi','polite (でし)','でし is the polite copula before た.')
F('mase_i','polite command (ませ)','The polite command form (as in いらっしゃいませ).')
F('nn','polite negative (ん)','ん ends the polite negative ません.')
F('masu_te','polite te-form (まして)','まして = the polite て-form.')
F('adj_stem','stem','The adjective stem.')
F('adj_kere','conditional stem (けれ)','The conditional stem of an い-adjective.')
F('adj_katt','past stem (かっ)','The stem that た attaches to.')
F('naide','without doing (ないで)','ないで = “without doing …” or “please don’t …”.')
