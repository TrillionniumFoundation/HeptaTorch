function exactObject(raw,key){
 const marker='\n  '+JSON.stringify(key)+': ';let start=raw.indexOf(marker);
 if(start<0||raw.indexOf(marker,start+1)>=0)throw Error("unique top-level key "+key);
 start+=marker.length;if(raw[start]!=="{")throw Error("top-level object "+key);
 let depth=0,quoted=false,escaped=false;
 for(let i=start;i<raw.length;i++){const c=raw[i];if(quoted){if(escaped)escaped=false;else if(c==="\\")escaped=true;else if(c==='"')quoted=false;continue;}
 if(c==='"'){quoted=true;continue;}if(c==="{")depth++;if(c==="}"&&--depth===0)return raw.slice(start,i+1);}
 throw Error("complete top-level object");
}
