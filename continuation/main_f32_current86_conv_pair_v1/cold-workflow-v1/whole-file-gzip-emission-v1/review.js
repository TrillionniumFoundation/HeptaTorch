return async function reviewCompleteGzipSource(IO,H,C){
 const checks=[],files=[],body=new Map();
 function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
 function id(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
 function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 async function read(p){if(body.has(p.path)){need(eq(id(files.find(x=>x.path===p.path)),id(p)),"same complete descriptor "+p.path);return body.get(p.path);}const raw=await IO.read(p);need(typeof raw==="string"&&eq(H.identity(raw),id(p)),"complete three identities "+p.path);files.push(p);body.set(p.path,raw);return raw;}
 function defs(raw){const ms=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)],out={};for(let i=0;i<ms.length;i++){const end=i+1<ms.length?ms[i+1].index:raw.indexOf("\nif __name__",ms[i].index);need(!Object.prototype.hasOwnProperty.call(out,ms[i][1]),"unique Python whole definition "+ms[i][1]);out[ms[i][1]]=raw.slice(ms[i].index,end<0?raw.length:end).trimEnd()+"\n";}return out;}
 const D=JSON.parse(await read(C.derivation)),S=D.source_files;
 need(D.status==="INACTIVE_SOURCE_COMPONENT_ACTUAL_EMISSION_PENDING","explicit source-only component");
 const values={};for(const [name,pin]of Object.entries(S))values[name]=await read(pin);
 const before=values.original,after=values.after,donor=values.donor_workflow;
 const b=defs(before),a=defs(after),d=defs(donor);
 const originalNames=["packet","read_complete","emit_complete_or_index","save","controls","stopped_comparison","main"];
 need(eq(Object.keys(b),originalNames),"complete seven original Python definitions");
 need(eq(Object.keys(a),["packet","read_complete","need","whole_file_packets","emit_complete_or_index","save","controls","stopped_comparison","main"]),"exact two added definitions");
 for(const name of originalNames.filter(n=>n!=="emit_complete_or_index"))need(a[name]===b[name],"entire unchanged original definition "+name);
 need(a.need===d.need&&d.need==='def need(ok, message):\n    if not ok:\n        raise ValueError(message)\n',"original complete explicit failure helper");
 const helper=d.whole_file_packets.replace("def whole_file_packets(E, role, raw, identity):","def whole_file_packets(role, raw, identity):").replaceAll("E.LIMIT","LIMIT").replaceAll("E.packet(","packet(");
 need(a.whole_file_packets===helper,"whole donor helper exact module specialization");
 need(!Object.prototype.hasOwnProperty.call(a,"emit_priority"),"different donor priority scheduler not imported");
 const slab='            parts=[raw[i:i+24576] for i in range(0,len(raw),24576)] or [b""]\n            lines=[packet("COMPLETE",dict(role=role,identity=fact["identity"],parts=len(parts)))]\n            for ordinal,part in enumerate(parts):\n                lines.append(packet("PART",dict(role=role,index=ordinal,bytes=len(part),\n                    sha256=hashlib.sha256(part).hexdigest(),base64=base64.b64encode(part).decode("ascii"))))\n            complete=b"".join(lines)';
 const call='            complete=whole_file_packets(role,raw,fact["identity"])';
 need(b.emit_complete_or_index.split(slab).length===2,"unique complete original raw framing body");
 need(a.emit_complete_or_index===b.emit_complete_or_index.replace(slab,call),"whole original caller differs only by complete framing call");
 const routes=[{label:"gzip standard library import",before:"import hashlib\n",after:"import gzip\nimport hashlib\n"},{label:"existing complete-gzip helper specialized to original module constants",before:"def emit_complete_or_index(",after:d.need+"\n"+helper+"\ndef emit_complete_or_index("},{label:"single complete-packet selection call",before:slab,after:call}];
 need(eq(routes,D.whole_file_routes),"three independently derived full-file substitutions");
 let forward=before;for(const r of routes){need(forward.split(r.before).length===2,"unique whole forward "+r.label);forward=forward.replace(r.before,r.after);}
 need(forward===after,"whole candidate reconstructed from pinned original");
 let inverse=after;for(const r of [...routes].reverse()){need(inverse.split(r.after).length===2,"unique whole inverse "+r.label);inverse=inverse.replace(r.after,r.before);}
 need(inverse===before,"every complete original byte restored by inverse");
 for(const fragment of ['type(raw) is bytes and len(raw) <= LIMIT','observed == identity','parts = [payload[i:i + 24576] for i in range(0, len(payload), 24576)] or [b""]','header = dict(role=role, identity=identity, parts=len(parts))','encoding="gzip", encoded_identity=compressed_identity','compression_level=9, gzip_mtime=0','original = frame(raw)','gzip.compress(raw, compresslevel=9, mtime=0)','gzip.decompress(compressed) == raw','if len(compressed) <= LIMIT:','candidate = frame(compressed, compressed_identity)','if len(candidate) < len(original):','return candidate','return original'])need(helper.includes(fragment),"complete donor encoding invariant "+fragment);
 need(before.includes('LIMIT=2*1024*1024\nROLE_PRIORITY={}\nFIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")')&&after.includes('LIMIT=2*1024*1024\nROLE_PRIORITY={}\nFIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")'),"original buffer limit priorities and all seven physical fields");
 const W=JSON.parse(values.workflow_input),wr=defs(values.workflow),R=JSON.parse(values.donor_ready);
 need(W.emission_roles.length===508&&W.role_count===508,"same fixed508 role descriptor");
 need(W.priority_roles.length===181&&new Set(W.priority_roles).size===181,"same181 ordered priority names");
 need(W.required_success_whole_roles.length===23&&new Set(W.required_success_whole_roles).size===23,"same23 required complete roles");
 const names=new Set(W.emission_roles.map(x=>x.role));need(names.size===508,"complete role names unique");
 for(const name of W.priority_roles)need(names.has(name),"original priority in fixed role roster "+name);
 for(const name of W.required_success_whole_roles)need(names.has(name),"original whole requirement in fixed role roster "+name);
 for(const row of W.emission_roles)need(typeof row.role==="string"&&typeof row.path==="string"&&row.path.length>0,"complete role path "+row.role);
 need(W.console_bytes===2097152&&D.preserved.console_bytes===2097152&&D.preserved.buffered_original_bytes===2097152,"unchanged shared console and original-file bounds");
 need(eq(id(W.programs.emitter),id(S.original))&&W.programs.emitter.path===S.original.path,"existing workflow still pins original emitter");
 need(W.files.some(p=>p.path===S.original.path&&eq(id(p),id(S.original))),"complete original runtime descriptor retained");
 need(!W.files.some(p=>p.path===S.after.path),"candidate not silently installed into old runtime");
 need(wr.emit_workflow.includes('E.ROLE_PRIORITY = {name:index for index,name in enumerate(W["priority_roles"])}'),"original complete ordered priority injection");
 need(wr.emit_workflow.includes('result = E.emit_complete_or_index(scope, roles, sys.stdout.buffer)'),"sole module emitter entry retained");
 need(!/\bE\.(main|controls|stopped_comparison)\s*\(/.test(values.workflow),"old unrelated emitter entry functions not invoked by fixed workflow");
 need(wr.emit_workflow.includes('require(all(modes.get(role) == "complete" for role in W["required_success_whole_roles"]),\n                "successful cold workflow requires all selected complete evidence bodies")'),"entire required-whole success gate retained");
 need(W.budget.phase_count===14&&W.budget.emission_shell_seconds===270&&W.budget.preflight_and_emission_kill_after_seconds===30&&W.job_minutes===227,"original14 phases emission270 plus30 and227min job retained");
 need(eq(id(R.execution.workflow),id(S.donor_workflow)),"published donor whole workflow identity");
 for(const [key,field]of [["whole_console","console_decoder"],["gzip","gzip_decoder"],["strict_integers","strict_integer_decoder"]])need(eq(id(R.independent_complete_decoders[key]),id(S[field])),"published independent complete decoder identity "+key);
 need(R.encoding.gzip_level===9&&R.encoding.gzip_mtime===0&&R.encoding.encoding_selected_only_if_complete_packet_smaller===true,"published donor encoding contract");
 Function(values.console_decoder+";return decoderFactory");Function("return "+values.gzip_decoder);Function(values.strict_integer_decoder);
 need(true,"all three unchanged JavaScript decoder sources parse");
 need(values.console_decoder.includes('if(head.encoding===undefined)return wire;')&&values.console_decoder.includes('const restored=G.decodeGzip(wire,head.identity);'),"whole decoder retains raw branch and independent gzip restoration");
 need(D.activation_contract.metadata_JSON_unsafe_integers_require_separate_exact_raw_parse===true,"INDEX and MISSING preserve exact raw numeric metadata in separate strict parser");
 need(D.limitations.Python_compile_executed===false&&D.limitations.Python_gzip_executed===false&&D.limitations.all_23_new_whole_reports_fit_pending===true&&D.limitations.native_or_numerical_qualification===false,"actual runtime and qualification remain pending");
 return{schema:"heptatorch.main4396.whole-file-gzip-source.review.v1",status:"PASS_COMPLETE_SOURCE_COMPONENT",derivation:C.derivation,candidate:S.after,original:S.original,donor:S.donor_workflow,whole_routes:routes.map(r=>({label:r.label,before:H.identity(r.before),after:H.identity(r.after)})),unchanged_whole_definitions:originalNames.filter(n=>n!=="emit_complete_or_index"),preserved:{roles:508,priority_roles:181,required_whole:23,original_bytes_limit:2097152,console_bytes_limit:2097152,part_bytes:24576,role_rosters_and_time_limits_unchanged:true,workflow_still_uses_original_emitter:true},raw_branch:{same_complete_bytes_chunking:true,same_packet_JSON_keys_values_order:true,original_packet_sort_keys_and_ASCII_encoder_unchanged:true,original_read_identity_rechecked:true},gzip_branch:{complete_input_only:true,level:9,mtime:0,roundtrip_all_original_bytes:true,separate_encoded_and_original_three_identities:true,strictly_smaller_whole_packet_only:true},limitations:D.limitations,checks:checks.length,check_labels:checks,whole_file_count:files.length,whole_file_bytes:files.reduce((n,p)=>n+p.bytes,0),whole_files:files};
};
