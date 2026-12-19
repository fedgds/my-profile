import json,re,glob,collections
ex=json.load(open('exams.json',encoding='utf-8'))
imgt=json.load(open('imgtext.json',encoding='utf-8'))
for e in ex:
    for q in e['questions']:
        if q.get('img'): q['imgText']=imgt[q['img']]
eoj=json.load(open('eoj.json',encoding='utf-8'))

D=json.load(open('dict_all.json',encoding='utf-8'))
for f in sorted(glob.glob('gloss/g[0-9]*.txt')):
    for line in open(f,encoding='utf-8'):
        if '=' in line: k,v=line.rstrip('\n').split('=',1); D[k.strip()]=v.strip()
GR={}
for line in open('gloss/gram.txt',encoding='utf-8'):
    if '=' in line: k,v=line.rstrip('\n').split('=',1); GR[k]=v
# compact eoj: "form/TAG form/TAG"
E={k:' '.join(f+'/'+t.split('-')[0] for f,t in ms) for k,ms in eoj.items()}
used=set()
for ms in eoj.values():
    for i,(f,t) in enumerate(ms):
        b=t.split('-')[0]
        if b in ('VV','VA','VX','VCN'): used.add(f+'다')
        else:
            used.add(f)
            if i+1<len(ms) and ms[i+1][1].split('-')[0] in('XSV','XSA'): used.add(f+ms[i+1][0]+'다')
Dsub={k:D[k] for k in used if k in D}
for line in open('gloss/tagged.txt',encoding='utf-8'):
    if '=' in line: k,v=line.rstrip('\n').split('=',1); Dsub[k]=v
open('../topik-exams.js','w',encoding='utf-8').write('// TOPIK II 읽기 – đề chính thức từ topik.go.kr (기출문제), kỳ 64, 83, 91, 96, 102; own:true = đề luyện tự soạn\nconst TOPIK_EXAMS='+json.dumps(ex,ensure_ascii=False,separators=(',',':'))+';\n')
open('../topik-dict.js','w',encoding='utf-8').write('// Phân tích hình vị (Kiwi) + nghĩa tiếng Việt cho từ trong đề TOPIK II\nconst TOPIK_EOJ='+json.dumps(E,ensure_ascii=False,separators=(',',':'))+';\nconst TOPIK_DICT='+json.dumps(Dsub,ensure_ascii=False,separators=(',',':'))+';\nconst TOPIK_GRAM='+json.dumps(GR,ensure_ascii=False,separators=(',',':'))+';\n')
print('dict',len(Dsub),'eoj',len(E),'gram',len(GR))
