"""Refresh publicly available ORCID works; never fail the site build on API errors."""
import datetime as dt
import json
from pathlib import Path
import urllib.request

target = Path('_data/orcid_publications.json')
try:
    req = urllib.request.Request('https://pub.orcid.org/v3.0/0000-0001-6010-1442/works',headers={'Accept':'application/json','User-Agent':'burak.ie academic portfolio'})
    with urllib.request.urlopen(req,timeout=20) as res:
        data=json.load(res)
    works=[]
    for group in data.get('group',[]):
        summaries=group.get('work-summary',[])
        if not summaries:
            continue
        item=summaries[0]
        title=(item.get('title') or {}).get('title') or {}
        title=title.get('value','')
        if not title:
            continue
        date=item.get('publication-date') or {}
        year=(date.get('year') or {}).get('value','')
        url=(item.get('url') or {}).get('value','')
        for ext in (item.get('external-ids') or {}).get('external-id',[]):
            if ext.get('external-id-type')=='doi':
                url='https://doi.org/'+ext.get('external-id-value','').removeprefix('https://doi.org/')
                break
        if not isinstance(url,str) or not url.startswith(('https://','http://')):
            url='https://orcid.org/0000-0001-6010-1442'
        works.append({'title':title,'year':year,'url':url,'type':item.get('type','').replace('-',' ')})
    works.sort(key=lambda w:w['year'],reverse=True)
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps({'updated':dt.date.today().isoformat(),'works':works},ensure_ascii=False),encoding='utf-8')
    print(f'ORCID: {len(works)} public works')
except Exception as exc:
    print('ORCID update unavailable; curated publications remain available:',exc)
