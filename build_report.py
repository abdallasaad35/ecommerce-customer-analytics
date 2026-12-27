import json,pathlib,uuid
def save(file,data):
 f=pathlib.Path(file);f.parent.mkdir(exist_ok=True,parents=True);f.write_text(json.dumps(data,indent=2),encoding='utf8')
save('Storefront.pbip',dict(version='1.0',artifacts=[dict(report=dict(path='Storefront.Report'))],settings=dict(enableAutoRecovery=True)))
save('Storefront.Report/definition.pbir',dict(version='1.0',datasetReference=dict(byPath=dict(path='../Storefront.SemanticModel'))))
save('Storefront.SemanticModel/definition.pbism',dict(version='1.0',settings={}))
import csv
tables=[]
money='£#,0'
percent='0.0%'
number='#,0'
annual=dict()
def add(name,strings,defs):
    rows=list(csv.reader(open('outputs/'+name+'.csv',encoding='utf8')))
    cols=[dict(name=n,sourceColumn=n,dataType='string' if n in strings else 'int64',summarizeBy='none',isHidden=n not in strings) for n in rows[0]]
    ms=[dict(name=k,expression=e,formatString=f) for k,(e,f) in defs.items()]
    annual[name]=defs
    expr='#table({'+','.join(map(json.dumps,rows[0]))+'},{'+','.join('{'+','.join(json.dumps(x) if k in strings else x or 'null' for k,x in zip(rows[0],r))+'}' for r in rows[1:])+'})'
    types = ','.join('{"'+n+'",'+('type text' if n in strings else 'Int64.Type')+'}' for n in rows[0])
    expr='Table.TransformColumnTypes('+expr+',{'+types+'},"en-US")'
    tables.append(dict(name=name,columns=cols,measures=ms,partitions=[dict(name=name,mode='import',source=dict(type='m',expression=expr))]))
add('Sales',['Period'],{
 'Net sales':('SUM(Sales[Net])/100',money),'Gross sales':('SUM(Sales[Gross])/100',money),
 'Credits':('SUM(Sales[Credit])/100',money),'Invoices':('SUM(Sales[Orders])',number),
 'MoM growth':('IF(HASONEVALUE(Sales[Period]) && SUM(Sales[Prior]) > 0, DIVIDE(SUM(Sales[Net]),SUM(Sales[Prior]))-1)',percent),
 'Credit share':('DIVIDE([Credits],[Gross sales])',percent)})
add('Segments',['Segment'],{
 'Customers':('SUM(Segments[Buyers])',number),'Spend':('SUM(Segments[Gross])/100',money),
 'Spend share':('DIVIDE([Spend],CALCULATE([Spend],ALL(Segments)))',percent),
 'Mean orders':('DIVIDE(SUM(Segments[Orders]),[Customers])','0.00'),
 'Days since purchase':('DIVIDE(SUM(Segments[Days]),[Customers])','0.0'),
 'Spend per buyer':('DIVIDE([Spend],[Customers])',money)})
add('Cohorts',['Age','FirstMonth'],{
 'Cohort buyers':('CALCULATE(SUM(Cohorts[Base]),Cohorts[Age]="M00")',number),
 'Eligible M01':('CALCULATE(SUM(Cohorts[Base]),Cohorts[Age]="M01")',number),
 'Returned M01':('CALCULATE(SUM(Cohorts[Active]),Cohorts[Age]="M01")',number),
 'Repeat activity':('DIVIDE(SUM(Cohorts[Active]),SUM(Cohorts[Base]))',percent),
 **{f'Month {i}':(f'CALCULATE([Repeat activity],Cohorts[Age]="M{i:02}")',percent) for i in [1,2,3,6]}})
add('Products',['Product','SKU'],{
 'Top ten net':('SUM(Products[Net])/100',money),'Units sold':('SUM(Products[Units])',number),
 'Product credits':('SUM(Products[Credit])/100',money),
 'Credit ratio':('DIVIDE(SUM(Products[Credit]),SUM(Products[Credit])+SUM(Products[Net]))',percent)})
save('Storefront.SemanticModel/model.bim',dict(name='Retail',compatibilityLevel=1600,model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',tables=tables)))
pathlib.Path('Measures.dax').write_text('\n'.join('// '+name+'\n'+'\n'.join(k+' = '+v[0] for k,v in defs.items()) for name,defs in annual.items()),encoding='utf8')
V=[]
def lit(x):return {'expr':{'Literal':{'Value':x}}}
def color(x):return {'solid':{'color':lit("'#"+x+"'")}}
def visual(kind,title,x,y,w,h,fields,accent='007E78'):
 z=len(V); pos=dict(x=x,y=y,z=z,width=w,height=h,tabOrder=z)
 sel=[];projs={};items=[]
 for i,(role,n) in enumerate(fields):
  typ='Measure' if n in measures else 'Column';ref=current+'.'+n
  sel.append({typ:dict(Expression=dict(SourceRef=dict(Source='c')),Property=n),'Name':ref,'NativeReferenceName':n})
  projs.setdefault(role,[]).append(dict(queryRef=ref))
  items.append(dict(Name=ref,Type=3 if typ=='Measure' else 1))
 q=dict(Version=2,From=[dict(Name='c',Entity=current,Type=0)],Select=sel)
 if kind in ('clusteredColumnChart','barChart','lineChart'):
  q['OrderBy']=[dict(Direction=1,Expression={'Column':sel[0]['Column']})]
 props=dict(title=[dict(properties=dict(show=lit('true'),text=lit("'"+title+"'"),fontColor=color('163856'),fontSize=lit('13D'),bold=lit('true')))],background=[dict(properties=dict(show=lit('true'),color=color('FFFFFF'),transparency=lit('0D')))])
 obj={}
 if kind=='card':obj=dict(labels=[dict(properties=dict(color=color(accent),fontSize=lit('27D'),labelDisplayUnits=lit('1D')))],categoryLabels=[dict(properties=dict(show=lit('false')))])
 elif kind=='tableEx':obj=dict(values=[dict(properties=dict(fontSize=lit('10D')))],columnHeaders=[dict(properties=dict(fontSize=lit('11D')))],grid=[dict(properties=dict(rowPadding=lit('2D')))])
 elif kind!='tableEx':obj=dict(dataPoint=[dict(properties=dict(defaultColor=color(accent)))],labels=[dict(properties=dict(show=lit('true')))],categoryAxis=[dict(properties=dict(axisType=lit("'categorical'")))])
 sv=dict(visualType=kind,projections=projs,prototypeQuery=q,vcObjects=props,objects=obj,drillFilterOtherVisuals=True)
 cfg=dict(name=uuid.uuid4().hex[:20],layouts=[dict(id=0,position=pos)],singleVisual=sv)
 V.append(dict(**pos,config=json.dumps(cfg),filters='[]'))
def page(name,index):
 return dict(name='ReportSection'+str(index),displayName=name,ordinal=index,width=1280,height=720,displayOption=1,visualContainers=V.copy(),filters='[]',config=json.dumps(dict(objects=dict(background=[dict(properties=dict(color=color('EAF1F4'),transparency=lit('0D')))]))))
pages=[]
def dashboard(idx,title,cards,charts,details,fields):
 global current,measures
 current=list(annual)[idx]
 measures=annual[current]
 V.clear()
 for i,n in enumerate(cards):
  visual('card',n,16+315*i,10,304,100,[('Values',n)],'026965')
 for i,(kind,t,dim,kpi) in enumerate(charts):
  visual(kind,t,16+i*630,120,618,240,[('Category',dim),('Y',kpi)],'007971' if i==0 else 'B14B29')
 visual('tableEx',details,16,370,1248,340,[('Values',n) for n in fields])
 pages.append(page(title,idx))
dashboard(0,'01   Sales   |   Dec 2010 – Nov 2011',['Net sales','Invoices','Credits','Credit share'],[
 ('lineChart','Net merchandise sales   /   GBP','Period','Net sales'),
 ('clusteredColumnChart','Change vs prior month   /   first month excluded','Period','MoM growth')],
 'Sales bridge   /   gross less cancellations, by invoice month',['Period','Gross sales','Credits','Net sales','Invoices','Credit share','MoM growth'])
dashboard(1,'02   Customer value   |   RFM',['Customers','Spend','Mean orders','Spend per buyer'],[
 ('barChart','Gross spend share   /   identified buyers','Segment','Spend share'),
 ('barChart','Average days since last purchase   /   1 Dec 2011','Segment','Days since purchase')],
 'Customer segments   /   positive purchases with a customer ID',['Segment','Customers','Days since purchase','Mean orders','Spend','Spend per buyer','Spend share'])
dashboard(2,'03   Retention   |   Cohorts',['Cohort buyers','Eligible M01','Returned M01','Month 1'],[
 ('lineChart','Active share by age   /   M00 = first observed month','Age','Repeat activity'),
 ('clusteredColumnChart','Next-month return by first observed purchase','FirstMonth','Month 1')],
 'Repurchase activity   /   blank means the follow-up period is outside the sample',['FirstMonth','Cohort buyers','Eligible M01','Returned M01','Month 1','Month 2','Month 3','Month 6'])
dashboard(3,'04   Products   |   Top 10 only',['Top ten net','Units sold','Product credits','Credit ratio'],[
 ('barChart','Net sales   /   top ten SKUs only','SKU','Top ten net'),
 ('barChart','Credit value as a share of gross sales','SKU','Credit ratio')],
 'Top ten by net sales   /   select a product to inspect its contribution',['SKU','Product','Top ten net','Units sold','Product credits','Credit ratio'])
save('Storefront.Report/report.json',dict(config=json.dumps(dict(version='5.68',themeCollection={},activeSectionIndex=0,settings=dict(useStylableVisualContainerHeader=True))),layoutOptimization=0,resourcePackages=[],sections=pages))
