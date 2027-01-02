(async function(label,start,end){
 const index=load("owner-a79-"+label+"-index").json,root=load("owner-a79-remote-root"),pin=eval(load("owner-pure-pin-v3")).pin,dec=eval(load("owner-b64-decode-v1")),freeze=eval(load("owner-freeze-pure-v3"));
 let rows=load("owner-a79-"+label+"-transport-rows")||[],carrier=load("owner-a79-"+label+"-transport-base64")||[];
 for(let at=start;at<end;at+=10){
  const groups=[];for(let p=at;p<Math.min(end,at+10);p+=5)groups.push(index.pages.slice(p,Math.min(end,p+5)));
  const fetched=await Promise.allSettled(groups.map(g=>tools.mcp__codex_apps__h_read_multiple_files({host:"ai395",paths:g.map(r=>root+"/delivery-v1/"+label+"/pages/"+r.path),max_file_bytes:65536,max_response_bytes:262144})));
  const verified=[];
  for(let gi=0;gi<fetched.length;gi++){const f=fetched[gi];if(f.status!=="fulfilled")throw Error(String(f.reason));if(f.value.isError)throw Error(JSON.stringify(f.value));const data=JSON.parse(f.value.content[0].text);if(data.truncated||data.files.length!==groups[gi].length)throw Error("whole batch");for(let j=0;j<data.files.length;j++){const file=data.files[j],want=groups[gi][j],p=pin(file.text);if(!file.eof||Object.keys(p).some(k=>p[k]!==want.encoded[k])||file.size!==p.bytes||file.sha256!==p.sha256)throw Error("full encoded page "+want.path);const x=JSON.parse(file.text),b=dec(x.base64),bp=pin(b);if(x.index*32768!==want.offset||x.offset!==want.offset||Object.keys(bp).some(k=>bp[k]!==want.decoded[k])||Object.keys(bp).some(k=>bp[k]!==x.content[k]))throw Error("full decoded page "+want.path);verified.push({file,want,x});}}
  const frozen=await Promise.allSettled(verified.map(async x=>{const p=await freeze(x.file.text,"tools/current_runtime/a79_polynomial_composition_v1/capsules/"+label+"/parts/"+x.want.path);return {...p,decoded:x.want.decoded,offset:x.want.offset,transport_version:x.file.version};}));
  for(let j=0;j<frozen.length;j++){if(frozen[j].status!=="fulfilled")throw Error(String(frozen[j].reason));const x=verified[j],row=frozen[j].value;const old=rows.find(y=>y.path===row.path);if(old&&old.git_blob_sha!==row.git_blob_sha)throw Error("changed original page");if(!old)rows.push(row);carrier[x.x.index]=x.x.base64;}
  store("owner-a79-"+label+"-transport-rows",rows);store("owner-a79-"+label+"-transport-base64",carrier);
  notify({label,complete_pages:rows.length,total:index.pages.length});
 }
 if(rows.length===index.pages.length){const all=new Uint8Array(index.archive.bytes);let n=0;for(let i=0;i<carrier.length;i++){const b=dec(carrier[i]);all.set(b,n);n+=b.length;}const actual=pin(all);if(n!==all.length||Object.keys(actual).some(k=>actual[k]!==index.archive[k]))throw Error("whole ZIP exact inverse");store("owner-a79-"+label+"-transport-whole-pass",actual);text({label,all_pages_complete:rows.length,whole_zip:actual});}
 return{label,complete_pages:rows.length,total:index.pages.length};
})