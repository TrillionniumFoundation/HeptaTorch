(function verify19f9f(U,C,I){
"use strict";
function need(x,m){if(!x)throw Error(m);}
function eq(a,b,m){need(U.canon(a)===U.canon(b),m);}
function keys(x){return Object.keys(x).sort();}
function int(x){if(typeof x==="number"){need(Number.isSafeInteger(x),"safe integer");return BigInt(x);}need(typeof x==="string"&&/^(?:__exact_integer__)?-?\d+$/.test(x),"lossless integer");return BigInt(x.replace("__exact_integer__",""));}
function pinned(t,p,m){const q=U.pin(t);need(q.bytes===p.bytes&&q.sha256===p.sha256&&(!p.git_blob_sha1||q.git_blob_sha1===p.git_blob_sha1),m);return q;}
function parse(t){return U.lossless(t);}
function hex(b){return Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");}
function hashBytes(b){return U.sha256(Array.from(b));}
function version(s){return [0,1,4,5,6].map(k=>s[k]).join(":");}
let facts=0,signatures=0;
function sig(s,kind,bytes,mode,links){need(Array.isArray(s)&&s.length===7&&s.every(x=>typeof x==="string"&&/^\d+$/.test(x)),"seven decimal signature fields");for(const x of s)need(int(x)>=0n&&int(x)<(1n<<64n),"uint64 signature");need(int(s[2])===BigInt((kind==="regular"?32768:16384)+mode)&&int(s[3])===BigInt(links)&&int(s[4])===BigInt(bytes),"signature mode/link/extent");signatures++;}
function fact(f,kind){need(f&&f.kind===kind&&Number.isSafeInteger(f.bytes)&&f.bytes>=0&&Number.isInteger(f.mode)&&f.mode>=0&&f.mode<=511&&Number.isInteger(f.links)&&f.links>=1&&f.uid===1000&&f.gid===1000,"complete original-owner fact");sig(f.signature,kind,f.bytes,f.mode,f.links);facts++;}
function normal(n){need(typeof n==="string"&&n.length&&!n.startsWith("/")&&!n.includes("\\")&&n.split("/").every(x=>x&&x!=="."&&x!==".."),"literal normalized relative name");}
function stableObject(x){if(Array.isArray(x))return x.map(stableObject);if(x!==null&&typeof x==="object"){const z={};for(const k of keys(x))z[k]=stableObject(x[k]);return z;}return x;}
function encoded(x){const s=JSON.stringify(stableObject(x),null,2)+"\n";need(/^[\x00-\x7f]*$/.test(s),"original canonical ASCII JSON domain");return s;}
function sdk(s){need(s&&!s.isError&&Array.isArray(s.content),"positive original SDK");const t=s.content.filter(x=>x.type==="text");need(t.length===1&&typeof t[0].text==="string","one original SDK literal");return parse(t[0].text);}
const hp={bytes:26150,sha256:"d43e8bb6346347562e125801f45540f04a2ca73c90e91d442c0135cf6001c8f6",git_blob_sha1:"59c2a8c82dfe06a3515f81e64aaae8ed21315879"};
pinned(I.original_H_text,hp,"exact original six-field H");
const H=parse(I.original_H_text);
eq(keys(H),["job_id","launch_raw","output_pages_raw","request","schema","terminal_raw"].sort(),"six authority fields");
need(H.schema==="heptatorch.original-H-authority.v1"&&H.job_id==="1a275511c82-10ced-19f9f","original successful restoration identity");
need(typeof H.launch_raw==="string"&&typeof H.terminal_raw==="string"&&Array.isArray(H.output_pages_raw)&&H.output_pages_raw.every(x=>typeof x==="string"),"all SDK strings retained");
const q=H.request;
need(U.sha256(U.utf8(U.canon(q)))==="a47ec679f433c3edf1b2d0c7c3cfedb5cc9ccdb1a6236b58034db5efd9123882","whole exact real-file request");
need(q.host==="ai395"&&q.executable==="/usr/bin/python3.14"&&q.timeout_seconds===600&&q.cpu_quota_percent===100&&q.memory_max_bytes===1073741824&&q.stdin===""&&U.canon(q.env)==="{}"&&q.idempotency_key==="root-overlap-view-vjp167-installed-missing179-real-file-entry-v3","original metadata-only resources and identity");
const L=parse(H.launch_raw),T=parse(H.terminal_raw);
need(L.reused===false&&L.job.id===H.job_id&&L.job.launch_state==="launched"&&L.launch.ok===true&&L.job.launch_error===null,"first actual launch");
for(const k of ["host","executable","cwd","idempotency_key"])need(L.job[k]===q[k],"launch exact "+k);
eq(L.job.args,q.args,"launch real argv");eq(L.job.env_keys,[],"original empty environment");
need(int(L.job.request_fingerprint)===16072504736326772492n&&L.job.request_digest==="df0d01e6e38a670c5fb8c4426ae248d48df5958e5f64388ca1c5cb0d33ac8add","lossless exact request identity");
need(T.job_id===H.job_id&&T.state==="succeeded"&&T.exit_code===0&&!T.cancelled&&!T.timed_out&&!T.automatic_retry&&T.output_complete&&T.output_durable&&T.terminal_publication_confirmed&&T.terminal_publication_protocol===1,"original durable terminal success");
const cursors={stdout:0,stderr:0},streams={stdout:"",stderr:""};
for(const raw of H.output_pages_raw){const p=parse(raw);need(p.job_id===H.job_id,"same original page job");for(const ch of ["stdout","stderr"]){const r=p[ch],b=U.utf8(r.text);need(r.offset===cursors[ch]&&r.next_offset===r.offset+b.length&&r.size===T.log_bytes[ch].stored&&r.bytes_hex===hex(b)&&r.eof===(r.next_offset===r.size),"whole original "+ch+" page");cursors[ch]=r.next_offset;streams[ch]+=r.text;}}
for(const ch of ["stdout","stderr"]){need(T.log_bytes[ch].seen===T.log_bytes[ch].stored&&T.log_bytes[ch].stored===cursors[ch]&&T.log_errors[ch]===null&&T.log_synced[ch]===true&&T.log_truncated[ch]===false,"complete durable "+ch);need(parse(H.output_pages_raw.at(-1))[ch].eof,"final EOF "+ch);}
need(cursors.stdout===7149&&cursors.stderr===0&&H.output_pages_raw.length===1,"exact original byte extents");
const emitted=parse(streams.stdout.trim());eq(keys(emitted),["receipt","result"],"one complete original result and receipt");
const rootH=parse(I.root_H_closure_text);
pinned(I.root_H_closure_text,{bytes:3560,sha256:"c9c921fd1ab1b1d8b57b711b7511b0a4de36802a1237112ffc1f541bd0f4ea97",git_blob_sha1:"ad0bf4c42f103bfc7313903e8588c7068260a9f9"},"ROOT actual H closure");
eq(rootH.original_H,hp,"ROOT exact original H");eq(rootH.external_report,emitted.receipt,"ROOT original report pin");
const beforeRoot=parse(I.before_root_text);
pinned(I.before_root_text,{bytes:10412,sha256:"87d031bba7ade01a08c42bdd2f7f793bb2d6b433e217db582ae8c1f1ed514320",git_blob_sha1:"061aaf380c40f1fbf0ce8ff3c9b348990a718756"},"complete prior ROOT actual census closure");
pinned(I.before_master_text,beforeRoot.master,"whole prior census actual master");
const bm=parse(I.before_master_text);
eq(bm.current_census,beforeRoot.current_census_storage,"same complete previous current census");
const controllerPin={bytes:82961,sha256:"34f4ff0baeeadaf4259c532e60130a8633d6a70202fdaa520368c1f06b9217a6",git_blob_sha1:"3a5407d373ef8e241351ffb29d3e592d7b759621"};
pinned(I.controller_text,controllerPin,"full actual controller");
const cfgLine=I.controller_text.split("\n").find(x=>x.startsWith("CFG=json.loads("));
need(cfgLine&&cfgLine.endsWith(")"),"one frozen JSON configuration literal");
const CFG=parse(JSON.parse(cfgLine.slice("CFG=json.loads(".length,-1)));
eq(CFG.current_census_root_review,U.pin(I.before_root_text),"execution-bound original ROOT review");
need(CFG.out===q.cwd+"/overlap-view-vjp167-installed-missing179-file-entry-restoration-v3"&&CFG.target===q.cwd+"/HeptaTorch/build/pytorch-reference-installed","one exact restoration namespace");
const out=CFG.out,target=CFG.target,base=target.slice(0,target.lastIndexOf("/"));
const infos={},files={},pages={},errors=[];let SDKs=0,binaryPages=0,multiFiles=0;
function acceptFile(path,text,size,sha,ver,eof){need(typeof text==="string"&&eof===true&&U.utf8(text).length===size&&U.pin(text).sha256===sha,"complete original text bytes");const x={path,text,size,sha256:sha,version:ver,eof};if(files[path])eq(files[path],x,"duplicate whole read exact");else files[path]=x;}
need(I.root_batch_texts.length===15&&I.publication_batch_texts.length===24,"all original physical SDK carrier population");
for(const batchText of [...I.root_batch_texts,...I.publication_batch_texts]){
 const batch=parse(batchText);need(Array.isArray(batch.records),"whole original batch records");
 for(const record of batch.records){SDKs++;const request=record.request;need(request.host==="ai395","same read-only host");
  if(record.sdk?.isError){errors.push({tool:record.tool,request,sdk:record.sdk});continue;}
  const r=sdk(record.sdk),tool=record.tool;
  if(tool.endsWith("h_file_info")){need(request.path===r.path&&r.size>=0&&Number.isSafeInteger(r.size),"exact independent info");if(infos[r.path])eq(infos[r.path],r,"same independent info");infos[r.path]=r;}
  else if(tool.endsWith("h_binary_read")){binaryPages++;const b=C.base64(r.data_base64);need(r.path===request.path&&r.offset===request.offset&&b.length<=request.limit&&r.next_offset===r.offset+b.length&&r.next_offset<=r.size&&hashBytes(b)===r.chunk_sha256&&r.eof===(r.next_offset===r.size),"exact original binary page");if(request.expected_version!==undefined)need(request.expected_version===r.version,"same requested version");const text=C.ascii(b);(pages[r.path]||(pages[r.path]=[])).push({offset:r.offset,next:r.next_offset,size:r.size,version:r.version,eof:r.eof,text});}
  else if(tool.endsWith("h_read_multiple_files")){need(r.encoding==="utf-8"&&r.atomic_snapshot===false&&r.truncated===false&&Array.isArray(r.files),"whole read_multiple reply");eq(r.files.map(x=>x.path),request.paths,"all and only requested read_multiple paths");for(const x of r.files){multiFiles++;acceptFile(x.path,x.text,x.size,x.sha256,x.version,x.eof);}}
  else throw Error("unexpected physical tool "+tool);
 }
}
for(const [path,rows]of Object.entries(pages)){rows.sort((a,b)=>a.offset-b.offset);let at=0,txt="",ver=rows[0].version,size=rows[0].size;for(const x of rows){need(x.offset===at&&x.version===ver&&x.size===size,"contiguous same-version binary file");txt+=x.text;at=x.next;}need(at===size&&rows.at(-1).eof,"whole binary file double boundary");acceptFile(path,txt,size,U.pin(txt).sha256,ver,true);}
need(errors.length===5,"all five observed read errors retained");const readErrorTexts=errors.map(e=>e.sdk.content.filter(x=>x.type==="text").map(x=>x.text).join("\n"));need(readErrorTexts.filter(x=>x==="remote helper on ai395-lan failed with 255\nstdout:\n\nstderr:\nConnection closed by 10.77.0.2 port 22").length===4&&readErrorTexts.filter(x=>x==="multi-file read could not complete; verify configured read roots, regular single-link files, strict UTF-8 and byte budgets").length===1,"four literal SSH255 and one literal generic multi-file error preserved without inferred cause");
need(keys(infos).length===11,"eleven independent root infos");
const rootPins={report:emitted.receipt,...emitted.result.outputs};
need(keys(rootPins).length===11,"eleven root artifact roles");
for(const [role,p]of Object.entries(rootPins)){const info=infos[p.path];need(p.path.startsWith(out+"/")&&info,"exact root output location");
 need(info.size===p.bytes&&info.sha256===p.sha256&&info.mode===p.mode&&p.mode===384&&info.metadata.mode===384&&info.metadata.link_count===1&&info.metadata.uid===1000&&info.metadata.gid===1000,"positive single-link private root output");
 const vs=info.version.split(":");need(vs.length===5&&vs.every(x=>/^\d+$/.test(x))&&int(vs[2])===BigInt(p.bytes),"full independent root version");
 for(const x of vs)need(int(x)<(1n<<64n),"root version uint64");
 if(role!=="current_census"){need(files[p.path]&&files[p.path].size===p.bytes&&files[p.path].sha256===p.sha256&&files[p.path].version===info.version,"full root text and independent version");}
}
const bodies={};for(const [role,p]of Object.entries(rootPins))if(role!=="current_census")bodies[role]=files[p.path].text;
const report=parse(bodies.report);eq(report,emitted.result,"complete physical report equals original emitted result");
need(bodies.controller===I.controller_text,"complete physical execution controller byte equal");
const transport=parse(bodies.transport_index);need(transport.schema==="heptatorch.readonly-exact-metadata-transport.v1"&&transport.files.length===1&&transport.all_roundtrips===true,"one exact complete transport");
const t=transport.files[0];need(t.label==="current-target-census"&&t.source_path===rootPins.current_census.path&&t.raw_bytes===rootPins.current_census.bytes&&t.raw_sha256===rootPins.current_census.sha256&&t.compression==="zlib"&&t.whole_roundtrip&&t.parts.length===23,"original full census transport");
let carrier="";for(let k=0;k<t.parts.length;k++){const p=t.parts[k],r=files[p.path];need(p.ordinal===k&&p.offset===carrier.length&&p.path===out+"/current-target-census-part-"+String(k).padStart(4,"0")+".b64"&&p.mode===384&&r&&r.size===p.bytes&&r.sha256===p.sha256&&p.bytes===(k===22?9544:60000),"all exact ordered transport parts");carrier+=r.text;}
need(carrier===I.current_carrier_text&&carrier.length===t.base64_bytes&&U.pin(carrier).sha256===t.base64_sha256,"all parts equal durable whole carrier");
const compressed=C.base64(carrier);need(compressed.length===t.compressed.bytes&&hashBytes(compressed)===t.compressed.sha256&&t.compressed.path===out+"/current-target-census.zlib"&&t.compressed.mode===384,"whole compressed bytes");
const decoded=C.inflateZlib(compressed,t.raw_bytes),afterText=C.ascii(decoded.bytes);pinned(afterText,{bytes:t.raw_bytes,sha256:t.raw_sha256},"complete restored census body");
need(transport.raw_total_bytes===t.raw_bytes&&transport.compressed_total_bytes===compressed.length,"whole transport totals");
const priorCompressed=C.base64(I.before_carrier_text);
pinned(I.before_carrier_text,bm.current_census.carrier_actual,"actual whole prior compressed carrier");
const priorDecoded=C.inflateZlib(priorCompressed,11283561),beforeText=C.ascii(priorDecoded.bytes);
pinned(beforeText,bm.current_census,"complete original192d6 census");
const A=parse(afterText),B=parse(beforeText),before=B.current,after=A.current;
eq(A.target_before,B.target_before,"same original target before");eq(A.target_after,B.target_after,"original target root unchanged");eq(B.target_before,B.target_after,"prior root stable");
eq(A.target_before,A.target_after,"same root inode/mode/size/nanoseconds");
eq(after.parent_signature,before.parent_signature,"installed parent unchanged");
need(A.schema==="scope-overlap167.restored-current-census.v1"&&A.original_census_job===CFG.census_job&&A.original_census_sha256===U.pin(beforeText).sha256&&A.two_complete_censuses_identical&&A.all_previous_file_identities_retained&&A.no_directory_inode_or_mode_replaced&&!A.historical_snapshots_maps_or_RECORD_modified,"complete after-census provenance");
need(B.schema==="scope-overlap167.installed-mirror-current-census.v1"&&B.no_target_mutation&&B.two_complete_censuses_identical&&B.original_failed_job===CFG.original_failed_job,"original before-census provenance");
pinned(I.anchor_text,{bytes:2227036,sha256:"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0",git_blob_sha1:"6f9073c409a3d7abcbe2475635a7c4f4254ef1f9"},"whole official wheel anchor");
const anchor=parse(I.anchor_text);
need(anchor.schema==="heptatorch.pinned-pytorch-wheel-members.v1"&&anchor.member_count===13337&&keys(anchor.members).length===13337&&anchor.file_count===12568&&anchor.directory_count===769&&anchor.wheel.bytes===209530490&&anchor.wheel.sha256==="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3","independent complete official wheel source");
const recordName=anchor.captured_core_members["original-wheel-RECORD"];need(recordName==="torch-2.15.0+cpu.dist-info/RECORD","only declared historical RECORD exclusion");
const expected={},dirs=new Set(["pytorch-reference-installed"]);
for(const [name,x]of Object.entries(anchor.members)){if(x.kind!=="file"||name===recordName)continue;normal(name);const n="pytorch-reference-installed/"+name;expected[n]={bytes:x.bytes,sha256:x.sha256,mode:x.mode&~18};const parts=n.split("/");for(let j=1;j<parts.length;j++)dirs.add(parts.slice(0,j).join("/"));}
eq(keys(before.files),keys(expected),"complete before12567 official files");eq(keys(after.files),keys(expected),"complete after12567 official files");
eq(keys(before.directories),[...dirs].sort(),"complete before770 directories");eq(keys(after.directories),[...dirs].sort(),"complete after770 directories");
need(keys(expected).length===12567&&dirs.size===770,"fixed whole census denominators");
eq(before.extra_entries,[],"prior extras absent");eq(after.extra_entries,[],"no introduced extras");
need(before.extra_payload_or_subtrees_read===false&&after.extra_payload_or_subtrees_read===false,"undeclared subtrees not read");
const missing={},kept=[];let total=0,missingBytes=0,retainedBytes=0;
for(const n of keys(expected)){const old=before.files[n],now=after.files[n],want=expected[n];normal(n);total+=want.bytes;eq(old.expected,want,"original official payload "+n);eq(now.expected,want,"restored official payload "+n);
 need(now.status==="matching"&&now.reason===null&&now.whole_payload_read===true&&now.archive_owner_matches===true,"whole matching restored payload");
 fact(now.actual,"regular");need(now.actual.links===1,"single-link installed regular file");for(const k of keys(want))eq(now.actual[k],want[k],"all restored bytes/hash/mode");
 if(old.status==="missing"){need(old.reason==="absent"&&old.actual===null&&old.whole_payload_read===false,"literal original missing file");eq(keys(old),["actual","expected","reason","status","whole_payload_read"],"exact old missing schema");missing[n]=old;missingBytes+=want.bytes;}
 else{need(old.status==="matching"&&old.reason===null&&old.whole_payload_read&&old.archive_owner_matches,"retained original state");eq(now,old,"every retained complete file fact including inode/nanoseconds");kept.push(n);retainedBytes+=want.bytes;}
}
need(total===751277549&&missingBytes===667696580&&retainedBytes===83580969&&keys(missing).length===179&&kept.length===12388,"independent all-payload totals");
const changed=[...new Set(keys(missing).map(n=>n.slice(0,n.lastIndexOf("/"))))].sort();need(changed.length===21,"actual direct insertion parent set");
eq(A.changed_directory_entries,changed,"exact changed directory declaration");eq(report.directory_entry_changes,changed,"same report directory set");
for(const n of keys(before.directories)){const old=before.directories[n],now=after.directories[n];fact(old.actual,"directory");fact(now.actual,"directory");
 need(old.status==="matching"&&now.status==="matching"&&old.reason===null&&now.reason===null,"original matching directory");eq(old.expected,now.expected,"retained expected directory metadata");
 for(const k of ["mode","uid","gid"])eq(now.actual[k],now.expected[k],"complete directory expected "+k);
 if(!changed.includes(n))eq(now,old,"all untouched directory fields unchanged");else{for(const k of ["kind","mode","uid","gid","links"])eq(now.actual[k],old.actual[k],"insertion parent identity "+k);eq(now.actual.signature.slice(0,4),old.actual.signature.slice(0,4),"insertion parent stable inode/mode/links");}
}
function counts(c){const states=["matching","missing","mismatch","blocked"],out={files:{},directories:{},extra_entries:c.extra_entries.length,whole_payload_files:0,whole_payload_bytes:0};for(const domain of ["files","directories"])for(const state of states)out[domain][state]=Object.values(c[domain]).filter(x=>x.status===state).length;for(const x of Object.values(c.files))if(x.whole_payload_read){out.whole_payload_files++;out.whole_payload_bytes+=x.actual.bytes;}return out;}
eq(counts(before),before.counts,"complete before counts recomputed");eq(counts(after),after.counts,"complete after counts recomputed");eq(after.counts,report.counts,"report complete census counts");
const plan=parse(bodies.plan),staged=parse(bodies.stage_index),receipts=parse(bodies.publication_receipts);
need(plan.schema==="scope-overlap167.existing-root-missing-only-plan.v1"&&plan.census_job===CFG.census_job&&plan.census_sha256===U.pin(beforeText).sha256&&plan.original_failed_job===CFG.original_failed_job&&plan.matching_files_preserved===12388&&plan.existing_directories_preserved===770&&plan.new_directories===0&&plan.missing_files===179&&plan.missing_bytes===667696580&&plan.no_overwrite&&plan.no_target_directory_replacement,"exact missing-only plan");
need(plan.minimum_free_bytes===801914308&&int(plan.observed_free_bytes)>=801914308n,"bounded complete staging capacity");eq(plan.target_before,B.target_before,"plan original root");
eq(keys(staged),keys(missing),"only actual missing members staged");need(plan.files.length===179&&receipts.length===179,"179 whole plan and publication rows");
const publicationPaths=new Set();let individualBytes=0;const publishedInodes=new Set();
for(let k=0;k<179;k++){const n=keys(missing)[k],want=expected[n],item=staged[n],pair=receipts[k],record=pair.record,destination=base+"/"+n;
 eq(plan.files[k],{name:n,destination,bytes:want.bytes,sha256:want.sha256,mode:want.mode,uid:1000,gid:1000,before_status:"missing"},"exact sorted planned payload");
 need(item.path===out+"/missing-stage/"+String(k).padStart(4,"0")+".payload"&&item.sha256===want.sha256,"one separate stage path");
 fact(item.actual,"regular");need(item.actual.links===1&&item.actual.bytes===want.bytes&&item.actual.mode===want.mode,"complete stage payload identity");
 eq(record,{ordinal:k,name:n,destination,expected:want,stage_before:item.actual,published_actual:record.published_actual,atomic_no_replace:true,intent:record.intent},"whole publication schema");
 fact(record.published_actual,"regular");need(record.published_actual.links===1,"published single link");
 eq(record.published_actual.signature.slice(0,6),item.actual.signature.slice(0,6),"same staged inode through no-replace rename");
 for(const f of ["kind","mode","uid","gid","links","bytes"])eq(record.published_actual[f],item.actual[f],"all non-ctime stage metadata");
 need(int(record.published_actual.signature[6])>=int(item.actual.signature[6]),"rename ctime monotonic");
 const inode=record.published_actual.signature.slice(0,2).join(":");need(!publishedInodes.has(inode),"each staged inode published once");publishedInodes.add(inode);
 const afterFact={...after.files[n].actual};delete afterFact.sha256;eq(afterFact,record.published_actual,"whole post-census identity equals publication receipt");
 const intent={ordinal:k,name:n,destination,stage:item,expected:want,before_status:"missing",operation:"renameat2_RENAME_NOREPLACE"};
 for(const [kind,p,body]of [["intent",record.intent,intent],["receipt",pair.receipt,record]]){const path=out+"/publication-"+kind+"-"+String(k).padStart(4,"0")+".json";need(p.path===path&&p.mode===384&&files[path],"all exact individual artifact paths");
  const text=files[path].text;need(text===encoded(body),"full individual "+kind+" equals independently reconstructed canonical original");
  need(files[path].size===p.bytes&&files[path].sha256===p.sha256,"individual bytes match aggregate original pin");publicationPaths.add(path);individualBytes+=p.bytes;}
}
need(publicationPaths.size===358&&individualBytes===412178,"all358 full original intent and receipt bodies");
const directReadPaths=keys(files);need(directReadPaths.length===10+23+358,"all and only expected successful physical text reads");
for(const p of directReadPaths)need(Object.values(rootPins).some(x=>x.path===p)||t.parts.some(x=>x.path===p)||publicationPaths.has(p),"no hidden extra read population");
const archive=parse(bodies.archive_identities),validation=parse(bodies.archive_validation);
eq(archive.before,archive.after,"whole original archives unchanged");need(archive.whole_bytes_unchanged&&archive.original_link_counts_preserved,"original archive custody flags");
eq(archive.before,parse(bm.physical_texts.archive_identities.text).after,"same current192d6 original archive physical identities");
eq(keys(archive.before),keys(CFG.multilink_full_inputs),"two exact historical archives");
for(const [path,row]of Object.entries(archive.before)){const p=CFG.multilink_full_inputs[path];fact(row.actual,"regular");need(row.path===path&&row.read_only&&row.bytes===p.size&&row.sha256===p.sha256&&row.version===p.version&&row.version===version(row.actual.signature)&&row.actual.mode===p.mode&&row.actual.links===p.metadata.link_count&&row.actual.uid===p.metadata.uid&&row.actual.gid===p.metadata.gid,"exact complete multi-link archive pin");}
eq(Object.values(archive.before).map(x=>x.actual.links).sort(),[2,4],"tar2links wheel4links unmodified");
eq(validation,{members:13337,regular_payloads:12567,directories:770,payload_bytes:751277549,archive_sha256:CFG.archive_current.sha256,archive_version:CFG.archive_current.version},"all original archive members were fully validated by actual controller");
const failure=parse(bodies.failed_reference_census),oldFailure=parse(bm.physical_texts.failed_reference_census.text).current;
eq(failure.before,failure.after,"all original90 failure artifacts before/after equal");eq(failure.before,oldFailure,"same full original192d6 failure baseline");
need(failure.schema==="scope-overlap167.restoration-original-failed-reference-custody.v1"&&failure.whole_files_unchanged&&failure.no_writes,"whole failure preservation");
const fc=failure.after;need(fc.path===CFG.failed_output&&fc.files_count===90&&fc.directories_count===4&&fc.payload_bytes===67681068&&fc.source_failed_job===CFG.original_failed_job&&fc.no_writes,"original failure exact scope");
eq(keys(fc.files),keys(CFG.failed_output_expected_payloads),"exact90 original failed path set");
let failedBytes=0;
for(const [n,r]of Object.entries(fc.files)){normal(n);const p=CFG.failed_output_expected_payloads[n];need(r.whole_payload_read&&r.bytes===p.bytes&&r.sha256===p.sha256,"whole original failed file pin");fact(r.actual,"regular");need(r.actual.links===1&&r.actual.bytes===p.bytes,"whole original failed physical identity");
 const mode=n.startsWith("source-inputs/")?256:384;need(r.actual.mode===mode,"original failure snapshot0400 versus record0600");failedBytes+=r.bytes;}
need(failedBytes===67681068&&keys(fc.directories).length===4,"complete failure census total");
for(const x of Object.values(fc.directories))fact(x,"directory");
const inv=parse(bodies.input_inventory),oldInv=parse(bm.physical_texts.input_inventory.text);
eq(keys(inv),keys(CFG.fixed_inputs),"complete24 original input union");need(keys(inv).length===24&&keys(oldInv).length===16&&keys(CFG.census_inputs).length===8,"16original plus8actual inputs");
for(const [path,p]of Object.entries(CFG.fixed_inputs)){const r=inv[path];need(r.bytes===p.bytes&&r.sha256===p.sha256&&r.mode===p.mode,"complete fixed input bytes/mode");sig(r.signature,"regular",r.bytes,r.mode,1);if(path in oldInv)eq(r,oldInv[path],"every original16 full identity retained");else{const old=bm.physical_independent_infos[path];need(old&&version(r.signature)===old.version&&r.bytes===old.size&&r.sha256===old.sha256&&r.mode===old.mode,"all8 actual192d6 input identities unchanged");need(version(r.signature)===CFG.census_versions[path],"execution-bound census version");}}
eq(inv[CFG.strict_lock].signature,["66306","91421982","33152","1","0","1796893958105918914","1796893958105918914"],"same entire strict lock inode/nanoseconds");
eq(report.execution_entry.actual_orig_argv,[q.executable,...q.args],"actual real execution argv");
const entry=report.execution_entry;need(entry.schema==="heptatorch.real-file-execution-entry.v1"&&entry.additional_entry_files===1&&entry.original_fixed_inputs===24&&entry.separate_from_original_fixed_input_union&&!(entry.source.path in inv),"separate source entry outside original24 input union");
need(entry.source.path===q.args[3]&&entry.source.bytes===controllerPin.bytes&&entry.source.sha256===controllerPin.sha256&&entry.source.mode===384&&entry.source.uid===1000&&entry.source.gid===1000,"whole real execution source");
sig(entry.source.signature,"regular",entry.source.bytes,entry.source.mode,1);
need(q.args.length===6&&q.args[0]==="-I"&&q.args[1]==="-S"&&q.args[2]==="-B"&&q.args[4]===controllerPin.sha256&&q.args[5]===String(controllerPin.bytes),"no substituted argv metadata");
for(const k of ["complete_previous_file_identities_retained","complete_directory_inode_mode_owner_link_identities_retained","two_complete_post_restoration_censuses_identical","complete_original_archive_verified","original_archive_link_counts_preserved","original_strict_lock_unchanged","all_fixed_original_inputs_unchanged","target_modified","target_restored"])need(report[k]===true,"actual report positive "+k);
for(const k of ["target_root_replaced","existing_files_overwritten","failed_reference_modified","historical_snapshots_maps_or_RECORD_modified","reference_observations_executed","source_gate_reexecuted","Torch_executed","native_executed","original_HIA_SOURCE_or_cold_reexecuted"])need(report[k]===false,"preserved operation scope "+k);
eq(report.target_before,B.target_before,"whole report root before");eq(report.target_after,A.target_after,"whole report root after");
need(report.schema==="scope-overlap167.existing-root-missing-only-restoration.v1"&&report.status==="PASS_EXACT_CURRENT192D6_MISSING_FILES_RESTORED"&&report.original_census_job===CFG.census_job&&report.original_failed_job===CFG.original_failed_job&&report.fixed_inputs===24&&report.base_original_inputs===16&&report.actual_census_inputs===8&&report.expected_files===12567&&report.expected_directories===770&&report.expected_immutable_bytes===total&&report.previous_matching_files===kept.length&&report.restored_missing_files===179&&report.restored_missing_bytes===missingBytes&&report.created_target_directories===0&&report.failed_reference_files===90&&report.failed_reference_bytes===failedBytes&&report.transport_parts===23,"all original result counters");
need(I.unreturned_pre_reset_read_batch_status==="UNKNOWN_NO_ORIGINAL_SDK_AVAILABLE","honest unreturned read-only reset boundary");
return {schema:"scope19f9f.complete-restoration-physical-verification.v1",status:"PASS_ALL_ORIGINAL_RESTORATION_PHYSICAL_BYTES_AND_LOSSLESS_METADATA",job_id:H.job_id,original_H:hp,request_canonical_sha256:U.sha256(U.utf8(U.canon(q))),request_fingerprint_exact:String(int(L.job.request_fingerprint)),stdout_bytes:cursors.stdout,stderr_bytes:cursors.stderr,root_outputs:11,independent_root_infos:11,root_bodies_complete:11,complete_actual_SDK_batches:I.root_batch_texts.length+I.publication_batch_texts.length,complete_actual_SDKs:SDKs,binary_pages:binaryPages,multi_file_entries:multiFiles,preserved_original_read_errors:errors.length,transport_parts:23,transport_compressed_bytes:compressed.length,transport_adler32:decoded.adler32,transport_blocks:decoded.blocks,current_census:U.pin(afterText),original192d6_census:U.pin(beforeText),whole_official_anchor:U.pin(I.anchor_text),original_retained_files:kept.length,original_retained_bytes:retainedBytes,restored_missing_files:179,restored_missing_bytes:missingBytes,whole_installed_files:12567,whole_installed_bytes:total,original_directories:770,permitted_entry_change_parents:changed,all_individual_intents:179,all_individual_receipts:179,individual_publication_bytes:individualBytes,all358_individual_texts_reconstructed_exactly:true,whole_staged_and_published_inodes:publishedInodes.size,whole_failure_files:90,whole_failure_bytes:failedBytes,original_fixed_inputs:24,separate_real_execution_entry_files:1,whole_regular_directory_facts: facts,lossless_uint64_signatures_checked:signatures,original_archive_links:[4,2],old18f4b_and19e6f_history_unknown_and_future_fenced:true,unreturned_read_only_batch_status:I.unreturned_pre_reset_read_batch_status,new_H_or_restoration_replayed:false,new_Torch_or_native_executed:false,qualification_transferred:false};
})