function validateJSONBytes(a){
 if(!(a instanceof Uint8Array))throw Error("expected bytes");
 let i=0,maxDepth=0,objects=0,arrays=0,strings=0,numbers=0,literals=0,maxStringBytes=0;
 const topKeys=[],decode=eval("("+load("decodeUTF8")+")");
 const fail=m=>{throw Error(m+" at byte "+i);};
 const ws=()=>{while(i<a.length&&(a[i]===32||a[i]===9||a[i]===10||a[i]===13))i++;};
 function string(key){
  if(a[i++]!==34)fail("string opener");const start=i-1;strings++;
  while(i<a.length){const q=a[i++];if(q===34){maxStringBytes=Math.max(maxStringBytes,i-start);return key?JSON.parse(decode(a.subarray(start,i))):undefined;}
   if(q===92){if(i>=a.length)fail("truncated escape");const e=a[i++];if(e===117){for(let k=0;k<4;k++){const h=a[i++];if(!((h>=48&&h<=57)||(h>=65&&h<=70)||(h>=97&&h<=102)))fail("unicode escape");}}else if(![34,92,47,98,102,110,114,116].includes(e))fail("invalid escape");}
   else if(q<32)fail("string control");
   else if(q>=128){let n,min,cp;if(q>=194&&q<=223){n=1;min=128;cp=q&31;}else if(q>=224&&q<=239){n=2;min=2048;cp=q&15;}else if(q>=240&&q<=244){n=3;min=65536;cp=q&7;}else fail("UTF8 leader");for(let k=0;k<n;k++){const v=a[i++];if(v===undefined||(v&192)!==128)fail("UTF8 continuation");cp=(cp<<6)|(v&63);}if(cp<min||cp>1114111||(cp>=55296&&cp<=57343))fail("UTF8 codepoint");}
  }fail("unterminated string");
 }
 function value(depth){
  if(depth>512)fail("JSON nesting limit");maxDepth=Math.max(maxDepth,depth);ws();const q=a[i];
  if(q===123){i++;objects++;const keys=new Set();ws();if(a[i]===125){i++;return;}while(true){ws();if(a[i]!==34)fail("object key");const k=string(true);if(keys.has(k))fail("duplicate object key");keys.add(k);if(depth===0)topKeys.push(k);ws();if(a[i++]!==58)fail("colon");value(depth+1);ws();const end=a[i++];if(end===125)return;if(end!==44)fail("object separator");}}
  if(q===91){i++;arrays++;ws();if(a[i]===93){i++;return;}while(true){value(depth+1);ws();const end=a[i++];if(end===93)return;if(end!==44)fail("array separator");}}
  if(q===34){string(false);return;}
  if(q===116||q===102||q===110){const word=q===116?"true":q===102?"false":"null";for(let k=0;k<word.length;k++)if(a[i++]!==word.charCodeAt(k))fail("literal");literals++;return;}
  if(q===45||(q>=48&&q<=57)){numbers++;if(a[i]===45)i++;if(a[i]===48)i++;else{if(!(a[i]>=49&&a[i]<=57))fail("integer");while(a[i]>=48&&a[i]<=57)i++;}
   if(a[i]===46){i++;if(!(a[i]>=48&&a[i]<=57))fail("fraction");while(a[i]>=48&&a[i]<=57)i++;}
   if(a[i]===101||a[i]===69){i++;if(a[i]===43||a[i]===45)i++;if(!(a[i]>=48&&a[i]<=57))fail("exponent");while(a[i]>=48&&a[i]<=57)i++;}return;
  }fail("value");
 }
 value(0);ws();if(i!==a.length)fail("trailing bytes");return{bytes:a.length,complete_UTF8:true,complete_JSON:true,duplicate_object_keys:false,top_level_keys:topKeys,objects,arrays,strings,numbers,literals,maximum_depth:maxDepth,maximum_encoded_string_bytes:maxStringBytes};
}