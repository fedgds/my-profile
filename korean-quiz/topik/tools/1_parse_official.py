import re,json,sys
years={64:2019,83:2022,91:2023,96:2024,102:2025}
def args_of(s,i):
    # s[i] is '(' ; return list of args (str or int) and end index. Only string/number literals allowed.
    out=[];i+=1
    while True:
        while s[i] in ' \t\r\n,': i+=1
        c=s[i]
        if c==')': return out,i+1
        if c in '"\'':
            q=c;i+=1;buf=[]
            while s[i]!=q:
                if s[i]=='\\': buf.append(s[i+1]); i+=2; continue
                buf.append(s[i]); i+=1
            out.append(''.join(buf)); i+=1
        else:
            m=re.match(r'-?\d+',s[i:])
            if not m: raise ValueError('unexpected token at %d: %r'%(i,s[i:i+30]))
            out.append(int(m.group())); i+=m.end()
def clean(x): return re.sub(r'&nbsp;?',' ',str(x or '')).replace('\r',' ').replace('\n',' ').strip()
exams=[];imgs=[]
for n in [64,83,91,96,102]:
    s=open(f'raw/exam_{n}_2_r.js',encoding='utf-8').read()
    ca=[int(x) for x in re.search(r'\bca\s*=\s*"([\d,]+)"',s).group(1).split(',')]
    gr=[int(x) for x in re.search(r'\bgr\s*=\s*"([\d,]+)"',s).group(1).split(',')]
    hour=int(re.search(r'var hour\s*=\s*(\d+)',s).group(1)); minute=int(re.search(r'var minute\s*=\s*(\d+)',s).group(1))
    qs=[];instr='';passage='';example=None
    for m in re.finditer(r'\b(Display_Example|Display_Exam)\s*\(',s):
        a,_=args_of(s,m.end()-1)
        if m.group(1)=='Display_Example':
            _,title,sq,a1,a2,a3,a4,end=a[:8]
            if clean(title): instr=clean(title)
            passage='';example=None
            if end==98: passage=clean(sq)
            elif end>0: example={'q':clean(sq),'opts':[clean(x) for x in (a1,a2,a3,a4)],'ans':end}
        else:
            qno,typ,title,qq,a1,a2,a3,a4=a[:8]
            q={'n':qno,'instr':instr,'q':'' if title=='img' else clean(title)}
            if title=='img': q['img']=f'{n}_2_2_{qno}.png'; imgs.append((n,q['img']))
            if passage: q['passage']=passage
            if example: q['example']=example
            opts=[]
            for i,x in enumerate((a1,a2,a3,a4)):
                if x=='img': f=f'{n}_2_2_{qno}_{i+1}.png'; imgs.append((n,f)); opts.append({'img':f})
                else: opts.append(clean(x))
            q['opts']=opts; qs.append(q)
    for i,q in enumerate(qs): q['ans']=ca[i]; q['pt']=gr[i]
    exams.append({'no':n,'year':years[n],'title':f'제{n}회 TOPIK II 읽기','time':hour*60+minute,'questions':qs})
    print(n,len(qs),'q | ans',len(ca),'| imgs',sum(1 for x in imgs if x[0]==n),'| passage',sum(1 for q in qs if 'passage' in q), '| html tags', set(re.findall(r'<(\w+)',json.dumps([q for q in qs],ensure_ascii=False)))) 
json.dump(exams,open('exams.json','w',encoding='utf-8'),ensure_ascii=False)
open('imgs.txt','w').write('\n'.join(f'{a} {b}' for a,b in imgs))
print(json.dumps(exams[4]['questions'][19:21],ensure_ascii=False,indent=1)[:1600])
