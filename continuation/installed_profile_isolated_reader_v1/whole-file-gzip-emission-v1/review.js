(async function(IO,H){const C={"prefix":"continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/","derivation":{"path":"continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/complete-derivation.json","blob_sha":"9d7a4a666db6d6466b38087aba36680b81c022af","bytes":224810,"sha256":"b1cd4a23ec1fdcf42e31bd90be6115ffe28e51803ffe265302dbf5c3fe8742f2"},"compact":{"path":"continuation/actual_collector_terminal_recovery_v1/actual-isolated-profile-emitter-failure-v1/actual-emission-budget-observation.json","blob_sha":"3c64d9850b85800e7e8f389f23904de42409b6b0","bytes":35581,"sha256":"e0d6cfea0095cbbead4ee6f9113e66a64030099ca737ca098b2c4c2ad5dfb75d"},"terminal_manifest":{"path":"continuation/actual_collector_terminal_recovery_v1/activation-v1045/9b576fb707955371b647234eee2fdd2e8955f951/159956958235/complete-terminal.txt.complete-manifest.json","blob_sha":"38da446c38d0a0d1f3d287a50e49f68bcc5b6f95","bytes":3132,"sha256":"0ed00c308e8bfe8487af806d1bdb025ffa37c0b5748ac9bf1e623cc9556d3b34"},"strict_codec":{"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"},"readme":{"path":"continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/README.md","blob_sha":"682314c082d9d89f4a902ec974642b2f12b5008f","bytes":8606,"sha256":"59980610ec874e9ee7e2a52074dc251097b5ec928339bdaab78507f0c3e463db"}};return (async function review(IO,H,C){
 const checks=[],files=new Map(),cache=new Map();
 function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
 function id3(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
 function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 async function read(p){if(cache.has(p.path)){need(eq(id3(p),id3(files.get(p.path))),"same fixed path "+p.path);return cache.get(p.path);}const raw=await IO.read(p);need(typeof raw==="string"&&eq(H.identity(raw),id3(p)),"whole three identities "+p.path);files.set(p.path,p);cache.set(p.path,raw);return raw;}
 function defs(raw){const ms=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)],out={};for(let i=0;i<ms.length;i++){let end=i+1<ms.length?ms[i+1].index:raw.indexOf("\nif __name__",ms[i].index);if(end<0)end=raw.length;out[ms[i][1]]=raw.slice(ms[i].index,end).replace(/\n+$/,"\n");}return out;}
 function route(before,after,rs,name){let x=before;for(const r of rs){need(r.before!==r.after&&x.split(r.before).length===2,"unique forward "+name+":"+r.label);x=x.replace(r.before,r.after);}need(x===after,"full forward "+name);for(const r of [...rs].reverse()){need(x.split(r.after).length===2,"unique inverse "+name+":"+r.label);x=x.replace(r.after,r.before);}need(x===before,"full inverse "+name);}
 const D=JSON.parse(await read(C.derivation));
 need(D.schema==="heptatorch.installed-profile.whole-file-gzip-emission.complete-derivation.v1","fixed derivation schema");
 for(const r of D.program_routes)route(await read(r.before),await read(r.after),r.literals,r.name);
 need(eq(D.program_routes.map(r=>r.literals.length),[4,1,5]),"four workflow one preflight five decoder literals");
 const w0raw=await read(D.original.input),wraw=await read(D.after.input),w0=JSON.parse(w0raw),W=JSON.parse(wraw);
 need(JSON.stringify(w0,null,2)+"\n"===w0raw&&JSON.stringify(W,null,2)+"\n"===wraw,"whole JSON serialization");
 need(D.input_fields.length===8&&new Set(D.input_fields.map(x=>x.key)).size===8,"eight complete changed input fields");
 let w=JSON.parse(w0raw);for(const r of D.input_fields){need(eq(w[r.key],r.before),"whole input before "+r.key);w[r.key]=r.after;}
 need(JSON.stringify(w,null,2)+"\n"===wraw,"whole input forward");
 for(const r of [...D.input_fields].reverse()){need(eq(w[r.key],r.after),"whole input after "+r.key);w[r.key]=r.before;}
 need(JSON.stringify(w,null,2)+"\n"===w0raw,"whole input inverse");
 const b=defs(await read(D.original.workflow)),a=defs(await read(D.after.workflow));
 need(Object.keys(b).length===16&&Object.keys(a).length===17,"original16 plus encoding helper");
 const kept=[];for(const [name,body]of Object.entries(b)){if(name==="emit_priority")continue;need(a[name]===body,"entire original function "+name);kept.push({name,identity:H.identity(body)});}
 need(kept.length===15&&D.preserved_workflow_functions.length===15,"all15 complete definitions retained");
 for(const row of D.preserved_workflow_functions)need(eq(H.identity(b[row.name]),row.before)&&eq(H.identity(a[row.name]),row.after),"whole declared preservation "+row.name);
 const oldPF=await read(D.original.preflight),newPF=await read(D.after.preflight);
 need(eq(defs(oldPF),defs(newPF)),"all original preflight functions unchanged");
 for(const field of ["emission_roles","priority_roles","required_complete_reader_roles","profile","job","source_runtime","workloads","qualification","actual_environment","phase_seconds","workflow_seconds","workflow_step_minutes","job_minutes","deadline_scope","retained_commit","retained_tree","retained_files"])need(eq(W[field],w0[field]),"whole original field "+field);
 need(W.emission_roles.length===188&&W.emission_role_count===188&&new Set(W.emission_roles.map(x=>x.role)).size===188,"all188 logical roles");
 need(W.required_complete_reader_roles.length===49&&W.console_bytes===2097152&&w0.console_bytes===2097152,"all49 required and same single2MiB");
 const fm=new Map(W.files.map(p=>[p.path,p]));
 need(W.files.length===164&&W.file_count===164&&W.python_count===89&&W.full_file_bytes===25629863,"164/89/25629863 descriptor census");
 need(W.files.map(p=>p.path).join("\n")===[...fm.keys()].sort().join("\n"),"unique sorted runtime");
 need(W.files.reduce((n,p)=>n+p.bytes,0)===W.full_file_bytes&&W.files.filter(p=>p.path.endsWith(".py")).length===89,"runtime descriptor sums");
 for(const p of w0.files)need(eq(fm.get(p.path),p),"original161 descriptor "+p.path);
 const added=W.files.filter(p=>!w0.files.some(q=>q.path===p.path));need(added.length===3&&eq(added,D.successor_dependency_descriptors.added),"exact added runtime");
 for(const p of added)await read(p);
 for(const [role,p]of Object.entries(W.programs))need(eq(fm.get(p.path),p),"execution role fixed "+role);
 for(const [role,p]of Object.entries(W.inputs))need(eq(fm.get(p.path),p),"input role fixed "+role);
 for(const [role,p]of Object.entries(w0.programs))if(!["workflow","preflight"].includes(role))need(eq(W.programs[role],p),"other original program "+role);
 const helper=a.whole_file_packets;
 for(const s of ["type(raw) is bytes and len(raw) <= E.LIMIT","need(observed == identity","gzip.compress(raw, compresslevel=9, mtime=0)","gzip.decompress(compressed) == raw","identity=identity","encoded_identity=compressed_identity","compression_level=9, gzip_mtime=0","if len(compressed) <= E.LIMIT:","if len(candidate) < len(original):","return original"])need(helper.includes(s),"whole encoding gate "+s);
 for(const s of ['raw,fact=E.read_complete(path)','complete=whole_file_packets(E,role,raw,fact["identity"])','used=sum(len(row["index"]) for row in entries)','assert used<=E.LIMIT','if used+extra<=E.LIMIT:','assert actual<=E.LIMIT','assert output.write(row["selected"])==len(row["selected"])','assert actual==used'])need(a.emit_priority.includes(s),"old physical/budget invariant "+s);
 need(a.emit_workflow===b.emit_workflow&&a.emit_workflow.includes('need(missing == [], "successful workflow must emit every required whole reader proof and common body")'),"whole49-required success gate unchanged");
 const E=await read(D.original.original_emitter);await read(D.original.reader_retention);
 need(E.includes("LIMIT=2*1024*1024")&&E.includes("blocks=[] if before.st_size<=LIMIT else None")&&E.includes("git.update(block)")&&E.includes("sha.update(block)"),"original whole streamed physical/hash/buffer gate");
 need(eq(W.programs.reader_retention,D.original.reader_retention),"complete original five-reader retention binding");
 const gzipRaw=await read(D.after.gzip_reader),newDRaw=await read(D.after.console_decoder),oldDRaw=await read(D.original.console_decoder);
 need(eq(W.post_capture_consumers.gzip_reader,w0.post_capture_consumers.gzip_reader)&&eq(W.post_capture_consumers.console_decoder,D.after.console_decoder),"post-capture exact readers");
 need(gzipRaw.includes("whole uncompressed profile Git/length/SHA256 identity")&&gzipRaw.includes("entire expanded gzip CRC32"),"full independent gzip/CRC/original identity");
 for(const s of ['compressedHeader(head,size);','head.encoding==="gzip"','pin.bytes<=(2<<20)','head.parts===Math.max(1,Math.ceil(size/24576))','encoded.blob_sha===head.encoded_identity.blob_sha','encoded.bytes===head.encoded_identity.bytes','encoded.sha256===head.encoded_identity.sha256','G.decodeGzip(wire,head.identity)','original.blob_sha===head.identity.blob_sha','original.bytes===head.identity.bytes','original.sha256===head.identity.sha256'])need(newDRaw.includes(s),"complete decoder original/encoded gate "+s);
 const t=D.workflow_template,oldY=await read(t.before),newY=await read(t.after);
 route(oldY,newY,t.literal_routes,"inactive complete YAML");
 need(t.after.path.startsWith(C.prefix)&&!t.after.path.startsWith(".github/"),"no active workflow publication");
 const caps=x=>[...x.matchAll(/^\s+timeout-minutes:\s*(\d+)/gm)].map(m=>+m[1]);
 need(eq(caps(oldY),[150,10,10,1,5,112,5,5])&&eq(caps(newY),caps(oldY)),"original seven step caps148/job150");
 need(newY.split(D.after.input.sha256).length===4,"three complete new input SHA invocations");
 const lines=newY.split("\n"),starts=lines.map((x,i)=>x.trim()==="sparse-checkout: |"?i:-1).filter(i=>i>=0);
 need(starts.length===2,"two unchanged physical checkout domains");
 const groups=starts.map(i=>{const out=[];for(let n=i+1;n<lines.length&&lines[n].startsWith("            ");n++)out.push(lines[n].trim());return out;});
 need(eq(groups[0],t.current_checkout_paths)&&groups[0].length===167,"all167 current checkout paths");
 need(eq(groups[1],t.retained_checkout_paths)&&groups[1].length===68&&W.retained_files.length===68,"all68 retained paths");
 for(const p of W.files)need(groups[0].includes(p.path),"every runtime path checked out "+p.path);
 need(groups[0].includes(D.after.input.path),"actual successor W checked out");
 const start=newY.indexOf('          """Compile every complete fixed Python input'),end=newY.indexOf("\n          PROFILE_PREFLIGHT");
 need(start>=0&&end>start,"full inline preflight bounds");
 const inline=newY.slice(start,end).split("\n").map(x=>x.slice(10)).join("\n")+"\n";
 need(inline===newPF,"whole inline preflight equals fixed new file");
 const label="      - name: Retain all complete source product process and failure files";
 need(oldY.slice(oldY.indexOf(label))===newY.slice(newY.indexOf(label)),"whole always artifact block unchanged");
 need(newY.includes("timeout --signal=TERM --kill-after=30s 270s")&&newY.includes('2> "$OPERATOR_PROFILE_SCOPE/emitter.stderr"'),"original emitter270+30 and complete stderr retention");
 const M=JSON.parse(await read(C.terminal_manifest));let terminal="",offset=0;
 need(M.parts.length===6,"six existing original terminal parts");
 for(const [i,p]of M.parts.entries()){need(p.ordinal===i&&p.byte_offset===offset,"complete original terminal part "+i);terminal+=await read(p.pin);offset+=p.pin.bytes;}
 need(eq(H.identity(terminal),M.whole_identity),"complete actual terminal original");
 const G=Function("return "+gzipRaw)()(H),oldD=Function(oldDRaw+";return decoderFactory")()(H),newD=Function(newDRaw+";return decoderFactory")()(H,G);
 const actual=oldD.decode(terminal,"OWNED_LEAF"),decoded=newD.decode(terminal,"OWNED_LEAF");
 need(eq(actual,decoded),"whole actual old decoder output unchanged");
 need(decoded.rows.length===96&&decoded.binary.length===1&&decoded.indexes.length===40&&decoded.missing.length===51,"actual96/1/40/51 complete decode");
 const compact=JSON.parse(await read(C.compact)),observed=new Map([...decoded.rows,...decoded.binary].map(x=>[x.role,{mode:"complete",identity:x.identity}]));
 for(const x of decoded.indexes)observed.set(x.role,{mode:"index-only",identity:x.fact.identity});
 const required=[];for(const role of W.required_complete_reader_roles){const row=observed.get(role),prior=compact.required_gate.all_required_roles.find(x=>x.role===role);need(row&&prior&&row.mode===prior.mode&&eq(row.identity,prior.original_identity),"original required role full identity "+role);required.push({role,mode:row.mode,original_identity:row.identity});}
 const lower=required.reduce((n,x)=>n+4*Math.ceil(x.original_identity.bytes/3),0);
 need(lower===2432124&&lower>2097152&&required.filter(x=>x.mode==="complete").length===42,"actual49 base64 lower bound42/7");
 need(compact.budget.required_COMPLETE_PART_bytes===2464500&&compact.budget.priority_only_fix_possible===false,"original exact complete framing lower bound");
 const codec=Function((await read(C.strict_codec))+";return createStoppedDiagnosticSourceDecoder")()(H);let unsafe=0;
 for(const l of terminal.split("\n")){const line=l.replace(/\x1b\[[0-9;]*m/g,"").replace(/^\ufeff?\d{4}-\d\d-\d\dT\S+Z /,"");if(line.startsWith("OWNED_LEAF-INDEX_ONLY ")||line.startsWith("OWNED_LEAF-MISSING "))unsafe+=codec.parseBody(line.slice(line.indexOf(" ")+1)).unsafe_integer_lexemes.length;}
 need(unsafe===80,"strict80 unsafe index integer lexemes");
 const expansion=JSON.parse(await read(D.observations.separate_existing_common_expansion.observation));
 need(eq(expansion.original_identity,D.observations.separate_existing_common_expansion.verified_original)&&expansion.original_raw_not_reserialized===true&&expansion.seven_index_only_reports_not_reconstructed===true,"separate pinned common-body observation only");
 await read(C.readme);
 const whole=[...files.values()];
 return{schema:"heptatorch.installed-profile.whole-file-gzip-emission.review.v1",status:"PASS_COMPLETE_STATIC_ENCODING_DERIVATION_AND_ACTUAL_LEGACY_DECODE",
 execution:D.after,derivation:C.derivation,preserved_functions:kept,
 runtime:{old161_descriptors_preserved:true,files:164,python:89,bytes:25629863,all164_bodies_not_claimed_reread:true},
 roles:{total:188,required:49,priorities_unchanged:true,all_required_actual_originals:required},
 original_budget:{shared:2097152,required_base64:lower,required_complete_packets:2464500,reordering_alone_insufficient:true},
 actual_legacy_decode:{terminal:M.whole_identity,whole_UTF8:96,whole_binary:1,index_only:40,missing:51,entire_original_decoder_equal:true,unsafe_index_integer_lexemes:unsafe},
 separate_common_observation:D.observations.separate_existing_common_expansion,
 unchanged:{full_emit_workflow_success_gate:true,process_failure_and_retention_functions:true,all14_original_source_build_limits:true,original21_SOURCE_and3_smokes:true,step_minutes:[10,10,1,5,112,5,5],job_minutes:150},
 limitations:{CPython_compile_not_run:true,CPython_gzip_not_run:true,all49_new_compressed_fit_pending:true,seven_index_only_bodies_not_reconstructed:true,new_gzip_actual_decoder_branch_pending:true,large_common_body_not_expanded_by_this_review:true,no_new_numeric_population:true,no_native:true,no_log_or_artifact_GET:true,no_ref_writes:true,inactive_workflow_template_only:true,qualification_transferred:false},
 checks:checks.length,check_labels:checks,whole_files:whole,whole_file_count:whole.length,whole_file_bytes:whole.reduce((n,p)=>n+p.bytes,0)};
})(IO,H,C);})
