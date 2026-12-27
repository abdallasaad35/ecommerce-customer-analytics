from PIL import Image,ImageDraw,ImageFont
import csv,os
from pathlib import Path
def data(n):
    return list(csv.DictReader(open('outputs/'+n+'.csv',encoding='utf8')))
sales=data('Sales')
segments=sorted(data('Segments'),key=lambda r:-int(r['Gross']))
cohorts=data('Cohorts')
a=Image.new('RGB',(1560,1060),'#F5F4EE')
d=ImageDraw.Draw(a)
navy='#102D3C';green='#006C62';rust='#BA5029'
def label(x,y,s,n=21,c=navy,b=False,align='lt'):
    fonts=Path(os.getenv('WINDIR','C:/Windows'))/'Fonts'
    file=fonts/('segoeuib.ttf' if b else 'segoeui.ttf')
    f=ImageFont.truetype(str(file) if file.exists() else ('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf'),n)
    d.text((x,y),s,fill=c,font=f,anchor=align)
d.rectangle((0,0,1560,201),fill=navy)
label(58,31,'ONLINE RETAIL     /     CUSTOMER ANALYTICS                                             DEC 2010  –  NOV 2011',20,'#99DCD2',True)
label(55,79,'Where does repeat business come from?',52,'white',True)
label(58,155,'UK online retailer   •   18,957 purchase invoices   •   £9.35m net merchandise sales   •   4,293 identified buyers',24,'white')
label(55,247,'Monthly net sales',31,navy,True)
label(55,296,'November grew 34.8% over October.',21)
for j,r in enumerate(sales):
    x=58+j*59;v=int(r['Net'])/1e8
    d.rectangle((x,540-134*v,x+43,540),fill=green if j<11 else rust)
    label(x+21,530-134*v,f'{v:.2f}',16,navy,True,'mb')
    label(x+21,555,'Dec Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov'.split()[j],16,navy,False,'mt')
label(56,591,'GBP millions, after credits recorded in each month',18)
label(836,247,'Gross spend by RFM segment',31,navy,True)
label(836,296,'23.6% of identified buyers generated 70.9% of their spend.',21)
for j,r in enumerate(segments):
    y=354+j*50;v=int(r['Gross'])/sum(int(s['Gross']) for s in segments)
    label(836,y,r['Segment'],20,navy,True)
    label(1055,y,f"{int(r['Buyers']):,}",20,navy,False,'rt')
    d.rectangle((1080,y,1404,y+19),fill='#DDE6E2')
    d.rectangle((1080,y,1080+v*324,y+19),fill=rust if j==0 else green)
    label(1500,y,f'{v:.1%}',20,navy,True,'rt')
label(836,591,'Customers with IDs only, before cancellations',18)
d.line((56,640,1504,640),fill='#ABBDBA',width=2)
label(55,675,'Next-month repurchase by first observed month',30,navy,True)
label(55,733,'23.5%',57,green,True)
label(58,819,'932 of 3,970 eligible buyers',21,navy,True)
label(58,859,'November has no follow-up.',20)
for i,r in enumerate(x for x in cohorts if x['Age']=='M01'):
    x=418+i*99;rate=int(r['Active'])/int(r['Base'])
    d.rounded_rectangle((x,749,x+91,821),7,fill=green if rate>.25 else '#C5E4DD')
    label(x+45,785,f'{rate:.1%}',20,'white' if rate>.25 else navy,True,'mm')
    label(x+45,843,'Dec Jan Feb Mar Apr May Jun Jul Aug Sep Oct'.split()[i],19,navy,False,'mt')
    label(x+45,878,'n='+r['Base'],16,navy,False,'mt')
label(58,944,'Test a second-order reminder against a holdout group. Track incremental net sales and cancellations.',24,navy,True)
label(58,1003,'Source: D. Chen (2015), Online Retail, UCI  •  CC BY 4.0  •  Filtered invoice lines and derived measures  •  doi.org/10.24432/C5BW33',17)
a.save('Overview.png')
