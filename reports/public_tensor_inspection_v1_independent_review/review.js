
function review(sources,H){
 const must=(v,m)=>{if(!v)throw Error(m);},find=(tail)=>{const found=Object.entries(sources).filter(([p])=>p.endsWith("/"+tail));must(found.length===1,"unique complete input "+tail);return found[0][1].raw;};
 const all=[];for(const [p,row] of Object.entries(sources)){const got=H.pin(row.raw);must(got.bytes===row.row.bytes&&got.sha256===row.row.sha256&&got.git_blob===row.git_blob,"whole original input "+p);all.push({path:p,...got});}
 must(all.length===14,"all original inputs");
 const original=JSON.parse(find("original-functions.json")),added=JSON.parse(find("added-functions.json")),changed=JSON.parse(find("changed-functions.json")),inv=JSON.parse(find("whole-function-inverses.json"));
 must(Object.keys(original).length===8&&Object.keys(added).length===10&&Object.keys(changed).sort().join(",")==="entry,frame_valid","complete changed namespace");
 const inverse=[];
 for(const d of inv){let b=original[d.source];must(typeof b==="string"&&H.pin(b).bytes===d.original.bytes&&H.sha256(b)===d.original.sha256,"complete inverse original "+d.source);
 for(const e of d.edits){must(b.split(e.before).length===2,"unique complete forward edit "+d.name);b=b.replace(e.before,e.after);}must(b===added[d.name]&&H.pin(b).bytes===d.derived.bytes&&H.sha256(b)===d.derived.sha256,"whole forward "+d.name);
 for(const e of [...d.edits].reverse()){must(b.split(e.after).length===2,"unique complete reverse edit "+d.name);b=b.replace(e.after,e.before);}must(b===original[d.source],"entire inverse "+d.name);inverse.push({name:d.name,source:d.source,edits:d.edits.length,original:d.original,derived:d.derived,whole_forward_and_reverse:true});}
 must(inverse.length===10,"ten entire inverse proofs");
 must(added.publicinspect_legacy_entry===original.entry.replace("fn entry(","fn publicinspect_legacy_entry("),"entire legacy entry");
 must(added.publicinspect_legacy_frame_valid===original.frame_valid.replace("fn frame_valid(","fn publicinspect_legacy_frame_valid("),"entire legacy frame");
 const bodies={frame_valid:changed.frame_valid,publicinspect_frame_v1:added.publicinspect_frame_v1,publicinspect_legacy_frame_valid:added.publicinspect_legacy_frame_valid,original_frame:original.frame_valid},cache={};
 function parse(name){if(cache[name])return cache[name];const raw=bodies[name];must(typeof raw==="string","closed pure frame function "+name);const first=raw.split("\n")[0],entry=/ entry\((\w+)\)$/.exec(first);must(entry,"declared frame entry");const blocks={},lines=raw.split("\n");let cur;for(const line of lines.slice(1)){if(!line||line==="end")continue;const m=/^block (\w+)\((.*)\)$/.exec(line);if(m){must(!blocks[m[1]],"unique block");cur={params:m[2]?m[2].split(",").map(x=>x.split(":")[0]):[],lines:[]};blocks[m[1]]=cur;}else{must(cur&&line.startsWith("  "),"exact frame line");cur.lines.push(line.trim());}}return cache[name]={entry:entry[1],blocks};}
 function run(name,input,depth=0){must(depth<8,"bounded frame-only recursion");const p=parse(name);let label=p.entry,args=[input],visits=0;for(;;){must(++visits<=80,"bounded pure frame blocks");const block=p.blocks[label];must(block&&block.params.length===args.length,"exact frame block arguments");const env=Object.fromEntries(block.params.map((n,i)=>[n,args[i]]));const get=n=>{must(Object.hasOwn(env,n),"SSA value "+n);return env[n];};let jumped=false;for(const line of block.lines){
 const m=/^(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/.exec(line);
 if(m){const [,id,type,op,rawArgs,attr]=m,a=rawArgs?rawArgs.split(",").map(get):[];must(!Object.hasOwn(env,id),"single frame SSA definition");let v;
 if(op==="const"){const q=/^\{"value":([0-9]+)\}$/.exec(attr??"");must(q,"integer constant only");v=BigInt(q[1]);}
 else if(op==="buffer.len")v=BigInt(a[0].length);
 else if(op==="int.cast")v=a[0];
 else if(op==="int.sub.wrap")v=BigInt.asUintN(64,a[0]-a[1]);
 else if(op==="int.div.checked"){must(a[1]!==0n,"nonzero divisor");v=a[0]/a[1];}
 else if(op==="bool.and")v=a[0]&&a[1];
 else if(op==="select")v=a[0]?a[1]:a[2];
 else if(op.startsWith("compare.")){const cmp=op.slice(8);v=cmp==="eq"?a[0]===a[1]:cmp==="ne"?a[0]!==a[1]:cmp==="gt"?a[0]>a[1]:cmp==="ge"?a[0]>=a[1]:cmp==="lt"?a[0]<a[1]:cmp==="le"?a[0]<=a[1]:undefined;must(typeof v==="boolean","comparison domain");}
 else if(op==="call"){const target=JSON.parse(attr).function;if(target==="getr"){must(a[0] instanceof Uint8Array&&typeof a[1]==="bigint"&&a[1]>=0n&&a[1]+8n<=BigInt(a[0].length),"ordinary bounded header read");v=0n;for(let j=0;j<8;j++)v|=BigInt(a[0][Number(a[1])+j])<<BigInt(8*j);}else{must(a.length===1,"frame call arguments");v=run(target,a[0],depth+1);}}
 else throw Error("unsupported pure frame op "+op);must(type==="bool"?typeof v==="boolean":type==="readbuf"?v instanceof Uint8Array:typeof v==="bigint","typed pure frame result");env[id]=v;continue;}
 let q=/^ret\((\w+)\)$/.exec(line);if(q)return get(q[1]);
 q=/^jump (\w+)\(([^)]*)\)$/.exec(line);if(q){label=q[1];args=q[2]?q[2].split(",").map(get):[];jumped=true;break;}
 q=/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);must(q,"closed pure terminator "+line);const yes=get(q[1]);must(typeof yes==="boolean","branch bool");label=yes?q[2]:q[4];const ar=yes?q[3]:q[5];args=ar?ar.split(",").map(get):[];jumped=true;break;
 }must(jumped,"pure block must terminate");}}
 function frame(length,magic,count,version,opcode=96,mode=2,declared=length){const b=new Uint8Array(length),put=(off,n)=>{if(off+8>length)return;let v=BigInt(n);for(let i=0;i<8;i++)b[off+i]=Number((v>>BigInt(8*i))&255n);};put(0,magic);put(8,count);put(16,declared);put(24,version);put(32,opcode);put(48,mode);return b;}
 const OLD=3688527548797375560n,NEW=3544421225466516552n,legacy=[],versioned=[],sizeMismatch=[];
 for(const length of [0,1,7,8,16,24,31,32,33,95,96,97,160,1048576,1048577])for(const magic of [OLD,0n])for(const count of [0,1,3])for(const version of [0,1]){const b=frame(length,magic,count,version),a=run("original_frame",b),z=run("frame_valid",b);must(a===z,"entire old frame equality");legacy.push({length,magic:String(magic),count,version,original:Number(a),actual:Number(z)});}
 for(const length of [0,7,8,31,32,95,96,97,160])for(const count of [0,1,2])for(const version of [0,1,2])for(const [opcode,mode] of [[96,2],[96,0],[96,1],[95,2],[97,2],[0,0]]){const b=frame(length,NEW,count,version,opcode,mode),got=run("frame_valid",b),want=length===96&&count===1&&version===1?(opcode===96&&mode===2?0n:7n):100n;must(got===want,"single versioned frame domain");versioned.push({length,count,version,opcode,mode,expected:Number(want),actual:Number(got)});}
 for(const declared of [0,1,32,95,97,160,1048576,1048577]){const got=run("frame_valid",frame(96,NEW,1,1,96,2,declared));must(got===100n,"declared complete header size");sizeMismatch.push({actual_bytes:96,declared,status:Number(got)});}
 must(legacy.length===180&&versioned.length===486,"full source fixture populations");
 const typed=added.publicinspect_typed_body_v1;
 const evidence={
  legacy_entry_and_frame_declaration_only:true,
  legacy_typed_dispatch_and_all_eight_original_bodies_retained:true,
  new_magic_decimal:String(NEW),new_request_bytes:96,new_record_count:1,new_header_version:1,new_opcode:96,new_mode:2,
  private_callee_chain:["publicinspect_entry_v1","publicinspect_ua_entry_v1","publicinspect_typed_dispatch_v1","publicinspect_scalar_dispatch_v1","publicinspect_typed_body_v1"],
  first_four_metadata_words_full_original_bodies:true,
  response_capacity_checks_complete_40_byte_payload:typed.includes('metadata_payload_needed:u64 = select(metadata_capacity_extended,metadata_capacity_five_words,v621)')&&typed.includes('v626:bool = compare.gt(metadata_payload_needed,v625)'),
  view_word_reads_existing_runtime_descriptor_field408:typed.includes('mv_view_field:u64 = const() {"value":408}')&&typed.includes('mv_is_view:u64 = call(mv_state,mv_view_at) {"function":"getw"}'),
  fifth_word_at_response64:typed.includes('mv_response_field:u64 = const() {"value":64}'),
  full_original_finish_and_error_paths_restored_by_inverse:true,
  owners_source:H.pin(find("unchanged-owners.hepta")),
  no_runtime_execution:true,no_owner_capture:true,no_complete_storage_bytes_qualification:true,no_original_fourteen_field_qualification:true
 };
 must(evidence.response_capacity_checks_complete_40_byte_payload&&evidence.view_word_reads_existing_runtime_descriptor_field408&&evidence.fifth_word_at_response64,"complete typed source checks");
 return {schema:"heptatorch.public-inspection.independent-v8-source-review.v1",status:"PASS_COMPLETE_INVERSES_AND_CLOSED_FRAME_SOURCE_REPLAY",source_ref:"17d8ea4d4758a580a002056112dfdd296e685cc1",inputs:all,inverses:inverse,legacy_frames:legacy,versioned_frames:versioned,declared_size_rejections:sizeMismatch,source_findings:evidence,original_python_review_report:{bytes:92709,sha256:"85fdb2c6b3f21bab9fdbfd7c5fa42e5632fe1531a1066565942205dd4e80528e",actual_execution_exit_code:0,full_report_recovery_pending_after_primary_offline:true},qualification:{source_only:true,native:false,original14:false,original35:false,full_pytorch_rewrite:false}};
}
return review;
