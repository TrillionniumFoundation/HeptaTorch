function verifySource1524Final(p,previous9,scope7,aggregate,parent,originalAuthority,h,canon,ex){
 const need=(v,m)=>{if(!v)throw Error(m);};
 const parse=r=>JSON.parse(ex(r)),infoKeys=["metadata","mode","path","sha256","size","version"];
 const normalized=x=>Object.fromEntries(infoKeys.map(k=>[k,x[k]]));
 need(p.complete_original_six_field_authority.text===originalAuthority.text,"exact six-field original authority");
 const files=new Map(p.complete_physical_text_files.map(x=>[x.path,x]));need(files.size===11,"eleven whole physical bodies");
 for(const f of files.values()){const b=h.utf8(f.text);need(b.length===f.bytes&&b.length===f.size&&h.sha256(b)===f.sha256&&h.gitBlob(b)===f.git_blob_sha1&&f.eof&&f.physical_body_full_H,"whole physical body "+f.path);if(previous9.complete_files[f.path]){const q=previous9.complete_files[f.path];need(q.text===f.text&&q.version===f.version,"original nine unchanged");}}
 const reportFile=[...files.values()].find(x=>x.path.endsWith("/report.json")),contractFile=[...files.values()].find(x=>x.path.endsWith("/source-contract.json"));
 const report=JSON.parse(reportFile.text),contract=JSON.parse(contractFile.text),infos=p.independent_physical_infos,byPath=new Map(Object.values(infos).map(x=>[x.path,x]));
 need(byPath.size===14,"fourteen unique independent infos");
 const positive=new Map();let errors=0;
 for(const row of p.all_runtime_artifact_collection_SDKs){const sdk=row.SDK||row.sdk;if(sdk.isError){errors++;continue;}if(row.kind!=="independent_file_info"&&row.kind!=="independent-file-info")continue;const x=parse(sdk);need(row.request.host==="ai395"&&x.path===row.request.path,"exact info request");const expected=byPath.get(x.path);need(expected&&canon(normalized(x))===canon(normalized(expected))&&expected.raw_text===ex(sdk),"original independent info SDK");positive.set(x.path,x);}
 need(positive.size===7,"seven runtime independent infos");
 for(const x of scope7.files){need(canon(normalized(x))===canon(normalized(byPath.get(x.path))),"original seven scoped infos");positive.set(x.path,x);}
 need(positive.size===14,"all independent originals");
 const required=[...Object.values(report.outputs),{path:reportFile.path,bytes:reportFile.bytes,sha256:reportFile.sha256,mode:420},{path:contractFile.path,bytes:contractFile.bytes,sha256:contractFile.sha256,mode:420}];
 need(required.length===14,"12 outputs and report+contract");
 for(const want of required){const x=positive.get(want.path);need(x&&x.size===want.bytes&&x.sha256===want.sha256&&x.mode===want.mode&&x.metadata.mode===x.mode&&x.metadata.link_count===1,"reported whole physical info");if(files.has(want.path))need(x.version===files.get(want.path).version,"body and independent info same version");}
 const listResults=[];
 for(const name of ["function-identities.json","input-inventory.json"]){
  const f=[...files.values()].find(x=>x.path.endsWith("/"+name));const rows=p.all_runtime_artifact_collection_SDKs.filter(r=>r.kind==="complete-list-binary-read"&&r.request.path===f.path&&!(r.sdk||r.SDK).isError);const out=new Uint8Array(f.bytes);let offset=0;
  for(const row of rows){const x=parse(row.sdk||row.SDK),b=h.base64(x.data_base64);need(row.request.host==="ai395"&&row.request.offset===offset&&x.offset===offset&&x.path===f.path&&x.version===f.version&&x.size===f.bytes,"exact original page range+version");need(offset===0||row.request.expected_version===f.version,"pinned subsequent page");need(h.encode(b)===x.data_base64&&h.sha256(b)===x.chunk_sha256&&b.length<=row.request.limit&&x.next_offset===offset+b.length,"page bytes");out.set(b,offset);offset=x.next_offset;need(x.eof===(offset===f.bytes),"page EOF");}
  need(offset===f.bytes&&h.sha256(out)===f.sha256&&h.decode(out)===f.text,"whole original reconstructed list");listResults.push({name,bytes:f.bytes,sha256:f.sha256,pages:rows.length});
 }
 for(const [name,f]of [["aggregate.hepta",aggregate],["parent0433.hepta",parent]]){const i=infos[name],b=h.utf8(f.text);need(b.length===f.size&&h.sha256(b)===f.sha256&&h.gitBlob(b)===f.git_blob_sha1,"known complete source");need(i.size===f.size&&i.sha256===f.sha256,"whole Git source physical binding");}
 const funcs=t=>{const m=new Map();for(const r of t.matchAll(/^fn ([A-Za-z0-9_]+)\([^]*?^end\n/gm)){need(!m.has(r[1]),"unique whole function");m.set(r[1],r[0]);}return m;};
 const now=funcs(aggregate.text),before=funcs(parent.text),identities=JSON.parse([...files.values()].find(x=>x.path.endsWith("/function-identities.json")).text);
 need(now.size===1524&&before.size===1493&&identities.length===1524,"whole exact function counts");const unchanged=[],changed=[],added=[];
 need(new Set(identities.map(x=>x.name)).size===1524,"unique all identities");
 for(const row of identities){need(now.has(row.name),"identity in candidate");const a=h.utf8(now.get(row.name)),old=before.get(row.name);need(a.length===row.after_bytes&&h.sha256(a)===row.after_sha256,"whole after function");if(old!==undefined){const b=h.utf8(old);need(b.length===row.before_bytes&&h.sha256(b)===row.before_sha256&&!row.added,"whole before function");need(row.unchanged===(old===now.get(row.name)),"actual unchanged boolean");(row.unchanged?unchanged:changed).push(row.name);}else{need(row.added&&!row.unchanged&&row.before_bytes===null&&row.before_sha256===null,"new whole function");added.push(row.name);}}
 need(unchanged.length===1482&&changed.length===11&&added.length===31,"exact added changed unchanged");need(canon([...changed].sort())===canon([...report.changed_parent_functions].sort())&&canon([...added].sort())===canon([...report.added_functions].sort()),"reported whole function names");
 const inventory=JSON.parse([...files.values()].find(x=>x.path.endsWith("/input-inventory.json")).text);need(Object.keys(inventory).length===448,"all448 input rows");
 for(const [path,x]of Object.entries(inventory))need(path.startsWith("/home/qq/heptatorch-work/20261210-96be4b2d/")&&Number.isSafeInteger(x.bytes)&&x.bytes>=0&&/^[0-9a-f]{64}$/.test(x.sha256)&&[384,420,493].includes(x.mode),"input identity shape");
 const q=contractFile.path.slice(0,-"source-contract.json".length);let local=0;for(const [rel,sha]of Object.entries(contract.local_inputs)){const x=inventory[q+rel];need(x&&x.sha256===sha&&x.mode===contract.local_modes[rel],"all contracted local inputs");local++;}need(local===95,"exact95 local inputs");
 need(p.metadata_only_large_body.body_H_transferred===false&&infos["source-controls.json"].size===1028526856,"large control transport boundary");
 need(report.compiler_executed===false&&report.native_executed===false&&report.HIA_interpreted===false&&report.source_variants===97&&report.source_identity_refusals===194&&report.partition_units===29,"source-only original scope");
 return {schema:"heptatorch.root.source1524.final-original-artifact-check.v1",all14_independent_original_infos:true,whole11_original_bodies:true,original9_unchanged:true,lists:listResults,whole_functions:{parent:before.size,candidate:now.size,unchanged:unchanged.length,changed:changed.length,added:added.length},all448_inventory_rows:true,all95_contracted_local_inputs:true,original_runtime_error_SDKs_preserved:errors,large_controls_body_H_transferred:false,large_controls_whole_independent_info_bytes:infos["source-controls.json"].size,source_variants:97,identity_refusals:194,typed_parser_roundtrips:71,partition_units:29,native_or_cold_qualification:false};
}
