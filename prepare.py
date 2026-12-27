from pathlib import Path
from zipfile import ZipFile
from urllib.request import urlretrieve
import pandas as pd
import json
if not Path('retail.zip').exists():
    urlretrieve('https://archive.ics.uci.edu/static/public/352/online+retail.zip','retail.zip')
with ZipFile('retail.zip') as z:
    df=pd.read_excel(z.open('Online Retail.xlsx'),engine='openpyxl',dtype={'InvoiceNo':str,'StockCode':str})
assert len(df)==541909
audit={'raw_rows':len(df),'exact_repeats_kept':int(df.duplicated().sum()),'missing_customer_raw':int(df.CustomerID.isna().sum())}
def keep(name,mask):
    global df
    audit[name]=int((~mask).sum())
    df=df.loc[mask].copy()
keep('partial_december_excluded',df.InvoiceDate<'2011-12-01')
keep('nonstandard_sku_excluded',df.StockCode.str.fullmatch(r'[0-9]{5}[A-Za-z]*',na=False))
keep('nonpositive_price_excluded',df.UnitPrice>0)
keep('invalid_sign_excluded',(df.InvoiceNo.str.startswith('C')==(df.Quantity<0)) & df.Quantity.ne(0))
df['Month']=df.InvoiceDate.dt.strftime('%Y-%m')
df['Day']=df.InvoiceDate.dt.strftime('%Y-%m-%d')
df['Customer']=df.CustomerID.fillna(0).astype(int)
df['Pence']=(df.Quantity*df.UnitPrice*100).round().astype('int64')
audit.update(used=len(df),missing_customer_used=int(df.Customer.eq(0).sum()))
audit['clean_repeats_kept']=int(df.duplicated().sum())
audit['net_pence_without_repeated_lines']=int(df.drop_duplicates().Pence.sum())
audit['net_pence_as_recorded']=int(df.Pence.sum())
Path('audit.json').write_text(json.dumps(audit,indent=2))
df[['InvoiceNo','StockCode','Day','Customer','Quantity','Pence']].to_csv('stage.tsv',sep='\t',header=False,index=False,lineterminator='\r\n')
df.to_csv('local_clean.csv',index=False)
print(audit)

