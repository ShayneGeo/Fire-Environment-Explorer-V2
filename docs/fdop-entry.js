/* Open the independent FDOP workspace without losing the incident workspace. */
'use strict';
document.getElementById('viewFdop').addEventListener('click',()=>{
 const q=new URLSearchParams();const a=activeIncident;
 if(a){if(Number.isFinite(a.lat)&&Number.isFinite(a.lon)){q.set('lat',a.lat);q.set('lon',a.lon)}if(a.name)q.set('name',a.name);if(a.selected?.length)q.set('stations',a.selected.join(','));if(a.fuel)q.set('fuel',a.fuel);if(a.date){const year=Number(a.date.slice(0,4));q.set('end',String(Math.min(2024,year-1)));q.set('start',String(Math.max(2005,Number(results?.climoStart??2005))))}}
 location.href='./fdop.html?'+q;
});
