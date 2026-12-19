import json,re,glob,collections
eoj=json.load(open('eoj.json',encoding='utf-8'))
D={}
for w in json.load(open('../korean-vocab.json',encoding='utf-8'))['words']:
    D.setdefault(w['word'],w['meaning_vi'])
lw=json.load(open('../learned-words.json',encoding='utf-8')); lw=lw.get('words',lw)
for w in lw:
    if w.get('meaning_vi'): D.setdefault(w['word'],w['meaning_vi'])
G={}
for f in sorted(glob.glob('gloss/g[0-9]*.txt')):
    for line in open(f,encoding='utf-8'):
        if '=' in line: k,v=line.rstrip('\n').split('=',1); G[k.strip()]=v.strip()
for k,v in G.items(): D[k]=v  # my contextual glosses win for exam words
CONT=('VV','VA','VX','VCN','NNG','NNP','XR','NNB','NR','NP','MAG','MAJ','MM','IC')
need=collections.Counter(); 
def lem(ms,i):
    f,tg=ms[i]; b=tg.split('-')[0]
    if b in ('VV','VA','VX','VCN'): return [f+'다']
    if b in CONT:
        nx=ms[i+1] if i+1<len(ms) else None
        if nx and nx[1].split('-')[0] in ('XSV','XSA'): return [f+nx[0]+'다',f]
        return [f]
    return []
left=collections.Counter()
for core,ms in eoj.items():
    for i in range(len(ms)):
        ls=lem(ms,i)
        if ls and not any(l in D for l in ls): left[ls[-1]]+=1
print('dict size',len(D),'leftover lemmas',len(left))
print(' '.join(left))
fx=collections.Counter(f+'/'+tg.split('-')[0] for ms in eoj.values() for f,tg in ms if tg.split('-')[0] in ('EC','EF','ETM','ETN','EP','JKS','JKO','JKB','JX','JKG','JC','JKC','JKV','JKQ','XSN','XSV','XSA','VCP','XPN','XSM'))
json.dump(D,open('dict_all.json','w',encoding='utf-8'),ensure_ascii=False)
print(len(fx)); print(' '.join(k for k,_ in fx.most_common()))
