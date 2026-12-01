"""Mocked browser integration, no live FEMS/FOD services or real observations."""
from pathlib import Path
from datetime import date,timedelta
from urllib.parse import urlsplit,parse_qs
from playwright.sync_api import sync_playwright
import json,mimetypes
root=Path(__file__).resolve().parents[1]/'docs'
station=json.loads((root/'data/stations.json').read_text())[0]
start,end=2015,2020
rows=[];fires=[];i=0
for y in range(start,end+1):
 d=date(y,1,1)
 while d.year==y:
  i+=1; event=i%9==0; rows.append((d.isoformat(),80 if event else 20,50 if event else 10))
  if event:fires.append({'attributes':{'objectid':i,'fod_id':i,'fire_name':'Synthetic event','discovery_date':int((d-date(1970,1,1)).days*86400000),'fire_size':120,'nwcg_general_cause':'Natural'},'geometry':{'x':station['lon'],'y':station['lat']}})
  d+=timedelta(days=1)
base='https://fee-test.example.org/'
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'],headless=True)
 page=browser.new_page(viewport={'width':1450,'height':950});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 def route(r):
  u=r.request.url;parts=urlsplit(u);q=parse_qs(parts.query);headers={'access-control-allow-origin':'*'}
  if u.startswith(base):
   f=root/(parts.path.lstrip('/') or 'index.html')
   if f.is_file():r.fulfill(status=200,content_type=mimetypes.guess_type(str(f))[0] or 'application/octet-stream',body=f.read_bytes())
   else:r.fulfill(status=404,body='Not found')
  elif 'EDW_FireOccurrenceCurrentEdition' in u:
   body={'count':len(fires)} if 'returnCountOnly' in q else {'objectIds':[f['attributes']['objectid'] for f in fires]} if 'returnIdsOnly' in q else {'features':[f for f in fires if f['attributes']['objectid'] in set(map(int,q['objectIds'][0].split(',')))]}
   r.fulfill(status=200,content_type='application/json',headers=headers,body=json.dumps(body))
  elif 'fems.fs2c.usda.gov' in u:
   a=q['startDate'][0][:10];b=q['endDate'][0][:10];body='StationID,ObservationTime,FuelModelType,NFDRType,NFDRQAFlag,ERC,BI\n'+''.join(f"{station['id']},{d},Z,O,0,{x},{z}\n" for d,x,z in rows if a<=d<=b)
   r.fulfill(status=200,content_type='text/csv',headers=headers,body=body)
  else:r.abort()
 page.route('**/*',route)
 page.goto(base+f"fdop.html?lat={station['lat']}&lon={station['lon']}&stations={station['id']}&fuel=Z&start={start}&end={end}",wait_until='domcontentloaded',timeout=15000)
 page.wait_for_function("document.querySelectorAll('#fdStations input:checked').length===1",timeout=15000)
 page.locator('#fdHoldout').fill('2019');page.locator('#fdRun').click();page.wait_for_function("document.querySelector('#fdStatusTitle').textContent==='Analysis complete' || document.querySelector('#fdStatusTitle').textContent==='Analysis needs attention'",timeout=30000)
 assert page.locator('#fdStatusTitle').inner_text()=='Analysis complete',page.locator('#fdStatus').inner_text()
 assert page.evaluate('last.a.testAuc')==1
 assert page.evaluate('last.a.testConfusion.ba')==1
 assert not errors,errors
 page.screenshot(path='/tmp/fdop_smoke.png',full_page=False)
 print('FDOP browser startup, mock FOD, FEMS, worker, plots, independent AUC=1 and BA=1 passed.')
 browser.close()
