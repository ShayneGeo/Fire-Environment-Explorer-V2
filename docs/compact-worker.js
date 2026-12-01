importScripts('browser-core.js');
self.onmessage=({data})=>{try{self.postMessage({value:FEECore.compact(data.text,data.ids,data.fuel,data.year,data.catalog)})}catch(e){self.postMessage({error:e.message})}};
