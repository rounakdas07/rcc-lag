import json,sys,collections,re,math,os,hashlib,time,subprocess,io,csv,zipfile,random,urllib.parse
from pathlib import Path
def get(url):
    cache=Path('.cache');cache.mkdir(exist_ok=True)
    f=cache/hashlib.sha256(url.encode()).hexdigest()
    if not f.exists():
        data=subprocess.check_output(['curl','--fail','-LsS','--max-time','120','--retry','3',url])
        if len(data)<10: raise ValueError('Empty response at '+url)
        f.write_bytes(data)
    return f.read_bytes()
def summarise(input_label,pulled,reasons,rows,cols,source,method,scope,sort,actions,headline,summary,extra=''):
    assert len(rows)>=10 and len(actions)==3 and len(rows)==len(set(r[0] for r in rows))
    assert all(len(r)==len(cols) and all(str(v).strip() for v in r) for r in rows)
    assert pulled==sum(reasons.values())+len(rows),(pulled,dict(reasons),len(rows))
    dest=Path('.')
    with open('data.csv','w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f);writer.writerow(cols);writer.writerows(rows)
    sample=random.Random(161226).sample(list(enumerate(rows,1)),10)
    report=[input_label+' pulled: '+str(pulled),'Ranked rows kept: '+str(len(rows)),'Removed or consolidated (first applicable reason):']+['  '+k+': '+str(v) for k,v in reasons.items()]
    report+=['',extra,'Ranking: '+sort,'Method: '+method,'Limits: '+scope,'','10 random ranked rows, without replacement. Python seed 161226.','Rank | '+' | '.join(cols)]
    report.extend(' | '.join(map(str,[i]+list(r))) for i,r in sample)
    report+=['','Sources']+[a+' '+b for a,b in source]
    Path('quality-report.txt').write_text('\n'.join(report)+'\n')
    print('\n'.join(report[:3]),headline,summary,sep='\n')
    Path('analysis.json').write_text(json.dumps(dict(label=input_label,pulled=pulled,reasons=reasons,cols=cols,source=source,method=method,scope=scope,sort=sort,actions=actions,headline=headline,summary=summary,extra=extra,sample=sample),ensure_ascii=False))
query='https://clinicaltrials.gov/api/v2/studies?query.term=AREA%5BPhase%5D%28PHASE2+OR+PHASE3%29+AND+AREA%5BPrimaryCompletionDate%5DRANGE%5B2019-01-01%2C+2023-12-31%5D+AND+AREA%5BOverallStatus%5DCOMPLETED&countTotal=true&pageSize=1000&fields=NCTId%2CBriefTitle%2CCondition%2CInterventionName%2CInterventionType%2CStudyType%2CPhase%2COverallStatus%2CLeadSponsorName%2CStartDate%2CEnrollmentCount%2CEnrollmentType%2CPrimaryCompletionDate%2CPrimaryCompletionDateType%2CResultsFirstPostDate%2CPrimaryOutcomeMeasure%2CPrimaryOutcomeTimeFrame%2CSecondaryOutcomeMeasure%2CSecondaryOutcomeTimeFrame%2CMinimumAge%2CMaximumAge%2CSex%2CLocationCountry%2CStudyFirstPostDate&query.cond=Renal+Cell+Carcinoma'
registry=json.loads(get(query))
studies=registry['studies']
assert len(studies)==registry['totalCount'] and 'nextPageToken' not in registry, 'Split a result above 1,000 records before comparing.'
src=[('ClinicalTrials.gov structured records',query)]
seen=set()
discard=collections.Counter()
rows=[]
def match(pattern,text):
    return re.search(pattern,text,re.I) is not None
def join(values):
    return ' | '.join(dict.fromkeys(s.strip() for s in values if s.strip()))
def bad(test,reason):
    if test:discard[reason]+=1
    return test
def count(col,value='Yes'):
    return sum(r[col]==value for r in rows)
def finish(cols,method,scope,order,actions,headline,summary):
    summarise('Registry records',len(studies),discard,rows,cols+['Source URL'],src,method,scope,order,actions,headline,summary,'All searches used the US National Library of Medicine registry. Terms can miss synonyms. Each NCT identifier counts once. The query returns live records that may change after this extract.')
for study in studies:
    p=study['protocolSection']
    ids=p['identificationModule']
    n=ids['nctId']
    t=ids.get('briefTitle','').strip()
    st=p['statusModule']
    if bad(n in seen,'Duplicate identifier') or bad(not t or st.get('studyFirstPostDateStruct',{}).get('date','9999')>'2026-12-16','Missing title or not posted by 16 December 2026'):continue
    seen.add(n)
    link='https://clinicaltrials.gov/study/'+n
    c=join(p.get('conditionsModule',{}).get('conditions',[]))
    ivs=p.get('armsInterventionsModule',{}).get('interventions',[])
    iv=join(u['name'] for u in ivs)
    types=join(u['type'] for u in ivs)
    body=join([t,c,iv])
    sponsor=p['sponsorCollaboratorsModule']['leadSponsor']['name']
    des=p.get('designModule',{})
    size=des.get('enrollmentInfo',{})
    age=p.get('eligibilityModule',{})
    om=p.get('outcomesModule',{})
    first=om.get('primaryOutcomes',[])
    measures=first+om.get('secondaryOutcomes',[])
    ms=join(a.get('measure','') for a in measures)
    if bad(not match('renal cell|kidney cancer',c),'No renal cell or kidney cancer condition'):continue
    if bad(not match(r'renal cell|kidney cancer|\b[cm]?rcc\b|metastatic kidney|renal cancer',t),'Title does not explicitly name renal cancer'):continue
    if bad(not match('DRUG|BIOLOGICAL',types),'No drug or biological intervention'):continue
    pc=st.get('primaryCompletionDateStruct',{})
    dt=pc.get('date','')
    if bad(len(dt)!=10 or pc.get('type')!='ACTUAL','Primary completion not an exact actual date'):continue
    import datetime,statistics
    posted=st.get('resultsFirstPostDateStruct',{}).get('date','')
    if bad(bool(posted) and len(posted)!=10,'Partial results date'):continue
    baseline=datetime.date.fromisoformat(dt)
    horizon=datetime.date(2026,12,16)
    recorded=bool(posted) and posted<=str(horizon)
    delay=((datetime.date.fromisoformat(posted) if recorded else horizon)-baseline).days
    if bad(delay<0,'Results before current primary completion date'):continue
    label='Within 365 days' if recorded and delay<=365 else 'Later' if recorded else 'No posting seen'
    rows.append([n,t,delay,label,dt,posted if recorded else 'None by cut-off',sponsor,' + '.join(x.replace('PHASE','Phase ') for x in des['phases']),link])
rows.sort(key=lambda r:(r[3]!='No posting seen',-r[2],r[0]))
reported=[r[2] for r in rows if r[3]!='No posting seen']
unseen=count(3,'No posting seen')
within=count(3,'Within 365 days')
assert unseen>=3
finish(['Trial','Study','Days observed','Results posting','Primary completion','First results','Lead sponsor','Phase'],
'The search selected completed phase 2 or 3 trials with actual primary completion in 2019–23, a renal cell or kidney cancer condition and explicit renal cancer or RCC title wording and a drug or biological arm. We measured days to the first posted results on ClinicalTrials.gov. Without a posting, days stop at 16 December 2026 and give only a lower bound. Each study had more than one year of observation.',
'Primary completion is the last collection of primary outcome data. A registry posting is distinct from a journal paper or conference disclosure. No posting is evidence about this registry only. Studies can cover several cancers. The 365-day comparison is descriptive and does not assess compliance.',
'Records without a posting come first. Within each group the longest observed intervals come first, then trial ID.',
[f'{rows[0][0]} has the longest period without posted results. Search the ID in conference abstracts before marking the trial as silent.',
 f'{rows[1][0]} · Check the trial title and sponsor, {rows[1][6]}, against journal records that omit the trial number.',
 f'{rows[2][0]} · Look for related cohorts before treating this {rows[2][7].lower()} record as a separate commercial event.'],
f'{within} of {len(rows)} kidney cancer trials posted registry results within a year',
f'By 16 December 2026, {len(reported)-within} trials had first posted results more than 365 days after primary completion. Another {unseen} had no results posting in this registry. Among the {len(reported)} with posted results, the median interval was {statistics.median(reported):g} days. The first rows identify studies where a commercial research team should check journals and congresses separately.')
