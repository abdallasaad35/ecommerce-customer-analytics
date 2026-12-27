import pandas as pd
from pathlib import Path
from io import StringIO
import subprocess
def sql(query,columns):
    out=subprocess.check_output(['sqlcmd','-S','lpc:.','-E','-C','-b','-l','10','-t','60','-W','-s',',','-h','-1','-d','AbdallaRetail','-Q','SET NOCOUNT ON; '+query])
    return pd.read_csv(StringIO(out.decode()),names=columns.split())
m=sql('SELECT Period,GrossPence,CreditPence,NetPence,Orders,PriorPence FROM dbo.Monthly ORDER BY Period','Period Gross Credit Net Orders Prior')
s=sql('SELECT Segment,COUNT(*),SUM(Orders),SUM(GrossPence),SUM(DaysSince) FROM dbo.RFM GROUP BY Segment ORDER BY Segment','Segment Buyers Orders Gross Days')
c=sql('SELECT FirstMonth,AgeMonths,ActiveBuyers,CohortSize FROM dbo.Cohorts ORDER BY FirstMonth,AgeMonths','FirstMonth Age Active Base')
p=sql('SELECT SKU,NetPence,UnitsSold,CreditPence FROM dbo.Products ORDER BY NetPence DESC,SKU','SKU Net Units Credit')
df=pd.read_csv('local_clean.csv',dtype={'StockCode':str,'InvoiceNo':str},parse_dates=['InvoiceDate'])
assert len(df)==511051
assert sql('SELECT COUNT(*) FROM dbo.RetailLines','n').iloc[0,0]==len(df)
pos=df.query('Quantity>0')
known=pos.query('Customer>0')
assert m.Net.tolist()==df.groupby('Month').Pence.sum().tolist()
assert m.Gross.tolist()==pos.groupby('Month').Pence.sum().tolist()
assert m.Orders.tolist()==pos.groupby('Month').InvoiceNo.nunique().tolist()
assert m.Net.sum()==p.Net.sum() and (m.Gross-m.Credit==m.Net).all()
rfm=known.groupby('Customer').agg(last=('InvoiceDate','max'),freq=('InvoiceNo','nunique'),money=('Pence','sum'))
def segment(x):
    r=(pd.Timestamp('2011-12-01')-x['last'].normalize()).days
    if r<=60 and x.freq>=4 and x.money>=100000:return 'Champions'
    if r>90 and x.freq>=2:return 'At risk'
    if x.freq==1:return 'Recent single' if r<=60 else 'Older single'
    return 'Other repeat'
rfm['group']=rfm.apply(segment,axis=1)
assert rfm.groupby('group').size().to_dict()==dict(zip(s.Segment,s.Buyers))
assert rfm.groupby('group').money.sum().to_dict()==dict(zip(s.Segment,s.Gross))
visits=known[['Customer','Month']].drop_duplicates().copy()
visits['First']=visits.groupby('Customer').Month.transform('min')
visits['Lag']=visits.Month.map(lambda m:pd.Period(m).ordinal)-visits.First.map(lambda m:pd.Period(m).ordinal)
check=visits.groupby(['First','Lag']).size().to_dict()
assert len(check)==len(c)==78 and c.query('Age==0').Base.sum()==len(rfm)
for x in c.itertuples():
    assert x.Active==check[x.FirstMonth[:7],x.Age] and x.Base==check[x.FirstMonth[:7],0]
c.FirstMonth=c.FirstMonth.str[:7]
c['Age']=c.Age.map(lambda x:f'M{x:02}')
p=p.head(10).copy()
labels=pos.groupby('StockCode').Description.agg(lambda x:x.value_counts().index[0])
p['Product']=p.SKU.map(labels).str.strip().str.title()
assert not p.Product.isna().any()
Path('outputs').mkdir(exist_ok=True)
for name,t in [('Sales',m),('Segments',s),('Cohorts',c),('Products',p)]:
    t.to_csv('outputs/'+name+'.csv',index=False,float_format='%.0f')
print(m.sum(numeric_only=True),s, p[['SKU','Product','Net']].head(),sep='\n')
for x,g in c.groupby('Age'):
    if x in ('M01','M03','M06'):print(x,g.Active.sum(),g.Base.sum(),g.Active.sum()/g.Base.sum())
print('repeat',sum(rfm.freq>1),'share',s.Gross.max()/s.Gross.sum(),'growth',m.Net.iloc[-1]/m.Net.iloc[-2]-1)

