async function freezeCapturePageGroup(role,beginIndex,endIndex){
 const parse=r=>JSON.parse(r.content.find(x=>x.type==="text").text);
 const index=JSON.parse(load("sgd:native-review:capture-"+role+"-raw:INDEX.json"));
 const info=parse(load("sgd:native-review:capture-"+role+"-info:complete.zip"));
 if(info.size!==index.ZIP.bytes||info.sha256!==index.ZIP.sha256)throw Error("whole capture info binding");
 const HB=eval(load("recovery:hash-utf8")+"\nhashesBytes"),decode=eval("("+load("sgd:native-review:ascii-b64-decoder")+")");
 const pages=[];
 for(let i=beginIndex;i<Math.min(endIndex,index.pages.length);i+=2){
  const selected=index.pages.slice(i,Math.min(i+2,endIndex,index.pages.length));
  const rs=await Promise.allSettled(selected.map(async expected=>{
   const r=await tools.mcp__codex_apps__h_binary_read({host:"ai395",path:info.path,offset:expected.offset,limit:65536,expected_version:info.version});
   store("sgd:native-review:page-attempt:"+role+":"+expected.offset,r);
   const j=parse(r),s=decode(j.data_base64),bytes=Array.from(s,c=>c.charCodeAt(0)),pin=HB(bytes);
   if(j.offset!==expected.offset||j.next_offset!==expected.offset+pin.bytes||j.version!==info.version||j.size!==index.ZIP.bytes||j.eof!==(j.next_offset===index.ZIP.bytes))throw Error("exact same-version page envelope");
   for(const k of ["bytes","sha256","git_blob_sha"])if(pin[k]!==expected[k])throw Error("independent page hash "+k);
   if(j.chunk_sha256!==pin.sha256)throw Error("connector page hash");
   return {offset:expected.offset,decoded:pin,original_tool_response:r};
  }));
  for(const r of rs){if(r.status!=="fulfilled")throw Error(String(r.reason));pages.push(r.value);}
 }
 const end=pages.at(-1).offset+pages.at(-1).decoded.bytes;
 const value={schema:"heptatorch.complete_zip.original_fixed_version_H_pages.v1",host:"ai395",path:info.path,version:info.version,whole:index.ZIP,offset:pages[0].offset,next_offset:end,eof:end===index.ZIP.bytes,pages};
 const textValue=JSON.stringify(value,null,2)+"\n";
 const freeze=eval(load("recovery:helpers")+"\nfreezeBody");
 const row=await freeze(textValue,load("sgd:native-review:prefix")+"/complete-"+role+"-capsule/pages-"+String(beginIndex).padStart(3,"0")+"-"+String(Math.min(endIndex,index.pages.length)-1).padStart(3,"0")+".json");
 const rows=load("sgd:native-review:rows");rows.push(row);store("sgd:native-review:rows",rows);
 const groups=load("sgd:native-review:capture-"+role+"-page-groups")||[];groups.push({...row,first_page:beginIndex,pages:pages.length,offset:value.offset,next_offset:end,eof:value.eof});store("sgd:native-review:capture-"+role+"-page-groups",groups);
 store("blob:"+row.git_blob_sha,null);
 for(const page of pages)store("sgd:native-review:page-attempt:"+role+":"+page.offset,null);
 return groups.at(-1);
}