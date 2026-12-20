function createMain3908OriginalDocumentProjector(U,UTF8,options,onValue){
 "use strict";
 function need(v,m){if(!v)throw Error("wide840 streaming original JSON: "+m);}
 need(options&&Number.isSafeInteger(options.maximum_document_bytes)&&options.maximum_document_bytes>0&&(options.maximum_document_bytes<=16777216||(options.label==="applications/step16x2/image-admission/report.json"&&options.maximum_document_bytes===25578109&&options.complete_original_sha256==="8b7f45123d8bd60a2c2d2cb6e5879b7dbf7f0856fb34504d437c8c086aba9453")||(options.label==="applications/step16x2/historical-reference/f64step16/restored/complete-originals.json"&&options.maximum_document_bytes===16940568&&options.complete_original_sha256==="6e011429ef9327eec0cd7860d8e113675f0656eef76b237e2f80055da82ae41b"))&&typeof options.select==="function"&&typeof onValue==="function","fixed bounded projection arguments");
 const maxBytes=options.maximum_document_bytes,stack=[{kind:"root",state:"value",path:[]}];let token=null,capture=null,carry=new Uint8Array(0),byteCount=0,charCount=0,values=0,sections=0,maxDepth=0,maxCapture=0,closed=false;const rootKeys=[],arrayCounts=Object.create(null);
 const fail=m=>{throw Error((options.label||"original context")+": "+m+" at character "+charCount);};
 function top(){return stack[stack.length-1];}
 function pathFor(){const f=top();return f.kind==="root"?[]:f.kind==="array"?f.path.concat(f.index):f.path.concat(f.key);}
 function emitChar(c){if(!capture)return;capture.block+=c;capture.chars++;if(capture.block.length>=4096){capture.parts.push(capture.block);capture.block="";}if(capture.chars>maxBytes)fail("selected JSON token exceeds original document bound");}
 function begin(path){if(!capture&&options.select(path)===true)capture={path:path.slice(),parts:[],block:"",chars:0,start:charCount};}
 function finish(path){values++;if(capture&&path.length===capture.path.length&&path.every((x,i)=>x===capture.path[i])){if(capture.block)capture.parts.push(capture.block);const raw=capture.parts.join(""),ident=U.identity(raw);if(ident.bytes>maxBytes)fail("full selected token exceeds document byte bound");maxCapture=Math.max(maxCapture,ident.bytes);const receipt={path:capture.path.slice(),raw,identity:ident,start_character:capture.start,end_character_exclusive:charCount};capture=null;sections++;const r=onValue(receipt);if(r!==undefined)fail("projection consumer must be synchronous");}
 const f=top();if(f.kind==="root"){if(f.state!=="value")fail("duplicate root");f.state="done";}else if(f.kind==="object"){if(f.state!=="value")fail("object value state");f.state="commaOrEnd";}else{if(f.state!=="valueOrEnd"&&f.state!=="valueAfterComma")fail("array value state");f.index++;f.state="commaOrEnd";}}
 function endContainer(c){const f=top();if(c==="}"&&f.kind!=="object"||c==="]"&&f.kind!=="array")fail("mismatched closing delimiter");if(f.kind==="object"&&!["keyOrEnd","commaOrEnd"].includes(f.state)||f.kind==="array"&&!["valueOrEnd","commaOrEnd"].includes(f.state))fail("trailing comma or incomplete container");emitChar(c);charCount++;stack.pop();if(f.kind==="array"&&(f.path.length<=1||typeof options.countArray==="function"&&options.countArray(f.path)))arrayCounts[JSON.stringify(f.path)]=f.index;finish(f.path);}
 function stringDone(t){let decoded;if(t.key){try{decoded=JSON.parse(t.raw);}catch{fail("invalid whole object key");}const f=top();if(f.keys.has(decoded))fail("duplicate complete object key");f.keys.add(decoded);f.key=decoded;f.state="colon";if(f.path.length===0)rootKeys.push(decoded);}else finish(t.path);}
 function process(text){let i=0;while(i<text.length){const c=text[i];
  if(token){const t=token;
   if(t.kind==="number"){if(/[0-9eE+.\-]/.test(c)){t.raw+=c;emitChar(c);i++;charCount++;continue;}if(!/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?$/.test(t.raw))fail("invalid complete number");token=null;finish(t.path);continue;}
   if(t.kind==="literal"){if(c!==t.expected[t.at])fail("invalid literal");emitChar(c);i++;charCount++;t.at++;if(t.at===t.expected.length){token=null;finish(t.path);}continue;}
   if(t.kind==="string"){if(t.key)t.raw+=c;emitChar(c);i++;charCount++;
    if(t.unicode){if(!/[0-9a-fA-F]/.test(c))fail("invalid Unicode escape");t.unicode--;continue;}
    if(t.escape){if(c==="u")t.unicode=4;else if(!'"\\/bfnrt'.includes(c))fail("invalid string escape");t.escape=false;continue;}
    if(c==="\\"){t.escape=true;continue;}if(c==='"'){token=null;stringDone(t);continue;}if(c.charCodeAt(0)<32)fail("unescaped control character");continue;
   }
  }
  if(c===" "||c==="\n"||c==="\r"||c==="\t"){emitChar(c);i++;charCount++;continue;}
  const f=top();if(f.state==="done")fail("extra root data");
  if(f.kind==="object"&&(f.state==="keyOrEnd"||f.state==="keyAfterComma")){if(c==="}"&&f.state==="keyOrEnd"){endContainer(c);i++;continue;}if(c!=='"')fail("object key required");emitChar(c);token={kind:"string",key:true,raw:'"',escape:false,unicode:0};i++;charCount++;continue;}
  if(f.kind==="object"&&f.state==="colon"){if(c!==":")fail("colon required");emitChar(c);f.state="value";i++;charCount++;continue;}
  if(f.state==="commaOrEnd"){if((f.kind==="object"&&c==="}")||(f.kind==="array"&&c==="]")){endContainer(c);i++;continue;}if(c!==",")fail("container separator");emitChar(c);f.state=f.kind==="object"?"keyAfterComma":"valueAfterComma";i++;charCount++;continue;}
  if(f.kind==="array"&&f.state==="valueOrEnd"&&c==="]"){endContainer(c);i++;continue;}
  const path=pathFor();begin(path);
  if(c==="{"||c==="["){emitChar(c);stack.push(c==="{"?{kind:"object",state:"keyOrEnd",path,key:null,keys:new Set()}:{kind:"array",state:"valueOrEnd",path,index:0});maxDepth=Math.max(maxDepth,stack.length-1);if(maxDepth>512)fail("depth exceeds original512");i++;charCount++;continue;}
  if(c==='"'){emitChar(c);token={kind:"string",key:false,path,escape:false,unicode:0};i++;charCount++;continue;}
  if(c==="t"||c==="f"||c==="n"){const expected=c==="t"?"true":c==="f"?"false":"null";emitChar(c);token={kind:"literal",expected,at:1,path};i++;charCount++;continue;}
  if(c==="-"||(c>="0"&&c<="9")){emitChar(c);token={kind:"number",raw:c,path};i++;charCount++;continue;}
  fail("JSON value required");
 }}
 function feed(bytes,range){need(!closed&&bytes instanceof Uint8Array,"one open original byte stream");if(range)need(range.start===byteCount&&range.end_exclusive===byteCount+bytes.length,"consecutive original ranges");byteCount+=bytes.length;if(byteCount>maxBytes)fail("document beyond fixed identity size");const joined=new Uint8Array(carry.length+bytes.length);joined.set(carry);joined.set(bytes,carry.length);let cut=joined.length;if(cut){let p=cut-1;while(p>=0&&(joined[p]&0xc0)===0x80)p--;if(p>=0){const lead=joined[p],required=lead<0x80?1:lead>=0xc2&&lead<=0xdf?2:lead>=0xe0&&lead<=0xef?3:lead>=0xf0&&lead<=0xf4?4:1;if(cut-p<required)cut=p;}}carry=joined.slice(cut);if(carry.length>3)fail("UTF8 carry exceeds3");process(UTF8.decode(joined.subarray(0,cut)));}
 function finishDocument(){need(!closed,"single document finalization");closed=true;if(carry.length)fail("incomplete UTF8 at whole EOF");if(token&&token.kind==="number"){if(!/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?$/.test(token.raw))fail("invalid number at EOF");const p=token.path;token=null;finish(p);}if(token||capture||stack.length!==1||top().state!=="done")fail("incomplete JSON at exact EOF");if(byteCount!==maxBytes)fail("whole fixed original byte extent missing");return {whole_original_bytes:byteCount,complete_characters:charCount,complete_values:values,selected_sections:sections,maximum_selected_token_bytes:maxCapture,maximum_structural_depth:maxDepth,complete_root_keys:rootKeys,complete_array_counts:arrayCounts,complete_JSON_grammar_verified:true,duplicate_keys_rejected:true,complete_UTF8_verified:true};}
 return Object.freeze({feed,finish:finishDocument});
}
