return async function(IO,H){
"use strict";
const S={"derivation":{"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/whole-file-gzip-emission-v1/derivation.json","blob_sha":"c205ffa05e81612bc197326ab650e3e5c0387ba8","bytes":8664,"sha256":"b22ee403d9665dcdeb40937582426a08c2871da84b9c14ab61d15d32117846f1"},"author_reviewer":{"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/whole-file-gzip-emission-v1/review.js","blob_sha":"819e0b447bb103eb0543beee773e91f046f6fd3e","bytes":10201,"sha256":"3564937a6fe3446dd8305bdf7f6c0aad4fa2bf5e0046b7b28e94c6ce0f8cb3b8"}};
let checks=0;const files=[],bodies={};
const need=(ok,label)=>{checks++;if(!ok)throw Error("4396 gzip finite peer: "+label);};
const sort=v=>Array.isArray(v)?v.map(sort):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sort(v[k])])):v;
const same=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
async function read(p){if(bodies[p.path]!==undefined){need(same(id(p),id(files.find(x=>x.path===p.path))),"same read descriptor");return bodies[p.path];}const r=await IO.read(p);need(typeof r==="string"&&same(H.identity(r),id(p)),"whole three identities "+p.path);files.push(p);bodies[p.path]=r;return r;}
function defs(raw){const a=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)],out={};for(let i=0;i<a.length;i++){let end=i+1<a.length?a[i+1].index:raw.indexOf("\nif __name__",a[i].index);if(end<0)end=raw.length;need(!(a[i][1] in out),"unique full definition");out[a[i][1]]=raw.slice(a[i].index,end).trimEnd()+"\n";}return out;}
function contains(r,s,label){need(r.includes(s),label);}
const D=JSON.parse(await read(S.derivation)),V={};for(const [name,p]of Object.entries(D.source_files))V[name]=await read(p);
await read(S.author_reviewer);
const old=defs(V.original),current=defs(V.after),donor=defs(V.donor_workflow),caller=defs(V.workflow);
const originalNames=["packet","read_complete","emit_complete_or_index","save","controls","stopped_comparison","main"];
need(same(Object.keys(old),originalNames),"all seven old top-level definitions");
need(same(Object.keys(current),["packet","read_complete","need","whole_file_packets","emit_complete_or_index","save","controls","stopped_comparison","main"]),"only two helper definitions added");
const unchanged=originalNames.filter(n=>n!=="emit_complete_or_index");
for(const name of unchanged)need(old[name]===current[name],"whole old function body "+name);
need(current.need===donor.need,"copied complete failure helper");
const substitutions=[["def whole_file_packets(E, role, raw, identity):","def whole_file_packets(role, raw, identity):"],["E.LIMIT","LIMIT"],["E.packet(","packet("]];
let helper=donor.whole_file_packets;
for(const [before,after]of substitutions){need(helper.includes(before),"actual donor specialization");helper=helper.split(before).join(after);}
need(helper===current.whole_file_packets,"whole helper differs only by three fixed module specializations");
need(!("emit_priority"in current),"donor scheduling algorithm excluded");
need(same(D.donor_specialization.substitutions,substitutions),"declared complete specialization matches");
const rawSlab='            parts=[raw[i:i+24576] for i in range(0,len(raw),24576)] or [b""]\n            lines=[packet("COMPLETE",dict(role=role,identity=fact["identity"],parts=len(parts)))]\n            for ordinal,part in enumerate(parts):\n                lines.append(packet("PART",dict(role=role,index=ordinal,bytes=len(part),\n                    sha256=hashlib.sha256(part).hexdigest(),base64=base64.b64encode(part).decode("ascii"))))\n            complete=b"".join(lines)';
const actualCall='            complete=whole_file_packets(role,raw,fact["identity"])';
need(old.emit_complete_or_index.split(rawSlab).length===2,"unique original complete raw packet block");
need(current.emit_complete_or_index===old.emit_complete_or_index.replace(rawSlab,actualCall),"entire caller differs by exactly one complete framing call");
const edits=[
 {label:"gzip standard library import",before:"import hashlib\n",after:"import gzip\nimport hashlib\n"},
 {label:"existing complete-gzip helper specialized to original module constants",before:"def emit_complete_or_index(",after:current.need+"\n"+helper+"\ndef emit_complete_or_index("},
 {label:"single complete-packet selection call",before:rawSlab,after:actualCall}
];
need(same(D.whole_file_routes,edits),"all three complete source replacement routes");
let f=V.original;for(const r of edits){need(f.split(r.before).length===2,"unique complete forward route");f=f.replace(r.before,r.after);}need(f===V.after,"full original to candidate byte equality");
for(const r of edits.slice().reverse()){need(f.split(r.after).length===2,"unique complete inverse route");f=f.replace(r.after,r.before);}need(f===V.original,"whole inverse restores original file");
const rawProof=[
 ['parts = [payload[i:i + 24576] for i in range(0, len(payload), 24576)] or [b""]',"same ordered24576-byte chunks and one empty chunk"],
 ['header = dict(role=role, identity=identity, parts=len(parts))',"same complete header values"],
 ['lines = [packet("COMPLETE", header)]',"same original packet encoder for header"],
 ['for ordinal, part in enumerate(parts):',"same ordinal sequence"],
 ['dict(role=role, index=ordinal, bytes=len(part),',"same part role ordinal byte count"],
 ['sha256=hashlib.sha256(part).hexdigest(),',"same full part SHA"],
 ['base64=base64.b64encode(part).decode("ascii")',"same complete canonical part base64"],
 ['return b"".join(lines)',"same ordered full packet concatenation"],
 ['original = frame(raw)',"raw payload passed unchanged"],
 ['observed == identity',"identity from stable original read checked again"]
];
for(const [s,label]of rawProof)contains(helper,s,label);
contains(current.packet,'json.dumps(value,sort_keys=True,allow_nan=False)',"original sorted strict JSON packet encoder");
contains(current.packet,').encode("ascii")',"original ASCII byte encoder");
contains(current.read_complete,'blocks=[] if before.st_size<=LIMIT else None',"same original buffering bound excludes oversized originals");
contains(current.read_complete,'identity=dict(blob_sha=git.hexdigest(),bytes=before.st_size,sha256=sha.hexdigest())',"read gives exactly the three original identity fields");
contains(current.read_complete,'return None if blocks is None else b"".join(blocks),fact',"whole original byte/fact tuple and oversized marker unchanged");
contains(current.read_complete,'all(getattr(before,key)==getattr(after,key)==getattr(final,key) for key in FIELDS)',"original final physical stability check unchanged");
const pre='LIMIT=2*1024*1024\nROLE_PRIORITY={}\nFIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")';
need(V.original.includes(pre)&&V.after.includes(pre),"shared bound and seven physical fields byte identical");
for(const [s,label]of [
 ['type(raw) is bytes and len(raw) <= LIMIT',"only actual complete bounded bytes are encoded"],
 ['gzip.compress(raw, compresslevel=9, mtime=0)',"fixed standard-library whole gzip operation"],
 ['gzip.decompress(compressed) == raw',"all original bytes must survive encoding inverse"],
 ['encoded_identity=compressed_identity',"compressed identity separate from original"],
 ['if len(compressed) <= LIMIT:',"complete encoded bytes retain same buffering cap"],
 ['candidate = frame(compressed, compressed_identity)',"gzip packet gets complete encoded identity"],
 ['if len(candidate) < len(original):',"only strictly smaller full frame stream selected"],
 ['return original',"raw framing fallback remains"]
])contains(helper,s,label);
contains(current.emit_complete_or_index,'if raw is not None:\n'+actualCall,"helper only on original fully buffered read path");
for(const s of [
 'used=sum(len(row["index"]) for row in entries)',
 'assert used<=LIMIT',
 'key=lambda row:(ROLE_PRIORITY.get(row["role"],len(ROLE_PRIORITY)),len(row["complete"])-len(row["index"]),row["role"]))',
 'if used+extra<=LIMIT:',
 'assert actual<=LIMIT',
 'assert output.write(row["selected"])==len(row["selected"])',
 'output.flush()',
 'assert actual==used',
 'complete_local_file_retained=True,complete_file_read=True,partial_payload_emitted=False'
])contains(current.emit_complete_or_index,s,"retained complete index/missing/budget/write algorithm");
const W=JSON.parse(V.workflow_input),DR=JSON.parse(V.donor_ready),roles=W.emission_roles.map(x=>x.role);
need(W.role_count===508&&roles.length===508&&new Set(roles).size===508,"complete old508 role roster");
need(W.priority_roles.length===181&&new Set(W.priority_roles).size===181,"old181 ordered priorities");
need(W.required_success_whole_roles.length===23&&new Set(W.required_success_whole_roles).size===23,"old23 whole requirements");
for(const role of W.priority_roles)need(roles.includes(role),"old priority belongs to complete roster");
for(const role of W.required_success_whole_roles)need(roles.includes(role),"old complete gate belongs to original roster");
need(W.console_bytes===2097152&&W.budget.emission_shell_seconds===270&&W.budget.preflight_and_emission_kill_after_seconds===30,"old2MiB console and270+30 emission bound");
need(W.budget.phase_count===14&&W.job_minutes===227&&W.controller_seconds===11162,"all existing phase and controller declarations unchanged");
contains(caller.emit_workflow,'E.ROLE_PRIORITY = {name:index for index,name in enumerate(W["priority_roles"])}',"actual caller injects old ordered priorities");
contains(caller.emit_workflow,'result = E.emit_complete_or_index(scope, roles, sys.stdout.buffer)',"actual caller invokes only old module API");
need(!/\bE\.(main|controls|stopped_comparison)\s*\(/.test(V.workflow),"unrelated old main/control paths not invoked by fixed controller");
contains(caller.emit_workflow,'P.put_report(scope / "emission-index.json", result)',"complete selection receipt retained");
contains(caller.emit_workflow,'if stop_error is not None:\n        raise stop_error',"original stopped failure propagated after emission");
contains(caller.emit_workflow,'require(all(modes.get(role) == "complete" for role in W["required_success_whole_roles"]),' ,"all23 original success roles must remain logically complete");
need(same(W.programs.emitter,D.source_files.original)&&W.files.some(p=>same(p,D.source_files.original))&&!W.files.some(p=>p.path===D.source_files.after.path),"old fixed input still selects old emitter");
need(same(id(DR.execution.workflow),id(D.source_files.donor_workflow)),"donor helper comes from fixed complete published workflow");
for(const [key,name]of [["whole_console","console_decoder"],["gzip","gzip_decoder"],["strict_integers","strict_integer_decoder"]])need(same(id(DR.independent_complete_decoders[key]),id(D.source_files[name])),"exact unchanged donor decoder binding");
contains(V.console_decoder,'need(exact3(head.identity)&&exact3(head.encoded_identity)',"decoder exact separate three identities");
contains(V.console_decoder,'pin.bytes<=(2<<20)',"decoder original and encoded bound");
contains(V.console_decoder,'head.parts===Math.max(1,Math.ceil(size/24576))',"decoder complete encoded part count");
contains(V.console_decoder,'if(head.encoding===undefined)return wire;',"raw original wire decoding retained");
contains(V.console_decoder,'const encoded=H.identity(wire)',"whole encoded bytes identity");
contains(V.console_decoder,'const restored=G.decodeGzip(wire,head.identity)',"fixed gzip API returns full original bytes");
contains(V.console_decoder,'original.blob_sha===head.identity.blob_sha&&original.bytes===head.identity.bytes&&original.sha256===head.identity.sha256',"full original identity independently checked");
contains(V.gzip_decoder,'little32(input,4)===0&&input[8]===2',"gzip mtime0 and level9 contract");
contains(V.gzip_decoder,'Math.ceil(bit/8)===end',"single complete gzip member with no hidden tail");
contains(V.gzip_decoder,'little32(input,end)===crc32(output)',"whole original CRC checked");
contains(V.gzip_decoder,'little32(input,end+4)===(used>>>0)',"whole exact expanded length checked");
contains(V.gzip_decoder,'equalIdentity(H.identity(output),expected)',"original three identities from all decoded bytes");
contains(V.strict_integer_decoder,'return {__exact_decimal_integer__:literal};',"existing exact integer lexeme preservation");
contains(V.strict_integer_decoder,'return {value:out,unsafe_integer_lexemes:tokens,raw_preserved:true};',"complete raw JSON parse result retained");
Function(V.console_decoder+";return decoderFactory");Function("return "+V.gzip_decoder);Function(V.strict_integer_decoder);
need(D.limitations.Python_compile_executed===false&&D.limitations.Python_gzip_executed===false&&D.limitations.all_23_new_whole_reports_fit_pending===true,"candidate runtime/fit honestly pending");
need(D.activation_contract.new_emitter_requires_explicit_successor_dependency_descriptor===true&&D.activation_contract.keep_23_required_whole_gate===true,"explicit activation and unchanged success contract");
return {schema:"heptatorch.main4396.whole-file-gzip.finite-independent-interface-peer.v1",status:"PASS_FINITE_COMPLETE_SOURCE_RELATION",candidate:D.source_files.after,original:D.source_files.original,derivation:S.derivation,scope:{independent:"Root-owned4396 emitter adaptation: complete original/candidate/donor relationship and fixed caller/decoder interfaces",prior_authorship:"Reviewer authored the donor isolated-profile whole-file-gzip component and decoder; no new independent audit of that previously authored algorithm is claimed",read_author_review:S.author_reviewer,author_review_executed:false,not_run:["Python/CPython/gzip runtime","old emitter controls","any new cases","15MiB common-profile decompression","Actions workflow","logs/artifacts","native/compiler/numerical tests","large SOURCE replay"]},complete_relations:{routes:edits.map(x=>({label:x.label,before:H.identity(x.before),after:H.identity(x.after)})),full_forward_and_inverse_exact:true,unchanged_old_functions:unchanged,definition_comparison_ignores_only_inter_definition_blank_separators:true,donor_specialization:substitutions,old_emit_priority_not_copied:true,old_emitter_function_changed_only_at_one_complete_packet_call:true},read_and_encoding:{complete_original_read_unchanged:true,physical_fields:7,original_identity_exact3:true,raw_frame_byte_equivalence:"Same payload slices, order, empty-file representation, complete/part fields, SHA256, base64, and unchanged sorted ASCII packet encoder for every raw input admitted by read_complete.",gzip_original_and_encoded_identities_separate:true,whole_gzip_roundtrip_required:true,strictly_smaller_full_packet_only:true,original_over2MiB_still_index_only:true,decoder_sources_fully_read_and_parsed_but_not_run_on_new_payloads:true,unsafe_integer_JSON_requires_original_raw_strict_parse:true},retained:{roles:roles.length,priority_roles:W.priority_roles.length,required_success_whole_roles:W.required_success_whole_roles,console_bytes:W.console_bytes,original_buffer_bytes:2097152,chunk_bytes:24576,original_stopped_and_failure_semantics:true,emission_seconds:270,emission_kill_grace_seconds:30,job_minutes:227,whole_file_roster_identity:H.identity(JSON.stringify(W.emission_roles)),ordered_priority_identity:H.identity(JSON.stringify(W.priority_roles)),old_workflow_and_input_still_select_original:true},limitations:{actual_runtime_pending:true,all23_required_frames_fit_pending:true,source_component_not_activated:true,whole_original_files_not_replaced_by_encoded_files:true,qualification:false},scope_blockers:[],whole_files:files,whole_file_count:files.length,whole_file_bytes:files.reduce((n,p)=>n+p.bytes,0),checks,refs_written:false};
};
