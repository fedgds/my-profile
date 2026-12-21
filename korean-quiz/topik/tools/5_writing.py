# own/write.json (câu viết 51–53) -> ../topik-writing.js, kèm phân tích hình vị + nghĩa cho các từ chưa có trong ../topik-dict.js
# Chạy từ thư mục topik/, sau tools/3_pack.py
import json,re,glob
from kiwipiepy import Kiwi
kiwi=Kiwi()
W=json.load(open('own/write.json',encoding='utf-8'))
src=open('../topik-dict.js',encoding='utf-8').read()
def const(n): return json.JSONDecoder().raw_decode(src,src.index('const '+n+'=')+len('const '+n+'='))[0]
EOJ,DICT=const('TOPIK_EOJ'),const('TOPIK_DICT')
D=json.load(open('dict_all.json',encoding='utf-8'))
for w in json.load(open('../korean-vocab.json',encoding='utf-8'))['words']: D.setdefault(w['word'],w['meaning_vi'])
for f in sorted(glob.glob('gloss/g[0-9]*.txt'))+['gloss/write.txt']:
    for line in open(f,encoding='utf-8'):
        if '=' in line: k,v=line.rstrip('\n').split('=',1); D[k.strip()]=v.strip()
texts=[]
for s in W:
    for n in ('51','52'):
        q=s[n]; t=q['text']; assert t.count('( ㉠ )')==1 and t.count('( ㉡ )')==1,(s['no'],n); assert len(q['blanks'])==2
        texts+=[t]+[a for b in q['blanks'] for a in b['ans']]
        full=t.replace('( ㉠ )',q['blanks'][0]['ans'][0]).replace('( ㉡ )',q['blanks'][1]['ans'][0]); texts.append(full)
        if 'orig' in s: texts+=[a for b in s['orig'][n]['blanks'] for a in b['ans']]
    q=s['53']; assert 200<=len(q['ans'])<=300,(s['no'],len(q['ans'])); assert all(k in q['ans'] for k in q['keys']),s['no']
    texts+=[q['topic'],q.get('org',''),q['ans']]+[n for _,n in q['notes']]+[p['t'] for p in q['panels']]+[r[0] for p in q['panels'] for r in p.get('rows',[])]
E={};miss={}
for t in texts:
    toks=kiwi.tokenize(t)
    # \S+ rồi tách như wordify() trong topik.html
    for m in re.finditer(r'[^\s()（）《》「」\[\]]+',t):
        x=re.match(r'^[^가-힣]*([가-힣](?:.*[가-힣])?)[^가-힣]*$',m[0])
        if not x or x[1] in EOJ or x[1] in E: continue
        ms=[(k.form,k.tag.split('-')[0]) for k in toks if m.start()<=k.start<m.end()]
        E[x[1]]=' '.join(f+'/'+g for f,g in ms)
E.update({'아시면':'알/VV 시/EP 면/EC'})  # sửa tay
X={}
for core,s in list(E.items())+[(k,EOJ[k]) for k in []]:
    ms=[p.rsplit('/',1) for p in s.split(' ')]
    for i,(f,g) in enumerate(ms):
        if g in('VV','VA','VX','VCN'): ks=[f+'다']
        elif g in('NNG','NNP','NNB','NR','NP','XR','MAG','MAJ','MM','IC'): ks=[f]+([f+ms[i+1][0]+'다'] if i+1<len(ms) and ms[i+1][1] in('XSV','XSA') else [])
        else: continue
        for j,k in enumerate(ks):
            if k in DICT or f+'/'+g in DICT and j==0: continue
            if k in D: X[k]=D[k]
            elif not any(z in DICT or z in D for z in ks): miss[k]=core
print('eoj',len(E),'dict',len(X),'thiếu nghĩa',len(miss)); print(' '.join(f'{k}({v})' for k,v in miss.items()))
open('../topik-writing.js','w',encoding='utf-8',newline='\n').write('// TOPIK II 쓰기 51–53. Câu tương tự, đáp án mẫu, bài mẫu: tự soạn (topik/own/write.json). Tạo bởi topik/tools/5_writing.py\nconst TOPIK_WRITING='+json.dumps(W,ensure_ascii=False,separators=(',',':'))+';\nObject.assign(TOPIK_EOJ,'+json.dumps(E,ensure_ascii=False,separators=(',',':'))+');\nObject.assign(TOPIK_DICT,'+json.dumps(X,ensure_ascii=False,separators=(',',':'))+');\n')
