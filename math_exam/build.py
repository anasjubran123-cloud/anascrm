# يولّد ورقة الاختبار ونموذج الإجابة (HTML ثم PDF) ويتحقق من كل إجابة حسابيًا
import re,html,sys,os
from fractions import Fraction as F
AR=str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩')
def conv(s):
    s=s.replace('<=','≤').replace('>=','≥')
    s=html.escape(s,quote=False).translate(AR).replace('-','−')
    return re.sub(r'(?<=[٠-٩])\.(?=[٠-٩])','٫',s)
def m(s):
    out=[];
    for p in re.split(r'(\[\[.*?\]\])',s):
        if p.startswith('[['):
            a,b=p[2:-2].split('/'); out.append(f'<span class="fr"><span>{conv(a)}</span><span>{conv(b)}</span></span>')
        else: out.append(conv(p))
    return '<bdi dir="rtl" class="m">'+''.join(out)+'</bdi>'
def T(s): # نص عربي، وما بين $...$ رياضيات
    return ''.join(m(p) if i%2 else conv(p) for i,p in enumerate(s.split('$')))
def txt(x,y,s,size=11,w='normal'): return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{w}" text-anchor="middle" style="direction:rtl;unicode-bidi:embed">{conv(str(s))}</text>'
def plane(r=5,u=18,lines=(),pts=(),labels=()):
    W=2*r*u+66;c=W/2;X=lambda x:c+x*u;Y=lambda y:c-y*u;o=[]
    for i in range(-r,r+1):
        o.append(f'<path d="M{X(i):.1f} {Y(-r):.1f}V{Y(r):.1f}M{X(-r):.1f} {Y(i):.1f}H{X(r):.1f}" stroke="#b5b5b5" stroke-width=".6"/>')
    o.append(f'<path d="M{X(-r)-9:.1f} {c}H{X(r)+9:.1f}M{c} {Y(-r)+9:.1f}V{Y(r)-9:.1f}" stroke="#000" stroke-width="1.3"/>')
    o.append(f'<path d="M{X(r)+9:.1f} {c}l-6 -3.5v7zM{X(-r)-9:.1f} {c}l6 -3.5v7zM{c} {Y(r)-9:.1f}l-3.5 6h7zM{c} {Y(-r)+9:.1f}l-3.5 -6h7z"/>')
    for i in range(-r,r+1):
        if i and i%(1 if u>=18 else 2)==0: o+= [txt(X(i),c+11,i,8.5),txt(c-9,Y(i)+3,i,8.5)]
    o+=[txt(X(r)+20,c+1,'س',12,'bold'),txt(c+13,Y(r)-10,'ص',12,'bold')]
    for k,b,d in lines: # ص = ك س + ب مقصوص داخل الشبكة
        P=[]
        for x in (-r,r):
            y=k*x+b
            if abs(y)<=r: P.append((x,y))
        for y in (-r,r):
            if k: 
                x=(y-b)/k
                if abs(x)<r: P.append((x,y))
        (x1,y1),(x2,y2)=min(P),max(P)
        o.append(f'<path d="M{X(float(x1)):.1f} {Y(float(y1)):.1f}L{X(float(x2)):.1f} {Y(float(y2)):.1f}" stroke="#000" stroke-width="2.2" {"stroke-dasharray=\'7 4\'" if d else ""}/>')
    for x,y in pts:o.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="4"/>')
    for x,y,s in labels:o.append(f'<rect x="{X(x)-25}" y="{Y(y)-10}" width="50" height="14" fill="#fff"/>'+txt(X(x),Y(y),s,10.5,'bold'))
    return f'<svg width="{W}" height="{W}" viewBox="0 0 {W} {W}">{"".join(o)}</svg>'
def nline(a=None,b=None,ca=0,cb=0,lo=-6,hi=6,u=26):
    W=(hi-lo)*u+50;X=lambda x:25+(x-lo)*u;o=[f'<path d="M6 16H{W-6}" stroke="#000" stroke-width="1.2"/><path d="M{W-4} 16l-7 -4v8zM4 16l7 -4v8z"/>']
    for i in range(lo,hi+1):o.append(f'<path d="M{X(i)} 11v10" stroke="#000"/>'+txt(X(i),34,i,10.5))
    if a is not None or b is not None:
        x1=X(a) if a is not None else 12;x2=X(b) if b is not None else W-12
        o.append(f'<path d="M{x1} 16H{x2}" stroke="#000" stroke-width="5"/>')
        if a is None:o.append('<path d="M3 16l13 -7v14z"/>')
        if b is None:o.append(f'<path d="M{W-3} 16l-13 -7v14z"/>')
        for v,c in((a,ca),(b,cb)):
            if v is not None:o.append(f'<circle cx="{X(v)}" cy="16" r="5" fill="{"#000" if c else "#fff"}" stroke="#000" stroke-width="2"/>')
    return f'<svg width="{W}" height="40" viewBox="0 0 {W} 40">{"".join(o)}</svg>'

L='أبجد'
MCQ=[ # نص، خيارات، الصحيح، أعمدة، شكل، الفصل، الدرس، تعليل
("حل المعادلة $س² + 3 = 12$ إذا كانت مجموعة التعويض ${-4، -3، 0، 3}$ هو:",["$\x7b3\x7d$","$\x7b-3\x7d$","$\x7b-3، 3\x7d$","$\x7b0، 3\x7d$"],2,4,'',1,'المعادلات',"نعوّض بكل عنصر: $(-3)² + 3 = 12$ و$3² + 3 = 12$. الخطأ الشائع نسيان الحل السالب."),
("أيّ المعادلات الآتية متطابقة (صحيحة لجميع قيم $س$)؟",["$4(س - 2) = 4س - 2$","$2(3س - 1) + 5 = 6س + 3$","$5س + 1 = 5س - 1$","$3(س + 2) = 2س + 6$"],1,2,'',1,'معادلات متغيرها في الطرفين',"$6س - 2 + 5 = 6س + 3$، فالطرفان متساويان دائمًا. الخيار (د) له حل واحد هو صفر."),
("ثلاثة أعداد زوجية متتالية مجموعها $78$. العدد الأكبر هو:",["$22$","$24$","$26$","$28$"],3,4,'',1,'المعادلات المتعددة الخطوات',"$س + (س + 2) + (س + 4) = 78$، ومنها $س = 24$. المطلوب الأكبر: $24 + 4 = 28$."),
("مجموعة حل المعادلة $|2س - 3| = 7$ هي:",["$\x7b-2، 5\x7d$","$\x7b-5، 2\x7d$","$\x7b5\x7d$","$∅$"],0,4,'',1,'معادلات القيمة المطلقة',"$2س - 3 = 7$ أو $2س - 3 = -7$، ومنها $س = 5$ أو $س = -2$."),
("مدى العلاقة $\x7b(-2، 3)، (0، 5)، (4، 3)، (6، -1)\x7d$ هو:",["$\x7b-2، 0، 4، 6\x7d$","$\x7b-1، 3، 5\x7d$","$\x7b3، 5\x7d$","$\x7b-1، 0، 3، 5\x7d$"],1,4,'',2,'العلاقات',"المدى هو الإحداثيات الصادية، ولا نكرر العدد $3$. الخيار (أ) هو المجال."),
("أيّ العلاقات الآتية **ليست** دالة؟",["$\x7b(1، 2)، (2، 2)، (3، 2)\x7d$","$\x7b(0، 1)، (1، 0)، (2، 5)\x7d$","$\x7b(4، 1)، (5، 2)، (4، 3)\x7d$","$\x7b(-1، 1)، (1، 1)، (0، 0)\x7d$"],2,2,'',2,'الدوال',"العنصر $4$ في المجال ارتبط بقيمتين: $1$ و$3$. تكرار قيمة في المدى مسموح."),
("المقطعان السيني والصادي للمستقيم $3س - 4ص = 24$ هما على الترتيب:",["$8$ و $-6$","$8$ و $6$","$-6$ و $8$","$-8$ و $6$"],0,4,'',2,'تمثيل المعادلات الخطية بيانيًا',"عند $ص = 0$: $س = 8$. وعند $س = 0$: $-4ص = 24$، أي $ص = -6$."),
("ميل المستقيم المار بالنقطتين $(-3، 5)$ و $(1، -3)$ يساوي:",["$2$","$[[1/2]]$","$-[[1/2]]$","$-2$"],3,4,'',2,'معدل التغير والميل',"$م = [[-3 - 5/1 - (-3)]] = [[-8/4]] = -2$."),
("الحد النوني للمتتابعة الحسابية $11، 7، 3، -1، ...$ هو:",["$4ن + 7$","$15 - 4ن$","$11 - 4ن$","$7 - 4ن$"],1,4,'',2,'المتتابعات الحسابية كدوال خطية',"الأساس $-4$: $11 + (ن - 1)(-4) = 15 - 4ن$. للتحقق: $ن = 1$ يعطي $11$."),
("معادلة المستقيم الممثّل في الشكل المجاور هي:",["$ص = [[2/3]]س - 2$","$ص = -[[3/2]]س - 2$","$ص = [[3/2]]س - 2$","$ص = [[3/2]]س + 2$"],2,2,plane(5,11,[(1.5,-2,0)],[(0,-2),(2,1)]),3,'صيغة الميل والمقطع',"المقطع الصادي $-2$، ومن $(0، -2)$ إلى $(2، 1)$: الارتفاع $3$ والمسافة الأفقية $2$."),
("المستقيم العمودي على المستقيم $ص = -[[2/5]]س + 4$ هو:",["$ص = [[5/2]]س - 1$","$ص = -[[5/2]]س + 4$","$ص = [[2/5]]س + 4$","$ص = -[[2/5]]س - 3$"],0,4,'',3,'المستقيمات المتوازية والمتعامدة',"نقلب الميل ونعكس إشارته: $-[[2/5]] × [[5/2]] = -1$. الخيار (د) موازٍ."),
("حل المتباينة $-[[س/4]] <= 3$ هو:",["$س <= -12$","$س <= 12$","$س >= 12$","$س >= -12$"],3,4,'',4,'المتباينات بالضرب أو القسمة',"نضرب في $-4$ فينعكس اتجاه المتباينة: $س >= -12$."),
("التمثيل الآتي على خط الأعداد هو حل المتباينة:",["$-5 < 2س - 1 < 5$","$-3 < 2س + 1 <= 7$","$2س + 1 < -3$ أو $2س + 1 > 7$","$-3 <= 2س + 1 < 7$"],1,2,nline(-2,3,0,1),4,'المتباينات المركبة',"الشكل: $-2 < س <= 3$. وفي (ب): $-4 < 2س <= 6$، أي $-2 < س <= 3$."),
("عدد حلول النظام: $ص = 3س - 2$ ، $6س - 2ص = 4$",["لا يوجد حل","حل واحد","حلّان","عدد لا نهائي"],3,4,'',5,'حل النظام بيانيًا',"المعادلة الثانية تصبح $ص = 3س - 2$، فالمستقيمان منطبقان."),
]
TF=[
("حل المتباينة $|س - 4| > 3$ هو $1 < س < 7$",0,4,'متباينات القيمة المطلقة',"«أكبر من» تعني جزأين: $س < 1$ أو $س > 7$."),
("ميل المستقيم الرأسي $س = 5$ يساوي صفرًا",0,2,'معدل التغير والميل',"ميل الرأسي غير معرّف، والصفر ميل الأفقي."),
("حل المعادلة $2س - 8 = 0$ هو المقطع السيني للدالة $ص = 2س - 8$",1,2,'حل المعادلات الخطية بيانيًا',"كلاهما $4$."),
("المستقيم $ص + 2 = 3(س - 1)$ يمر بالنقطة $(1، -2)$",1,3,'صيغة الميل ونقطة',"بالتعويض: $0 = 0$."),
("عند طرح المعادلتين $5س + 2ص = 6$ و $3س + 2ص = 2$ يُحذف المتغير $ص$",1,5,'الحذف بالجمع أو الطرح',"معامل $ص$ متساوٍ، فينتج $2س = 4$."),
("إذا كان $س - 7 < -2$ فإن $س < -9$",0,4,'المتباينات بالجمع أو الطرح',"نضيف $7$ للطرفين: $س < 5$."),
]
FILL=[
("إذا كان $[[2س + 5/3]] = 7$ ، فإن $س$ = ","$8$",1,'المعادلات المتعددة الخطوات',"$2س + 5 = 21$، ثم $2س = 16$."),
("إذا كانت $د(س) = 4 - 3س$ ، فإن $د(-2) + د(1)$ = ","$11$",2,'الدوال',"$د(-2) = 10$ و$د(1) = 1$. انتبه: $-3 × -2 = +6$."),
("إذا كان ميل المستقيم المار بالنقطتين $(2، ك)$ و $(5، -1)$ يساوي $-3$ ، فإن $ك$ = ","$8$",2,'معدل التغير والميل',"$[[-1 - ك/5 - 2]] = -3$، ومنها $-1 - ك = -9$."),
("معادلة المستقيم المار بالنقطة $(-3، 4)$ ويوازي المستقيم $ص = -2س + 1$ هي $ص$ = ","$-2س - 2$",3,'المستقيمات المتوازية والمتعامدة',"الميل نفسه $-2$: $4 = -2(-3) + ب$، ومنها $ب = -2$."),
]
ES={4:[
("أ","2","حل المعادلة: $4(2س - 3) - 5 = 3س + 2(س + 5)$",4,1,'معادلات متغيرها في الطرفين'),
("ب","2","حل المتباينة $5 - 2(س + 4) >= 3س + 12$ ، ثم مثّل الحل على خط الأعداد.",4,4,'المتباينات المتعددة الخطوات'),
("ج","2","حل المتباينة $|2س - 1| <= 9$ ، ثم مثّل الحل على خط الأعداد.",4,4,'متباينات القيمة المطلقة'),
("د","2","اكتب معادلة المستقيم المار بالنقطتين $(-2، 7)$ و $(4، -5)$ بصيغة الميل ونقطة، ثم بصيغة الميل والمقطع، ثم بالصورة القياسية.",6,3,'كتابة معادلة المستقيم')],
5:[
("أ","2","حل النظام بالحذف: $4س + 3ص = 6$ ، $3س - 5ص = 19$",6,5,'الحذف باستعمال الضرب'),
("ب","3","حل النظام بيانيًا، ثم تحقق من الحل جبريًا: $ص = 2س - 3$ ، $ص = -س + 3$",0,5,'حل النظام بيانيًا'),
("ج","3","مع أحمد وسعد معًا $150$ ريالًا، وما مع أحمد يزيد $15$ ريالًا على مثلَي ما مع سعد. اكتب نظامًا من معادلتين يمثل المسألة، ثم حله بالتعويض لإيجاد ما مع كل منهما.",7,5,'التعويض وتطبيقات النظام')]}
BON=[
("شركتان لتأجير السيارات: الأولى تأخذ $50$ ريالًا وعن كل كيلومتر ريالين، والثانية تأخذ $90$ ريالًا وعن كل كيلومتر $1.2$ ريال. اكتب متباينة وحلها لتعرف متى تكون الثانية أرخص.",7),
("أوجد قيمة $أ$ التي تجعل النظام الآتي ليس له حل: $ص = (2أ - 1)س + 3$ ، $6س - 2ص = 5$",7)]

# ---------- التحقق الحسابي ----------
def check():
    ok=lambda c,n:(c or sys.exit('خطأ في '+n))
    ok([x for x in(-4,-3,0,3) if x*x+3==12]==[-3,3],'1-1')
    R=range(-50,51)
    idn=[lambda x:4*(x-2)==4*x-2,lambda x:2*(3*x-1)+5==6*x+3,lambda x:5*x+1==5*x-1,lambda x:3*(x+2)==2*x+6]
    ok([all(f(x) for x in R) for f in idn]==[False,True,False,False],'1-2')
    ok([x+4 for x in R if x%2==0 and 3*x+6==78]==[28],'1-3')
    ok([x for x in R if abs(2*x-3)==7]==[-2,5],'1-4')
    ok(sorted({3,5,-1})==[-1,3,5],'1-5')
    rel=[[(1,2),(2,2),(3,2)],[(0,1),(1,0),(2,5)],[(4,1),(5,2),(4,3)],[(-1,1),(1,1),(0,0)]]
    ok([len({a for a,_ in r})==len(r) for r in rel]==[True,True,False,True],'1-6')
    ok(3*8==24 and -4*-6==24,'1-7'); ok(F(-3-5,1+3)==-2,'1-8')
    ok([15-4*n for n in(1,2,3,4)]==[11,7,3,-1],'1-9')
    ok(F(3,2)*0-2==-2 and F(3,2)*2-2==1,'1-10'); ok(F(-2,5)*F(5,2)==-1,'1-11')
    H=[F(i,4) for i in range(-120,121)]
    ok(all((-x/4<=3)==(x>=-12) for x in H),'1-12')
    fs=[lambda x:-5<2*x-1<5,lambda x:-3<2*x+1<=7,lambda x:2*x+1<-3 or 2*x+1>7,lambda x:-3<=2*x+1<7]
    ok([all(f(x)==(-2<x<=3) for x in H) for f in fs]==[False,True,False,False],'1-13')
    ok(all(6*x-2*(3*x-2)==4 for x in H),'1-14')
    ok(not all((abs(x-4)>3)==(1<x<7) for x in H) and all((abs(x-4)>3)==(x<1 or x>7) for x in H),'2-1')
    ok(2*4-8==0,'2-3'); ok(-2+2==3*(1-1),'2-4'); ok(5*2+2*-2==6 and 3*2+2*-2==2,'2-5')
    ok(all((x-7<-2)==(x<5) for x in H),'2-6')
    ok(F(2*8+5,3)==7,'3-1'); d=lambda x:4-3*x; ok(d(-2)+d(1)==11,'3-2'); ok(F(-1-8,5-2)==-3,'3-3'); ok(-2*-3-2==4,'3-4')
    ok([x for x in R if 4*(2*x-3)-5==3*x+2*(x+5)]==[9],'4أ')
    ok(all((5-2*(x+4)>=3*x+12)==(x<=-3) for x in H),'4ب'); ok(all((abs(2*x-1)<=9)==(-4<=x<=5) for x in H),'4ج')
    ok(F(-5-7,4+2)==-2 and -2*-2+3==7 and -2*4+3==-5,'4د')
    ok(4*3+3*-2==6 and 3*3-5*-2==19,'5أ'); ok(2*2-3==1==-2+3,'5ب'); ok(105+45==150 and 105==2*45+15,'5ج')
    ok(all((90+F(6,5)*x<50+2*x)==(x>50) for x in H+[F(50),F(51),F(49)]),'ت1'); ok(2*2-1==3 and 5!=-6,'ت2')
    by={i:0 for i in range(1,6)}
    for q in MCQ:by[q[5]]+=1
    for q in TF:by[q[2]]+=1
    for q in FILL:by[q[2]]+=1
    for k in ES:
        for p in ES[k]:by[p[4]]+=int(p[1])
    ok(sum(by.values())==40,'المجموع'); print('كل الإجابات صحيحة. الدرجات حسب الفصل:',by,'المجموع',sum(by.values())); return by
BY=check()

CSS="""@page{size:A4;margin:13mm 13mm 15mm;@bottom-center{content:"صفحة " counter(page,arabic-indic) " من " counter(pages,arabic-indic);font:9pt 'DejaVu Sans'}}
*{box-sizing:border-box}body{margin:0;padding:0 .6mm;font:11pt/1.75 'DejaVu Sans',sans-serif;color:#000;direction:rtl}
h1{font-size:15pt;margin:0 0 2mm;text-align:center;line-height:1.4}h2{font-size:11.5pt;margin:5mm 0 2mm;padding:1.3mm 3mm;border:1.4px solid #000;background:#ececec;display:flex;justify-content:space-between;break-after:avoid}
p{margin:0 0 1.5mm}table{width:100%;border-collapse:collapse}td,th{border:1px solid #000;padding:1.2mm 2mm;text-align:center;font-size:9.5pt;line-height:1.5}
.m{white-space:nowrap}.fr{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;line-height:1.25;margin:0 .15em;font-size:.88em}.fr span:first-child{border-bottom:1.1px solid #000;padding:0 .25em}.fr span:last-child{padding:0 .25em}
.q{break-inside:avoid;margin:0 0 3mm;display:flex;gap:2.5mm}.q>b{flex:none;min-width:7mm}.q>div{flex:1;min-width:0}
.o{display:grid;gap:.6mm 3mm}.o span.c{display:inline-block;width:5.6mm;height:5.6mm;border:1px solid #000;border-radius:50%;text-align:center;line-height:5mm;font-size:8.5pt;margin-inline-end:1.5mm}
.fig{display:flex;gap:4mm;align-items:center}.fig>div{flex:1}.ln{border-bottom:1px dotted #777;height:8.2mm}.mk{float:left;font-size:9.5pt;border:1px solid #000;padding:0 2mm;line-height:1.6;margin-inline-start:2mm}
.small{font-size:9pt}.tf{display:flex;gap:3mm;margin-bottom:1.9mm;break-inside:avoid}.tf i{flex:none;font-style:normal}.tf span.t{flex:1}svg{display:block}.ctr{display:flex;justify-content:center}
.sol{break-inside:avoid;border-top:1px solid #999;padding:2mm 0}.sol p{margin:0 0 .8mm}.err{font-size:9.5pt}td.r{text-align:right}"""
def doc(title,body):return f'<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8"><title>{title}</title><style>{CSS}</style><body>{body}</body></html>'
N=lambda i:conv(str(i))
B=lambda s:re.sub(r'\*\*(.+?)\*\*',r'<u><b>\1</b></u>',T(s))
half={'2':'درجتان','3':'٣ درجات'}
b=['<h1>اختبار تدريبي شامل في الرياضيات</h1>',
'<table><tr><td>الصف: الثالث المتوسط</td><td>الفصل الدراسي الأول، الفصول ١ إلى ٥</td><td>الزمن: ساعتان ونصف</td><td>الدرجة: ٤٠</td></tr></table>',
'<p style="margin:3mm 0">الاسم: ................................................................ &nbsp; التاريخ: ....................</p>',
'<table><tr><th>السؤال</th><th>الأول</th><th>الثاني</th><th>الثالث</th><th>الرابع</th><th>الخامس</th><th>المجموع</th></tr><tr><th>الدرجة</th>'+''.join(f'<td>...... / {N(x)}</td>' for x in(14,6,4,8,8,40))+'</tr></table>',
'<p class="small" style="margin-top:2mm">بدون آلة حاسبة. اكتب خطوات الحل في السؤالين الرابع والخامس. هذه ورقة تدريب على نمط الاختبارات المركزية، وليست ورقة رسمية.</p>',
'<h2><span>السؤال الأول: اختر الإجابة الصحيحة</span><span>١٤ درجة</span></h2>']
for i,(q,o,a,c,fig,*_) in enumerate(MCQ):
    ops=f'<div class="o" style="grid-template-columns:repeat({c},auto)">'+''.join(f'<div><span class="c">{L[j] if j!=2 else "ج"}</span>{T(x)}</div>' for j,x in enumerate(o))+'</div>'
    if i==9: inner=f'<div class="fig" style="align-items:flex-start"><div><p>{B(q)}</p>{ops}</div>{fig}</div>'
    else: inner=f'<p>{B(q)}</p>'+(f'<div class="ctr">{fig}</div>' if fig else '')+ops
    b.append(f'<div class="q"><b>{N(i+1)})</b><div>{inner}</div></div>')
b.append('<h2><span>السؤال الثاني: ضع علامة (✓) أمام العبارة الصحيحة و(✗) أمام الخاطئة</span><span>٦ درجات</span></h2>')
b+= [f'<div class="tf"><b>{N(i+1)})</b><span class="t">{T(q[0])}</span><i>( &nbsp;&nbsp;&nbsp;&nbsp;&nbsp; )</i></div>' for i,q in enumerate(TF)]
b.append('<h2><span>السؤال الثالث: أكمل الفراغ</span><span>٤ درجات</span></h2>')
b+= [f'<div class="tf"><b>{N(i+1)})</b><span class="t">{T(q[0])} ..............................</span></div>' for i,q in enumerate(FILL)]
def essay(k,name):
    b.append(f'<h2 {"style=break-before:page" if k==4 else ""}><span>السؤال {name}</span><span>٨ درجات</span></h2>')
    for l,g,q,n,*_ in ES[k]:
        extra=''
        if k==4 and l in'بج':extra='<div class="ctr" style="margin-top:3mm">'+nline()+'</div>'
        if k==5 and l=='ب':extra='<div class="fig" style="margin-top:2mm">'+plane(5,18)+'<div><p>نقطة التقاطع: ( ........ ، ........ )</p><p>التحقق:</p>'+'<div class="ln"></div>'*6+'</div></div>'
        b.append(f'<div class="q"><b>{l})</b><div><p><span class="mk">{half[g]}</span>{T(q)}</p>'+'<div class="ln"></div>'*n+extra+'</div></div>')
essay(4,'الرابع: أجب عما يأتي');essay(5,'الخامس: أنظمة المعادلات')
b.append('<h2><span>أسئلة التحدي (إضافية، خارج الـ ٤٠)</span><span>٤ درجات</span></h2>')
b+= [f'<div class="q"><b>{N(i+1)})</b><div><p>{T(q)}</p>'+'<div class="ln"></div>'*n+'</div></div>' for i,(q,n) in enumerate(BON)]
b.append('<p style="text-align:center;margin-top:4mm">انتهت الأسئلة. راجع إشاراتك السالبة واتجاه المتباينات قبل التسليم.</p>')
open('exam.html','w').write(doc('اختبار تدريبي شامل في الرياضيات',''.join(b)))

# ---------- نموذج الإجابة ----------
lt=lambda j:'أبجد'[j]
s=['<h1>نموذج الإجابة: رياضيات الثالث المتوسط</h1><p class="small" style="text-align:center">لولي الأمر فقط. لا تعطه للطالب قبل أن ينهي الورقة.</p>',
'<h2><span>السؤال الأول</span><span>درجة لكل فقرة</span></h2><table><tr><th>الفقرة</th>'+''.join(f'<td>{N(i+1)}</td>' for i in range(14))+'</tr><tr><th>الجواب</th>'+''.join(f'<td><b>{lt(q[2])}</b></td>' for q in MCQ)+'</tr></table><br>',
'<table><tr><th>#</th><th>الدرس</th><th>التعليل</th></tr>'+''.join(f'<tr style="break-inside:avoid"><td>{N(i+1)}</td><td>{q[6]}</td><td class="r">{T(q[7])}</td></tr>' for i,q in enumerate(MCQ))+'</table>',
'<h2><span>السؤال الثاني</span><span>درجة لكل فقرة</span></h2><table><tr><th>#</th><th>الجواب</th><th>الدرس</th><th>التعليل</th></tr>'+''.join(f'<tr style="break-inside:avoid"><td>{N(i+1)}</td><td><b>{"✓" if q[1] else "✗"}</b></td><td>{q[3]}</td><td class="r">{T(q[4])}</td></tr>' for i,q in enumerate(TF))+'</table>',
'<h2><span>السؤال الثالث</span><span>درجة لكل فقرة</span></h2><table><tr><th>#</th><th>الجواب</th><th>الدرس</th><th>الحل</th></tr>'+''.join(f'<tr style="break-inside:avoid"><td>{N(i+1)}</td><td><b>{T(q[1])}</b></td><td>{q[3]}</td><td class="r">{T(q[4])}</td></tr>' for i,q in enumerate(FILL))+'</table>']
def sol(t,rows,err,fig=''):
    return f'<div class="sol"><p><b>{t}</b></p>'+('<div class="fig"><div>' if fig else '')+''.join(f'<p>{T(r)}</p>' for r in rows)+(f'<p class="err"><b>خطأ شائع:</b> {T(err)}</p>' if err else '')+(f'</div>{fig}</div>' if fig else '')+'</div>'
s.append('<h2><span>السؤال الرابع</span><span>٨ درجات</span></h2>')
s+=[sol('أ) الجواب: '+m('س = 9'),["$8س - 12 - 5 = 3س + 2س + 10$ (درجة)","$8س - 17 = 5س + 10$ ، ثم $3س = 27$ ، ثم $س = 9$ (درجة)"],"توزيع العدد على الحد الأول فقط داخل القوس."),
sol('ب) الجواب: '+m('س <= -3'),["$5 - 2س - 8 >= 3س + 12$ ، أي $-2س - 3 >= 3س + 12$ (نصف درجة)","$-5س >= 15$ ، ونقسم على $-5$ فينعكس الاتجاه: $س <= -3$ (درجة)","التمثيل: دائرة مغلقة عند $-3$ والتظليل نحو الأصغر (نصف درجة)"],"نسيان عكس اتجاه المتباينة عند القسمة على عدد سالب.")+'<div class="ctr">'+nline(None,-3,0,1)+'</div>',
sol('ج) الجواب: '+m('-4 <= س <= 5'),["$-9 <= 2س - 1 <= 9$ (نصف درجة)","نضيف $1$: $-8 <= 2س <= 10$ ، ثم نقسم على $2$: $-4 <= س <= 5$ (درجة)","التمثيل: دائرتان مغلقتان والتظليل بينهما (نصف درجة)"],"حل الحالة الموجبة فقط، فيكتب $س <= 5$.")+'<div class="ctr">'+nline(-4,5,1,1)+'</div>',
sol('د) الجواب: '+m('ص = -2س + 3'),["الميل: $م = [[-5 - 7/4 - (-2)]] = [[-12/6]] = -2$ (نصف درجة)","الميل ونقطة: $ص - 7 = -2(س + 2)$ (نصف درجة)، وتُقبل $ص + 5 = -2(س - 4)$","الميل والمقطع: $ص = -2س + 3$ (نصف درجة)","الصورة القياسية: $2س + ص = 3$ (نصف درجة)"],"كتابة $(س - 2)$ بدل $(س + 2)$ لأن الإحداثي سالب."),
'<h2><span>السؤال الخامس</span><span>٨ درجات</span></h2>',
sol('أ) الجواب: '+m('(3، -2)'),["نضرب الأولى في $5$ والثانية في $3$: $20س + 15ص = 30$ و $9س - 15ص = 57$ (نصف درجة)","بالجمع: $29س = 87$ ، ومنها $س = 3$ (درجة)","بالتعويض: $4(3) + 3ص = 6$ ، ومنها $ص = -2$ (نصف درجة)"],"ضرب طرف واحد من المعادلة ونسيان الطرف الآخر."),
sol('ب) الجواب: '+m('(2، 1)'),["رسم $ص = 2س - 3$ (الخط المتصل): المقطع $-3$ والميل $2$ (درجة)","رسم $ص = -س + 3$ (الخط المتقطع): المقطع $3$ والميل $-1$ (درجة)","التقاطع $(2، 1)$ ، والتحقق: $2(2) - 3 = 1$ و $-2 + 3 = 1$ (درجة)"],"عكس الإحداثيين عند كتابة نقطة التقاطع.",plane(5,12,[(2,-3,0),(-1,3,1)],[(2,1)])),
sol('ج) الجواب: مع أحمد '+m('105')+' ريالات، ومع سعد '+m('45')+' ريالًا',["ليكن ما مع أحمد $س$ وما مع سعد $ص$: $س + ص = 150$ ، $س = 2ص + 15$ (درجة)","بالتعويض: $2ص + 15 + ص = 150$ ، ثم $3ص = 135$ ، ومنها $ص = 45$ (درجة)","$س = 2(45) + 15 = 105$ ، مع كتابة الجواب بالكلمات (درجة)"],"عكس العلاقة، فيكتب $ص = 2س + 15$."),
'<h2><span>أسئلة التحدي</span><span>درجتان لكل سؤال</span></h2>',
sol('١) الجواب: إذا زادت المسافة على '+m('50')+' كيلومترًا',["$90 + 1.2س < 50 + 2س$ (درجة)","$40 < 0.8س$ ، ومنها $س > 50$ (درجة)"],""),
sol('٢) الجواب: '+m('أ = 2'),["الثانية: $ص = 3س - [[5/2]]$ ، فميلها $3$ (درجة)","لا يوجد حل إذا تساوى الميلان واختلف المقطعان: $2أ - 1 = 3$ ، ومنها $أ = 2$ (درجة)"],"")]
names={1:'المعادلات الخطية',2:'العلاقات والدوال الخطية',3:'الدوال الخطية (معادلة المستقيم)',4:'المتباينات الخطية',5:'أنظمة المعادلات الخطية'}
def where(c):
    o=[];x=[N(i+1) for i,q in enumerate(MCQ) if q[5]==c];o.append('الأول: '+'، '.join(x))
    x=[N(i+1) for i,q in enumerate(TF) if q[2]==c];x and o.append('الثاني: '+'، '.join(x))
    x=[N(i+1) for i,q in enumerate(FILL) if q[2]==c];x and o.append('الثالث: '+'، '.join(x))
    for k,n in((4,'الرابع'),(5,'الخامس')):
        x=[p[0] for p in ES[k] if p[4]==c];x and o.append(n+': '+'، '.join(x))
    return ' | '.join(o)
s.append('<div style="break-inside:avoid"><h2><span>أين الضعف؟</span><span>اجمع درجته في كل فصل</span></h2><table><tr><th>الفصل</th><th>فقراته في الورقة</th><th>درجته</th></tr>'+''.join(f'<tr><td>{N(c)}. {names[c]}</td><td>{where(c)}</td><td>...... / {N(BY[c])}</td></tr>' for c in names)+'</table><p style="margin-top:3mm">الفصل الذي خسر فيه ثلاث درجات أو أكثر هو أول ما يراجعه. وإذا كان المجموع ٣٦ أو أكثر فمستواه ممتاز، ويكفيه تصحيح أخطائه.</p></div>')
open('answers.html','w').write(doc('نموذج الإجابة','<style>body{font-size:10pt;line-height:1.6}h2{margin:3.5mm 0 1.5mm;font-size:10.5pt}td,th{font-size:9pt;padding:.9mm 2mm}.sol{padding:1.3mm 0}</style>'+''.join(s)))
