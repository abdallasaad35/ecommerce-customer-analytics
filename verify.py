import csv,json
from pathlib import Path
def read(n):
    return list(csv.DictReader(open('outputs/'+n+'.csv',encoding='utf8')))
s,r,c,p=map(read,['Sales','Segments','Cohorts','Products'])
def total(t,k):return sum(int(row[k]) for row in t)
assert len(s)==12 and all(int(x['Gross'])-int(x['Credit'])==int(x['Net']) for x in s)
assert total(s,'Net')==935094721 and total(s,'Orders')==18957
assert total(r,'Buyers')==4293 and len(c)==78 and len(p)==10
eligible=[x for x in c if x['Age']=='M01']
assert total(eligible,'Active')==932 and total(eligible,'Base')==3970
assert all(int(x['Active'])<=int(x['Base']) for x in c)
model=json.loads(Path('Storefront.SemanticModel/model.bim').read_text())['model']
report=json.loads(Path('Storefront.Report/report.json').read_text())
assert len(report['sections'])==len(model['tables'])==4
for table,section in zip(model['tables'],report['sections']):
    assert len(section['visualContainers'])==7
    cols=[x['name'] for x in table['columns']]
    for row in read(table['name']):
        val='{'+','.join(json.dumps(row[k]) if col['dataType']=='string' else row[k] or 'null' for k,col in zip(cols,table['columns']))+'}'
        assert val in table['partitions'][0]['source']['expression']
print('PASS: headline KPIs, cohort eligibility, 28 visuals and embedded data')
