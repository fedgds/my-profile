# Đánh dấu ngữ pháp trong từng câu của đề -> ../topik-grammar.js   (chạy trong thư mục topik/)
# Mỗi đoạn: [[id, chỉ số từ, đầu, cuối, chỉ số từ, đầu, cuối, ...], ...] — khớp thứ tự các span.w mà topik.html tạo ra.
import json,re,collections,sys
from kiwipiepy import Kiwi
kiwi=Kiwi()
MACRO={'V':'VV|VX|XSV','A':'VA|XSA|VXA','N':'NNG|NNP|NNB|NR|NP|XSN','E':'EC|EF|ETM|ETN|EP'}
def tok(t):
    """-> (regex, kind)"""
    kind='m'; opt=False
    if t=='...': return r'(?:[ ]?;[^;/ ]+/[A-Z]+){1,12}?','gap'
    if t[0]=='<': kind='pre'; t=t[1:]
    elif t[0]=='>': kind='post'; t=t[1:]
    if t[-1]=='?': opt=True; t=t[:-1]
    sp=' ' if t[0]=='_' else '[ ]?'   # _ = bắt buộc có dấu cách phía trước
    t=t.lstrip('_')
    form,tag=t.rsplit('/',1)
    tags='|'.join(MACRO.get(x,x) for x in tag.split('|'))
    f='[^;/ ]+' if form in('','*') else '[^;/ ]+'+re.escape(form[1:]) if form[0]=='*' else '(?:'+'|'.join(re.escape(x) for x in form.split('|'))+')'
    r=sp+r';%s/(?:%s)(?=[; ]|$)'%(f,tags)
    return r,kind+('?' if opt else '')
def compile_rule(s):
    out=[]; 
    # split tokens on spaces; TAG lists may contain '|', optional '?' after tag
    toks=[]
    for t in s.split():
        if '/' not in t and t!='...' : continue
        toks.append(t)
    rx=''; n=0
    for t in toks:
        # "JX?" / "JX|JKO?" optional marker is last char
        r,k=tok(t)
        if k=='pre': rx+='(?:'+r+')'
        elif k=='post': rx+='(?='+r+')'
        elif k=='gap': rx+=r
        elif k.endswith('?'): rx+='(?:(?P<g%d>%s))?'%(n,r); n+=1
        else: rx+='(?P<g%d>%s)'%(n,r); n+=1
    return re.compile(rx),n
RULES=[]
for line in open('gloss/grammar_rules.txt',encoding='utf-8'):
    line=line.strip()
    if not line or line[0]=='#': continue
    i,p=line.split(' = ',1); rx,n=compile_rule(p); RULES.append((i.strip(),rx,n,p))
EXTRA={}
for line in open('gloss/grammar_extra.txt',encoding='utf-8'):
    line=line.rstrip('\n')
    if not line or line[0]=='#': continue
    k,l,p,m,e,t=line.split('|'); EXTRA[k]=[l,p,m,e,t]
for r in RULES:
    for i in r[0].split('+'): assert not i.startswith('x:') or i[2:] in EXTRA,i

def clean(h):
    """same transformation as sanitize()+wordify(): plain text + positions where an element starts/ends"""
    def join(m):
        before=h2[max(0,m.start()-3):m.start()]
        return '<br>' if re.search(r'[.?!)）"”」]\s*$',before) else ' '
    h2=h
    h2=re.sub(r'</br>\s*(?=[^(（《<㉠-㉣\s])',join,h2)
    out='';cuts=set();pos=0
    for m in re.finditer(r'</?(u|br|div)\b[^>]*/?>',h2,re.I):
        out+=h2[pos:m.start()]; pos=m.end()
        if m[1].lower()=='u': cuts.add(len(out))
        else: out+='\n'
    out+=h2[pos:]
    return out.replace('\u00a0',' '),cuts
def words(t,cuts):
    res=[]
    edges=sorted(cuts|{0,len(t)})
    segs=[]
    for a,b in zip(edges,edges[1:]):
        p=a
        for m in re.finditer(r'\s+|[()（）《》「」\[\]]+',t[a:b]):
            segs.append((p,a+m.start())); p=a+m.end()
        segs.append((p,b))
    for a,b in segs:
        s=t[a:b]; m=re.match(r'^([^가-힣]*)([가-힣](?:.*[가-힣])?)([^가-힣]*)$',s,re.S)
        if not m or re.match(r'^[가나다라]$',m[2]): continue
        res.append((a+m.start(2),a+m.end(2)))
    return res
CTX=collections.defaultdict(list); STAT=collections.defaultdict(list); UNC=collections.Counter(); UNCX={}
cache={}
def analyze(h,tagname):
    t,cuts=clean(h)
    if not re.search('[가-힣]',t): return []
    if h in cache: return cache[h]
    W=words(t,cuts)
    found=[]
    # each line separately; blanks "(   )" and ㉠ markers break patterns
    for line in re.finditer(r'[^\n]+',t):
        L0=line.start(); s=line.group()
        toks=kiwi.tokenize(s)
        S='';pos=[]  # (start in S, end in S, char start, char end)
        prev=0
        for x in toks:
            tag=x.tag.split('-')[0]
            if tag.startswith('S') : S+=' ;·/%s'%('SY'); pos.append((len(S)-5,len(S),-1,-1)); prev=x.start+x.len; continue
            if x.start>prev: S+=' '
            a=len(S); S+=';%s/%s'%(x.form.replace('/',''),tag); pos.append((a,len(S),L0+x.start,L0+x.start+max(1,x.len))); prev=x.start+x.len
        ms=[]
        for ri,(gid,rx,n,p) in enumerate(RULES):
            for m in rx.finditer(S):
                cs=[]
                for g in range(n):
                    if m.group('g%d'%g) is None: continue
                    for (a,b,c,d) in pos:
                        if c>=0 and a<m.end('g%d'%g) and b>m.start('g%d'%g): cs.append((a,c,d))
                if cs: ms.append((-len(set(cs)),ri,gid,sorted(set(cs))))
        ms.sort(key=lambda x:(x[0],x[1]))
        used=set()
        for k,ri,gid,cs in ms:
            if any(c[0] in used for c in cs): continue
            used|={c[0] for c in cs}
            if gid!='-': found.append((gid,cs,s))
        for (a,b,c,d) in pos:
            m=re.match(r';(.+)/(EC|EF|ETM|ETN|EP|JX|JKB)$',S[a:b])
            if m and a not in used: UNC[S[a:b]]+=1; UNCX.setdefault(S[a:b],s[max(0,c-L0-8):d-L0+6])
    res=[]
    for gid,cs,s in found:
        chars={i for _,c,d in cs for i in range(c,d)}
        item=[gid]
        for wi,(a,b) in enumerate(W):
            z=[i for i in range(a,b) if i in chars]
            if z: item+=[wi,min(z)-a,max(z)+1-a]
        if len(item)>1:
            res.append(item)
            CTX[gid].append(s); STAT[gid].append(' '.join(t[W[item[j]][0]:W[item[j]][0]+item[j+1]]+'['+t[W[item[j]][0]+item[j+1]:W[item[j]][0]+item[j+2]]+']'+t[W[item[j]][0]+item[j+2]:W[item[j]][1]] for j in range(1,len(item),3)))
    res.sort(key=lambda r:(r[1],r[2]))
    r=[len(W),res]; cache[h]=r
    return r
ex=json.load(open('exams.json',encoding='utf-8')); imgt=json.load(open('imgtext.json',encoding='utf-8'))
OUT={}
for e in ex:
    for q in e['questions']:
        o={}
        if q.get('passage') and '공개하지 않습니다' not in q['passage']: o['p']=analyze(q['passage'],'p')
        if q['q'] and (not q.get('passage') or '보기' in q['q']): o['q']=analyze(q['q'],'q')
        if q.get('img'): o['i']=analyze(imgt[q['img']],'i')
        for i,x in enumerate(q['opts']):
            if isinstance(x,str): o['o%d'%i]=analyze(x,'o')
        OUT['%s-%s'%(e['no'],q['n'])]={k:v for k,v in o.items() if v and v[1]}
open('../topik-grammar.js','w',encoding='utf-8',newline='\n').write(
 '// Ngữ pháp trong từng câu của đề TOPIK II (tạo bởi topik/tools/4_grammar.py)\n// TOPIK_GX: mục ngoài 2A–4B [cấp, mẫu, nghĩa, ví dụ, dịch]; mục trong sách lấy từ grammar-data.js\nconst TOPIK_GX='
 +json.dumps({k:v for k,v in EXTRA.items() if any('x:'+k==g for g in STAT)},ensure_ascii=False,separators=(',',':'))
 +';\nconst TOPIK_GR='+json.dumps(OUT,ensure_ascii=False,separators=(',',':'))+';\n')
if __name__=='__main__':
    import random; random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1)
    print('marks',sum(len(v) for v in STAT.values()),'types',len(STAT))
    for g in sorted(STAT): print(g,len(STAT[g]),' / '.join(random.sample(STAT[g],min(5,len(STAT[g])))))
    for g in sys.argv[2:]: print('##',g,' // '.join(a+' <'+b.strip()[:60]+'>' for a,b in list(zip(STAT[g],CTX[g]))[:22]))
    print('UNCOVERED',[(k,v,UNCX[k]) for k,v in UNC.most_common(90)])
