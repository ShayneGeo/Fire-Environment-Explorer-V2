importScripts('fdop-core.js');
onmessage=e=>{try{const result=FDOPCore.analyze(e.data,(done,total)=>postMessage({progress:{done,total}}));postMessage({result})}catch(error){postMessage({error:error.message})}};
