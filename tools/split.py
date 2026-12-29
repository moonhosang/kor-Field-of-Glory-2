"""미번역 고유 문장을 work/src_XX.tsv (ID, 파일, 원문, 주석) 로 나눈다."""
import os,re,glob
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));G=os.path.dirname(P)
R=re.compile(r'^\s*([A-Za-z0-9_\-]+)\s*,\s*"(.*?)"\s*,?\s*(?://\s*(.*))?')
done={l.split('\t')[0] for f in glob.glob(P+'/work/menu_src.tsv') for l in open(f,encoding='utf-8')}
order=['Data/Text']+sorted('Campaigns/'+d for d in os.listdir(G+'/Campaigns'))+sorted('Multiplayer/'+d for d in os.listdir(G+'/Multiplayer'))
rows=[];skip=0
for d in order:
    if not os.path.isdir(f'{G}/{d}'):continue
    for f in sorted(os.listdir(f'{G}/{d}'),key=str.lower):
        if not re.fullmatch(r'text\d+\.txt',f,re.I):continue
        for l in open(f'{G}/{d}/{f}',encoding='utf-16'):
            m=R.match(l)
            if not m or not m[2] or m[2] in done:continue
            done.add(m[2])
            if (d=='Data/Text' and f.lower() in('text6.txt','text7.txt')) or not re.search('[A-Za-z]{2}',m[2]) or re.match(r'IDS_(GENERAL|LANG_KOR|EXTENTSTRING)\d*$',m[1]):skip+=1;continue
            rows.append((m[1],f'{d}/{f}',m[2],(m[3] or '').strip()))
print('남음',len(rows),sum(len(r[2]) for r in rows),'제외',skip)
os.makedirs(P+'/work/src',exist_ok=True)
for f in glob.glob(P+'/work/src/src_*.tsv'):os.remove(f)
tot=sum(len(r[2])+12 for r in rows);N=9;c=0;b=[[] for _ in range(N)]
for r in rows:b[min(N-1,c*N//tot)].append(r);c+=len(r[2])+12
for i,x in enumerate(b,1):
    open(f'{P}/work/src/src_{i:02}.tsv','w',encoding='utf-8',newline='\n').write(''.join(f'{n}\t'+'\t'.join((r[0],r[1].replace('Campaigns/','C/').replace('Data/Text/','').replace('Multiplayer/','M/'),r[2],r[3])).rstrip('\t')+'\n' for n,r in enumerate(x,1)))
    print(i,len(x),sum(len(r[2]) for r in x),x[0][:2],x[-1][:2])
