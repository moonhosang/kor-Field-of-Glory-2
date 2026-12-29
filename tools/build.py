"""번역문(work/ko_*.json), 글꼴, 아이콘을 work/payload.bin 하나로 묶는다. 게임 파일은 필요 없다.
글꼴 원본: fonts/NotoSansKR-VF.ttf, fonts/NotoSerifKR-VF.ttf (없으면 Windows 글꼴 폴더에서 찾음)"""
import glob,io,json,math,os,struct,unicodedata,zlib
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
from PIL import Image,ImageDraw
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R)
T={}
for f in sorted(glob.glob('work/ko_*.json')):T.update(json.load(open(f,encoding='utf-8')))
# 한글 글꼴에 없는 악센트 문자는 기본 글자로 (š -> s)
fold=lambda v:''.join(c if ord(c)<256 or ord(c)>=0x2000 else ''.join(x for x in unicodedata.normalize('NFD',c) if ord(x)<256) for c in v)
T={k:fold(v) for k,v in T.items()}
# 엔진의 확장 문자 목록: 라틴 문자 + KS X 1001 완성형 2350자 + 번역문에 쓰인 문자
chars=set(range(256))|{0x100,0x101,0x107,0x10d,0x113,0x119,0x11b,0x11f,0x12b,0x130,0x131,0x142,0x14d,0x151,0x153,0x159,0x15a,0x15b,0x15f,0x160,0x161,0x16b,0x17d,0x17e,0x2be,0x2bf,0x303,0x1e2a,0x1e2b,0x1e63,0x1e6d,0x200b,0x2013,0x2019,0x201c,0x201d,0x2026} # 게임 텍스트에 실제로 쓰인 라틴 문자와 부호
chars|={ord(bytes([a,b]).decode('euc-kr')) for a in range(0xB0,0xC9) for b in range(0xA1,0xFF)}
chars|={ord(c) for v in T.values() for c in v}
files={'Core/EXTENDED.DAT':b''.join(struct.pack('<H',c) for c in sorted(chars))}
def src(n):
    for d in('fonts','C:/Windows/Fonts'):
        if os.path.exists(f'{d}/{n}'):return f'{d}/{n}'
    raise SystemExit('글꼴이 없습니다: '+n)
for name,vf,w in(('KRSans','NotoSansKR-VF.ttf',450),('KRSansBold','NotoSansKR-VF.ttf',700),('KRSerif','NotoSerifKR-VF.ttf',700)):
    t=TTFont(src(vf),recalcTimestamp=False)
    o=subset.Options();o.layout_features=[];o.hinting=False;o.name_IDs=['*']
    s=subset.Subsetter(o);s.populate(unicodes=chars);s.subset(t)
    t=instancer.instantiateVariableFont(t,{'wght':w})
    u=t['head'].unitsPerEm;a,d=round(u*.93),round(u*.24) # 원래 글꼴(Droid Sans)과 비슷한 줄 높이
    h=t['hhea'];h.ascent,h.descent,h.lineGap=a,-d,0
    q=t['OS/2'];q.sTypoAscender,q.sTypoDescender,q.sTypoLineGap,q.usWinAscent,q.usWinDescent=a,-d,0,a,d
    b=io.BytesIO();t.save(b);files[f'Core/{name}.ttf']=b.getvalue()
K=8
def button(k,gray):
    """테두리 단추 안의 태극기 (64x63)"""
    W,H=64*K,63*K;i=Image.new('RGBA',(W,H));d=ImageDraw.Draw(i);cx,cy=31.5*K,31*K
    disc=lambda r,f:d.ellipse([cx-r*K,cy-r*K,cx+r*K,cy+r*K],fill=f)
    disc(30,(40,34,30,255));disc(29,(122,110,98,255));disc(26.5,(52,45,40,255));disc(25.5,'white')
    r=12.5*K;a=math.degrees(math.atan2(2,3));red,blue='#CD2E3A','#0047A0'
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=blue);d.pieslice([cx-r,cy-r,cx+r,cy+r],180+a,360+a,fill=red)
    c,s=math.cos(math.radians(a))*r/2,math.sin(math.radians(a))*r/2
    for x,y,f in((cx-c,cy-s,red),(cx+c,cy+s,blue)):d.ellipse([x-r/2,y-r/2,x+r/2,y+r/2],fill=f)
    for sx,sy,bits in((-1,-1,'111'),(1,1,'000'),(1,-1,'010'),(-1,1,'101')):
        ux,uy=sx*3/math.sqrt(13),sy*2/math.sqrt(13);px,py=-uy,ux
        for n,bit in enumerate(bits):
            m=r*(1.3+n*.24);x,y=cx+ux*m,cy+uy*m
            for lo,hi in([(-.42,.42)] if bit=='1' else[(-.42,-.05),(.05,.42)]):
                d.line([x+px*r*lo,y+py*r*lo,x+px*r*hi,y+py*r*hi],fill='black',width=int(r*.15))
    i=i.resize((64,63),Image.LANCZOS);al=i.getchannel('A')
    if gray:i=Image.blend(i.convert('L').convert('RGBA'),i,.35)
    i=i.convert('RGB').point(lambda v:min(255,int(v*k))).convert('RGBA');i.putalpha(al);return i
def dds(i):b=io.BytesIO();i.save(b,'DDS',pixel_format='DXT5');return b.getvalue()
files['Data/UI/Textures/langicon_kor.dds']=dds(button(1,False))
m=Image.new('RGBA',(128,126))
for x,y,k,g in((0,0,.9,False),(64,0,1.08,False),(0,63,.6,False),(64,63,.6,True)):m.paste(button(k,g),(x,y))
files['Data/UI/Textures/lang_kor.dds']=dds(m)
o=io.BytesIO();S=lambda b:o.write(struct.pack('<i',len(b))+b)
o.write(struct.pack('<i',len(files)))
for p in sorted(files):S(p.encode());S(files[p])
o.write(struct.pack('<i',len(T)))
for h in sorted(T):S(h.encode());S(T[h].encode('utf-8'))
z=zlib.compressobj(9,zlib.DEFLATED,-15);d=z.compress(o.getvalue())+z.flush()
open('work/payload.bin','wb').write(d);print('번역',len(T),'문자',len(chars),'payload',len(d))
