function queryDetailRanges(a){
 const B=eval("("+load("byteTools")+")")(),decode=eval("("+load("decodeUTF8")+")"),need=(v,m)=>{if(!v)throw Error(m);};
 let maximumParsedBytes=0,parsedMembers=0;
 const ws=i=>{while(i<a.length&&[32,9,10,13].includes(a[i]))i++;return i;};
 function stringEnd(i){need(a[i++]===34,"string opener");for(;i<a.length;i++){if(a[i]===92)i++;else if(a[i]===34)return i+1;}throw Error("string end");}
 function valueEnd(i){i=ws(i);if(a[i]===34)return stringEnd(i);if(a[i]===123||a[i]===91){let d=0;for(;i<a.length;i++){if(a[i]===34){i=stringEnd(i)-1;continue;}if(a[i]===123||a[i]===91)d++;else if(a[i]===125||a[i]===93){if(--d===0)return i+1;}}throw Error("container end");}let j=i;while(j<a.length&&![32,9,10,13,44,125,93].includes(a[j]))j++;need(j>i,"atom");return j;}
 function object(span){need(Array.isArray(span),"object span");let i=ws(span[0]);need(a[i++]===123,"object opener");const r=Object.create(null);i=ws(i);if(a[i]===125){need(i+1===span[1],"empty object end");return r;}while(i<span[1]){const e=stringEnd(i),k=JSON.parse(decode(a.subarray(i,e)));need(!Object.hasOwn(r,k),"duplicate object key");i=ws(e);need(a[i++]===58,"colon");i=ws(i);const j=valueEnd(i);r[k]=[i,j];i=ws(j);if(a[i]===125){need(i+1===span[1],"object end");return r;}need(a[i++]===44,"object separator");i=ws(i);}throw Error("object EOF");}
 function array(span,callback){need(Array.isArray(span),"array span");let i=ws(span[0]),n=0;need(a[i++]===91,"array opener");i=ws(i);if(a[i]===93){need(i+1===span[1],"empty array end");return 0;}while(i<span[1]){const j=valueEnd(i);callback([i,j],n++);i=ws(j);if(a[i]===93){need(i+1===span[1],"array end");return n;}need(a[i++]===44,"array separator");i=ws(i);}throw Error("array EOF");}
 function parse(span){need(Array.isArray(span)&&span[1]-span[0]<=300000,"bounded selected JSON");maximumParsedBytes=Math.max(maximumParsedBytes,span[1]-span[0]);parsedMembers++;return JSON.parse(decode(a.subarray(...span)));}
 function same(x,y){need(x&&y&&x[1]-x[0]===y[1]-y[0],"equal whole member extent");for(let i=0;i<x[1]-x[0];i++)need(a[x[0]+i]===a[y[0]+i],"equal whole member byte");}
 function pin(span){return{bytes:span[1]-span[0],sha256:B.sha256(a.subarray(...span))};}
 function compare(left,right){const l=object(left),r=object(right);for(const k of["outcome","state","audit_rows","descriptors_visited","complete_descriptor_trace"])same(l[k],r[k]);return[l,r];}
 function trace(span,upper){
  const out=new Uint8Array(span[1]-span[0]+16);let at=0,count=0;
  const write=s=>{need(at+s.length<=out.length,"bounded exact trace encoding");for(let i=0;i<s.length;i++){need(s.charCodeAt(i)<128,"trace ASCII");out[at++]=s.charCodeAt(i);}};
  array(span,(row,j)=>{const atoms=[];array(row,v=>{const raw=decode(a.subarray(...v));need(raw==="null"||/^(0|[1-9][0-9]*)$/.test(raw),"trace unsigned integer or null");atoms.push(raw);});need(atoms.length===4,"four descriptor columns");if(upper)need(atoms[0]===String(j+1),"ordered whole upper-bound scan");write((j?",\n":"[\n")+"  [\n    "+atoms.join(",\n    ")+"\n  ]");count++;});
  write(count?"\n]\n":"[]\n");return{count,bytes:at,sha256:B.sha256(out.subarray(0,at))};
 }
 const end=valueEnd(0);need(ws(end)===a.length,"complete EOF");
 return {object,array,parse,same,pin,compare,trace,top:object([ws(0),end]),literal:span=>decode(a.subarray(...span)),stats:()=>({maximum_parsed_member_bytes:maximumParsedBytes,parsed_members:parsedMembers})};
}