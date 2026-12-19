# own/set*.txt (đề tự soạn) -> thêm vào exams.json với own:true
import json,re,glob,collections
ex=[e for e in json.load(open('exams.json',encoding='utf-8')) if not e.get('own')]
for f in sorted(glob.glob('own/set*.txt')):
    no=int(re.search(r'set(\d+)',f).group(1)); qs=[]; instr=psg=None
    for line in open(f,encoding='utf-8'):
        line=line.rstrip('\n')
        if not line or line[0]=='#': continue
        if line[0]=='@': instr='※ '+line[1:]; psg=None
        elif line.startswith('P:'): psg=line[2:]
        elif line.startswith('Q:'):
            q={'n':len(qs)+1,'instr':instr,'q':line[2:].replace('<div>',"<div class='question_outline'>"),'opts':[],'ans':0,'pt':2}
            if psg: q['passage']=psg
            qs.append(q)
        else:
            m=re.match(r'(\*?)([1-4])(.*)',line); q=qs[-1]
            assert int(m[2])==len(q['opts'])+1,line
            q['opts'].append(m[3])
            if m[1]: assert not q['ans'],line; q['ans']=int(m[2])
    assert len(qs)==50,len(qs)
    for q in qs:
        assert len(q['opts'])==4 and q['ans'],q
        lo,hi=map(int,re.search(r'\[(\d+)～(\d+)\]',q['instr']).groups()); assert lo<=q['n']<=hi,q['n']
    print(f,'answers',sorted(collections.Counter(q['ans'] for q in qs).items()))
    ex.append({'no':no,'year':'tự soạn','own':True,'title':f'Đề luyện {no}','time':70,'questions':qs})
json.dump(ex,open('exams.json','w',encoding='utf-8'),ensure_ascii=False)
