async function readComposedPageBatch(maxGroups=4){
 const H=eval("("+load("hashsource")+")")(),loss=eval("("+load("where-composed-lossless-json-fn")+")"),plan=load("where-composed-transport-page-plan"),pending=plan.filter(x=>!load("where-composed-page:"+x.page.path));
 const todo=pending.slice(0,maxGroups*4),groups=[];for(let i=0;i<todo.length;i+=4)groups.push(todo.slice(i,i+4));
 const observations=load("where-composed-page-observations")||[],errors=[];
 const result=await Promise.allSettled(groups.map(async g=>{
  const r=await tools.mcp__codex_apps__h_read_multiple_files({host:"ai395",paths:g.map(x=>x.page.path),max_file_bytes:65536,max_response_bytes:262144});
  if(r.isError){errors.push({paths:g.map(x=>x.page.path),response:r});return{failed:true};}
  const o=loss(r.content.find(x=>x.type==="text").text);if(o.files.length!==g.length)throw Error("complete group population");
  for(const f of o.files){const wanted=g.find(x=>x.page.path===f.path);if(!wanted)throw Error("unexpected page");const p=wanted.page,st=p.new_physical_fields,dec=x=>String(x).replace(/^@integer:/,""),version=[st[0],st[1],st[6],st[7],st[8]].map(dec).join(":");
   if(!f.eof||f.size!==p.bytes||f.sha256!==p.sha256||H.pin(f.text).bytes!==p.bytes||H.pin(f.text).sha256!==p.sha256||f.version!==version)throw Error("page bytes/version "+f.path);
   store("where-composed-page:"+f.path,f);observations.push({path:f.path,size:f.size,sha256:f.sha256,version:f.version,eof:f.eof,label:wanted.label,role:wanted.role,index:p.index,offset:p.offset});
  }return{files:g.length};
 }));
 store("where-composed-page-observations",observations);
 for(const r of result)if(r.status==="rejected")errors.push({error:String(r.reason),stack:r.reason?.stack});
 if(errors.length){const before=load("where-composed-page-errors")||[];store("where-composed-page-errors",[...before,...errors]);}
 const U=eval("("+load("upload")+")"),prefix=load("where-composed-prefix"),sealed=[];
 for(const label of load("where-composed-transport-labels")){
  const m=load("where-composed-page-manifest-doc:"+label),kind=/^\d+$/.test(label)?"case-"+label:label;
  for(const f of m.files){if(f.role==="REPORT.json"||load("where-composed-transport-row:"+label+":"+f.role))continue;
   const all=f.pages.map(p=>load("where-composed-page:"+p.path));if(all.some(x=>!x))continue;
   let off=0;for(let i=0;i<f.pages.length;i++){const p=f.pages[i];if(p.index!==i||p.offset!==off)throw Error("page ordering");off+=p.bytes;}if(off!==f.bytes)throw Error("file complete coverage");
   const raw=all.map(x=>x.text).join("");if(H.pin(raw).bytes!==f.bytes||H.pin(raw).sha256!==f.sha256||H.gitsha(raw)!==f.git_blob_sha)throw Error("whole source file pin");
   store("where-composed-transport-file:"+label+":"+f.role,raw);
   const row=await U(prefix+"/actual/"+kind+"/"+f.role,raw);store("where-composed-transport-row:"+label+":"+f.role,row);sealed.push({label,role:f.role,git_blob_sha:row.git_blob_sha,bytes:row.bytes});
  }
 }
 return{read:todo.length,done:plan.filter(x=>!!load("where-composed-page:"+x.page.path)).length,total:plan.length,sealed,errors};
}
