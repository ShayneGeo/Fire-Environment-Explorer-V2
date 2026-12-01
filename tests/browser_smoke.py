"""Optional offline smoke test using Chromium and Playwright, not needed for deployment."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from pathlib import Path
from functools import partial
from playwright.sync_api import sync_playwright
import json

root=Path(__file__).resolve().parents[1]/'docs'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
url='https://fee-test.example.org/'
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'],headless=True)
    page=browser.new_page(viewport={'width':1400,'height':900})
    errors=[];api_requests=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    def route(r):
        if r.request.url.startswith(url):
            if '/api/' in r.request.url: api_requests.append(r.request.url)
            from urllib.parse import urlsplit
            import mimetypes
            name=urlsplit(r.request.url).path.lstrip('/') or 'index.html'
            f=root/name
            if f.is_file(): r.fulfill(status=200,content_type=mimetypes.guess_type(str(f))[0] or 'application/octet-stream',body=f.read_bytes())
            else: r.fulfill(status=404,body='Not found')
        else: r.abort()
    page.route('**/*',route)
    page.goto(url,wait_until='domcontentloaded')
    page.wait_for_function("document.querySelector('#serverVersion').textContent.includes('browser ready')",timeout=15000)
    station=page.evaluate("stationCatalog.find(s=>s.id==='20503')")
    page.evaluate("s=>{activeIncident.lat=+s.lat;activeIncident.lon=+s.lon;activeIncident.date='2020-08-15';activeIncident.selected=[s.id];activeIncident.fuel='Z';setActive(activeIncident.id);saveSoon()}",station)
    page.locator('#feeDataSources').click()
    daily='StationID,ObservationTime,FuelModelType,NFDRType,ERC,BI\n'+''.join(f'20503,{y}-08-15,Z,O,{20+y%7},{30+y%9}\n' for y in range(2005,2021))
    page.locator('#feeImportFiles').set_input_files({'name':'synthetic_daily.csv','mimeType':'text/csv','buffer':daily.encode()})
    page.locator('#feeImportGo').click()
    page.wait_for_function("document.querySelector('#feeDataStatus').textContent.includes('Imported 1')")
    page.locator('#feeImportKind').select_option('weather')
    wx='StationID,Date,ObservationType,TemperatureMin(F),TemperatureMax(F),RelativeHumidityMin(%),RelativeHumidityMax(%),Precipitation24hr(in)\n'+''.join(f'20503,{y}-08-15,O,50,80,20,70,0.1\n' for y in range(2005,2021))
    page.locator('#feeImportFiles').set_input_files({'name':'synthetic_weather.csv','mimeType':'text/csv','buffer':wx.encode()})
    page.locator('#feeImportGo').click()
    page.wait_for_function("document.querySelectorAll('#feeImportList [data-remove]').length===2")
    page.locator('#feeDataClose').click()
    page.wait_for_function("document.querySelector('#serverVersion').textContent.includes('browser ready')&&typeof activeIncident!=='undefined'&&activeIncident?.selected?.includes('20503')")
    page.locator('#runButton').click()
    page.wait_for_function("typeof results!=='undefined'&&results&&results.daily.length>0&&!results._vg32WeatherLoading",timeout=20000)
    result=page.evaluate("({daily:results.daily.length,weather:results.raw.weather,nfdr:results.raw.nfdr,mode:FEEClient.mode(),warnings:results.warnings})")
    assert result['nfdr']==16 and result['weather']==16 and result['mode']=='import',result
    assert not api_requests,api_requests
    assert not errors,errors
    print('Static website startup + CSV import + IndexedDB persistence + daily analysis passed:',json.dumps(result))
    browser.close()
server.shutdown()
