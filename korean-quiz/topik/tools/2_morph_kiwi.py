import json,re,collections
from kiwipiepy import Kiwi
kiwi=Kiwi()
ex=json.load(open('exams.json',encoding='utf-8'))
imgt=json.load(open('imgtext.json',encoding='utf-8'))
def plain(h): return re.sub(r'<[^>]+>',' ',h).replace(' ',' ')
texts=[]
for e in ex:
    for q in e['questions']:
        for k in ('instr','q','passage'):
            if q.get(k): texts.append(plain(q[k]))
        if q.get('example'): texts.append(plain(q['example']['q'])); texts+= [plain(o) for o in q['example']['opts']]
        for o in q['opts']:
            if isinstance(o,str): texts.append(plain(o))
        if q.get('img'): texts+=imgt[q['img']].split('\n')
texts=list(dict.fromkeys(t for t in texts if re.search('[가-힣]',t)))
HANG=re.compile(r'[가-힣]+(?:[가-힣0-9]*[가-힣])?')
eoj={}  # surface core -> morph list
CONTENT={'NNG','NNP','NNB','NR','NP','VV','VA','VX','XR','MAG','MAJ','MM','VCN','IC'}
for t in texts:
    toks=kiwi.tokenize(t)
    for m in re.finditer(r'\S+',t):
        w=m.group(); a,b=m.start(),m.end()
        core=re.sub(r'^[^가-힣]+|[^가-힣]+$','',w)
        if not core or core in eoj: continue
        ms=[(x.form,x.tag) for x in toks if x.start>=a and x.start<b]
        eoj[core]=ms
eoj.update(json.load(open('own/eoj_fix.json',encoding='utf-8')))  # sửa tay các từ tách sai
lem=collections.Counter()
def lemmas(ms):
    out=[]
    for i,(f,tg) in enumerate(ms):
        base=tg.split('-')[0]
        if base in ('VV','VA','VX','VCN'): out.append(f+'다')
        elif base in ('NNG','NNP','XR','NNB','NR','NP','MAG','MAJ','MM','IC'):
            nxt=ms[i+1] if i+1<len(ms) else None
            if nxt and nxt[1].split('-')[0] in ('XSV','XSA') : out.append(f+nxt[0]+'다')
            out.append(f)
    return out
for ms in eoj.values():
    for l in lemmas(ms): lem[l]+=1
voc=json.load(open('../korean-vocab.json',encoding='utf-8'))
vw=voc.get('words',voc) if isinstance(voc,dict) else voc
if isinstance(vw,dict): vw=[w for t in vw.values() for w in t]
vset={w['word'] for w in vw}
miss=[l for l in lem if l not in vset]
print('texts',len(texts),'eojeol',len(eoj),'lemmas',len(lem),'in vocab',len(lem)-len(miss),'missing',len(miss))
json.dump({k:v for k,v in eoj.items()},open('eoj.json','w',encoding='utf-8'),ensure_ascii=False)
json.dump(miss,open('missing.json','w',encoding='utf-8'),ensure_ascii=False)
fx=collections.Counter(f+'/'+tg for ms in eoj.values() for f,tg in ms if tg.split('-')[0] in ('EC','EF','ETM','ETN','EP','JKS','JKO','JKB','JX','JKG','JC','JKC','JKV','JKQ','XSN','XSV','XSA','VCP','XPN'))
print('func morphs',len(fx)); print(fx.most_common(40))
print(miss[:80])
