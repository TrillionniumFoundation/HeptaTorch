function createMain3908Original48GlobalContextCore(U,P,T,fixed){
"use strict";
const C=fixed.app_contract,G=fixed.native_contract,A="applications/step16x2",EMPTY={bytes:0,sha256:"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"};
const PHYSICAL=["st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"];
const files=new Map(fixed.files.map(r=>[r.path,r])),archive=new Map(fixed.original_archive.complete_files.map(r=>[r.path,r]));
const normal=["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold"];
const expected={source:["admission/result.json","PASS_MAIN3908_FROZEN64_SOURCE_ADMISSION_ONLY"],"linker-source":["linker-source/result.json","PASS_QUALIFIED_STREAMED_LINKER_CURRENT_SOURCE"],toolchain:["streamed-linker/toolchain/build.json","PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"],"streamed-a":["streamed-linker/cold-a/build.json","PASS_UNPINNED_OBJECT_STREAMED_IMAGE16_BUILD"],"streamed-b":["streamed-linker/cold-b/build.json","PASS_UNPINNED_OBJECT_STREAMED_IMAGE16_BUILD"],"linker-bind":["linker-bind/result.json","PASS_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"],cold:["cold/result.json","PASS_EXACT_MAIN3908_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY"]};
need(fixed.source_scope==="CURRENT3908_ORIGINAL1071_GLOBAL_SOURCE_ONLY"&&fixed.original_archive.complete_files.length===4467&&fixed.files.length===1071,"exact full original source/manifest scope");
need(G.functions===3908&&G.units===64&&G.expected_application_compiler_linker_children===130&&G.current_fresh_linker_native_children===8&&G.Owner_imports===21,"unchanged current3908 source and child boundary");
same(G.candidate,C.source,"exact current source shared by native and applications");same(G.Owner_source,C.Owner_source,"unchanged whole Owner source");same(C.native_producer.contract,fixed.native_contract_identity,"whole current native contract association");
let roots=null,known=new Map(),snapshot=null;
function need(v,m,d){T.need(v,m,d);}
function same(a,b,m){need(P.valueEqual(a,b),m,{actual:a,expected:b});}
function own(x,k){return x!==null&&typeof x==="object"&&Object.prototype.hasOwnProperty.call(x,k);}
function has(x,keys,m){need(x&&typeof x==="object"&&!Array.isArray(x)&&keys.every(k=>own(x,k)),m||"all required original fields",{required:keys});}
function pin(x,m){T.keys(x,["bytes","sha256"],m||"whole original identity");need(Number.isSafeInteger(x.bytes)&&x.bytes>=0&&typeof x.sha256==="string"&&/^[0-9a-f]{64}$/.test(x.sha256),m||"whole original identity values");return x;}
function id(v){return U.identity(P.canonical(v));}
function truth(v){if(v===null||v===false||v===undefined)return false;if(typeof v==="number")return v!==0;if(typeof v==="string"||Array.isArray(v))return v.length!==0;if(typeof v==="object"){if(own(v,"exact_integer"))return BigInt(v.exact_integer)!==0n;if(own(v,"exact_number"))return Number(v.exact_number)!==0;return Object.keys(v).length!==0;}return true;}
function abs(p){need(typeof p==="string"&&p.startsWith("/")&&p!=="/"&&!p.endsWith("/")&&!p.includes("\\")&&!p.includes("//")&&p.split("/").slice(1).every(k=>k&&k!=="."&&k!==".."),"canonical absolute original path",{path:p});return p;}
function local(path){const r=files.get(path);need(r,"one of exact1071 received original files",{path});return {bytes:r.bytes,sha256:r.sha256};}
function original(path){const r=archive.get(path);need(r,"complete fixed4467-member original archive identity",{path});return r.identity;}
function originalPhysical(path){const r=archive.get(path);need(r,"complete original physical archive record",{path});return r.physical;}
function actualFile(path){const r=files.get(path);return r?{ordinal:r.ordinal,path,identity:local(path),whole_body_in_selected1071:true}:{path,identity:original(path),whole_body_in_selected1071:false};}
function setRoots(v,registryIdentity=null){
 if(roots){same([v.producer_root,v.gate_root,v.baseline_root,v.upstream_root],[roots.producer,roots.gate,roots.base,roots.upstream],"unchanged original root declarations");if(registryIdentity)setSnapshot(registryIdentity);return roots;}
 has(v,["producer_root","gate_root","baseline_root","upstream_root"],"four complete current workspace roots");
 roots={producer:abs(v.producer_root),gate:abs(v.gate_root),base:abs(v.baseline_root),upstream:abs(v.upstream_root)};
 roots.historical=roots.producer+"/.toolchain/step3884-historical-reference";roots.output=roots.gate+"/"+A;
 need(new Set([roots.producer,roots.gate,roots.base,roots.upstream,roots.historical]).size===5,"five distinct original roots");
 need(roots.base===roots.producer+"/.toolchain/object-stream-baseline"&&roots.upstream===roots.producer+"/.toolchain/hepta"&&!roots.gate.startsWith(roots.producer+"/")&&!roots.producer.startsWith(roots.gate+"/"),"same original independent producer and gate placement");
 const add=(p,x)=>{abs(p);pin(x);if(known.has(p))same(known.get(p),x,"same fixed complete path identity");known.set(p,x);};
 for(const [p,x]of Object.entries(C.local_inputs))add(roots.producer+"/"+C.namespace+"/"+p,x);
 add(roots.producer+"/"+C.namespace+"/contract.json",fixed.app_contract_identity);
 const parent=C.parent_application;need(parent&&parent.namespace&&parent.files,"complete fixed original parent application inputs");
 add(roots.producer+"/"+parent.namespace+"/contract.json",parent.contract);
 for(const [p,x]of Object.entries(parent.files))add(roots.producer+"/"+parent.namespace+"/"+p,x);
 for(const [p,x]of Object.entries(G.base_inputs))add(roots.base+"/"+p,x);
 for(const [p,x]of Object.entries(G.local_inputs))add(roots.producer+"/"+G.namespace+"/"+p,x);
 add(roots.producer+"/"+G.namespace+"/contract.json",fixed.native_contract_identity);
 for(const [p,x]of Object.entries(G.repository_inputs))add(roots.producer+"/"+p,x);
 for(const [p,x]of Object.entries(C.historical_inputs))add(roots.historical+"/"+p,x);
 for(const [p,row]of archive)add(roots.gate+"/"+p,row.identity);
 if(registryIdentity)setSnapshot(registryIdentity);
 return roots;
}
function setSnapshot(registryIdentity){pin(registryIdentity,"complete seven-phase registry snapshot identity");if(snapshot)same(snapshot.identity,registryIdentity,"same original registry snapshot");snapshot={path:roots.gate+"/run.json",identity:registryIdentity,scope:"Seven-phase run.json snapshot before the later custody append. Its whole original JSON is reconstructed by exact indentation removal from the received nested token and independently matched to this complete identity. The final archive run.json keeps its separate identity."};}
function knownIdentity(path,want){
 abs(path);pin(want);
 if(snapshot&&path===snapshot.path){same(want,snapshot.identity,"exact original seven-phase registry snapshot");return {scope:"received_nested_registry_object_and_declared_original_snapshot_identity",original_snapshot_raw_file_received:false};}
 need(known.has(path),"original complete input has a fixed source or archive identity",{path,identity:want});
 same(want,known.get(path),"entire recorded input identity "+path);
 const rel=roots&&path.startsWith(roots.gate+"/")?path.slice(roots.gate.length+1):null;
 return {scope:rel&&files.has(rel)?"selected1071_original_body":rel?"original_archive_roster_identity_only":"fixed_complete_source_identity",original_body_in_selected1071:!!(rel&&files.has(rel))};
}
function physical(x,want,label,oneLink=true){
 has(x,PHYSICAL,label||"all original physical fields");for(const k of PHYSICAL)T.integer(x[k],"exact original physical integer "+k);
 need(T.integer(x.st_size)===BigInt(want.bytes)&&(T.integer(x.st_mode)&0xf000n)===0x8000n&&(!oneLink||T.integer(x.st_nlink)===1n),"ordinary complete original physical record",{label});
 return x;
}
function appFact(x,path,want){
 T.keys(x,["path","identity","physical"],"complete original application input record");same(x.path,path,"exact original fact path");same(x.identity,want,"exact original fact bytes and SHA");physical(x.physical,want,path);
 const rel=roots&&path.startsWith(roots.gate+"/")?path.slice(roots.gate.length+1):null;
 if(rel&&archive.has(rel)&&!(snapshot&&path===snapshot.path))same(x.physical,originalPhysical(rel),"entire recorded physical fact equals original archive record "+rel);
 return knownIdentity(path,want);
}
function inputMap(map,kind="facts",required=null){
 need(map&&typeof map==="object"&&!Array.isArray(map),"complete original input map");
 if(required)same(Object.keys(map).sort(),Object.keys(required).sort(),"entire required source input population");
 const census={records:0,selected1071_original_bodies:0,fixed_source_or_archive_identities:0,seven_phase_registry_snapshot:0,host_filesystem_restat:false,unreceived_original_bodies_not_promoted:true};
 for(const [path,row]of Object.entries(map)){
  let want=kind==="facts"?(own(row,"path")?row.identity:{bytes:row.bytes,sha256:row.sha256}):row;pin(want);if(required)same(want,required[path],"whole required input identity");
  let scope;if(kind==="facts"&&own(row,"path"))scope=appFact(row,path,want);else{scope=knownIdentity(path,want);if(kind==="facts"){has(row,["bytes","sha256","mode","stat"],"complete original native flat input fact");physical(row.stat,want,path,false);need(T.integer(row.stat.st_mode)%4096n===BigInt(row.mode),"native mode equals full stat permission bits");const rel=path.startsWith(roots.gate+"/")?path.slice(roots.gate.length+1):null;if(rel&&archive.has(rel)&&!(snapshot&&path===snapshot.path))same(row.stat,originalPhysical(rel),"native full stat equals original archive record "+rel);}}
  census.records++;if(scope.original_body_in_selected1071)census.selected1071_original_bodies++;else if(scope.scope==="received_nested_registry_object_and_declared_original_snapshot_identity")census.seven_phase_registry_snapshot++;else census.fixed_source_or_archive_identities++;
 }
 return census;
}
function requiredApp(){const m={};for(const [n,x]of Object.entries(C.local_inputs))m[roots.producer+"/"+C.namespace+"/"+n]=x;m[roots.producer+"/"+C.namespace+"/contract.json"]=fixed.app_contract_identity;return m;}
function status(o,schema,status){need(o.schema===schema&&o.status===status,"complete original schema and outcome",{actual_schema:o.schema,actual_status:o.status,expected_schema:schema,expected_status:status});}
function flags(o,values){for(const [k,v]of Object.entries(values))need(own(o,k)&&o[k]===v,"original scope/condition "+k,{actual:o[k],expected:v});}
function supervised(r,argv,timeout,streams=null){
 has(r,["started","exit_code","stdout_EOF","stderr_EOF","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","argv","timeout_seconds","stdout_bytes","stdout_sha256","stderr_bytes","stderr_sha256"],"complete original supervised child");
 need(r.started===true&&r.exit_code===0&&r.stdout_EOF===true&&r.stderr_EOF===true&&!truth(r.timed_out)&&r.forced_cleanup===false&&P.valueEqual(r.cleanup_errors,[])&&P.valueEqual(r.running_descendants_after_cleanup,[])&&!own(r,"execution_error"),"original clean process, whole EOF and tree predicates");
 same(r.argv,argv,"entire actual supervised argv");need(r.timeout_seconds===timeout,"original exact timeout");need(r.stderr_bytes===0,"original complete empty stderr");
 for(const name of ["stdout","stderr"]){const p={bytes:r[name+"_bytes"],sha256:r[name+"_sha256"]};pin(p);if(name==="stderr")same(p,EMPTY,"whole zero-length stderr SHA");if(streams)same(p,streams[name],"whole actually received process stream");}
 need(Number.isSafeInteger(r.pid)&&r.pid>0,"actual original supervised PID");return {pid:r.pid,exit_code:r.exit_code,argv:r.argv,timeout_seconds:r.timeout_seconds,stdout:{bytes:r.stdout_bytes,sha256:r.stdout_sha256},stderr:{bytes:r.stderr_bytes,sha256:r.stderr_sha256},all_original_terminal_predicates_preserved:true};
}
function py(argv){need(Array.isArray(argv)&&argv.length>=5&&typeof argv[0]==="string"&&argv[0].startsWith("/")&&P.valueEqual(argv.slice(1,4),["-I","-S","-B"]),"actual isolated Python argv");return argv[0];}
function phaseArgv(phase,python){
 const local=roots.producer+"/"+G.namespace+"/stage.py";
 if(["source","linker-source","linker-bind","cold"].includes(phase))return [python,"-I","-S","-B",local,"--phase",phase,"--base",roots.base,"--upstream",roots.upstream,"--root",roots.gate];
 if(phase==="toolchain")return [python,"-I","-S","-B",roots.base+"/tools/current_runtime/rankn_toolchain/bootstrap.py","--upstream",roots.upstream,"--output",roots.gate+"/streamed-linker/toolchain","--phase-timeout","600"];
 need(phase==="streamed-a"||phase==="streamed-b","fixed streamed phase");
 return [python,"-I","-S","-B",roots.producer+"/"+G.streamed_gate_namespace+"/run.py","--phase","cold-"+phase.slice(-1),"--baseline",roots.base,"--upstream",roots.upstream,"--root",roots.gate+"/streamed-linker"];
}
function applicationArgv(label,python,imagePin){
 const here=roots.producer+"/"+C.namespace;
 if(label==="source")return[python,"-I","-S","-B",here+"/check_source.py","--historical-root",roots.historical,"--output",roots.output+"/source-admission"];
 if(label==="reference-restoration")return[python,"-I","-S","-B",here+"/reference.py","--historical-root",roots.historical,"--output",roots.output+"/historical-reference"];
 if(label==="image-admission")return[python,"-I","-S","-B",here+"/build_admission.py","--producer-root",roots.producer,"--gate-root",roots.gate,"--base",roots.base,"--upstream",roots.upstream,"--context",roots.output+"/outer-context.json","--output",roots.output+"/image-admission"];
 const m=/^([ab])\/(f32step16|f64step16)\/(native|pure)$/.exec(label);need(m,"one fixed application phase label");
 const [,side,profile,mode]=m,folder=roots.output+"/"+side+"/"+profile;
 if(mode==="native")return[python,"-I","-S","-B",here+"/observe_resource.py","--binding",roots.output+"/image-admission/report.json","--binding-sha256",imagePin.sha256,"--profile",profile,"--side",side,"--repository",roots.producer,"--output",folder+"/observed"];
 const originalRoot=roots.output+"/historical-reference/"+profile+(profile==="f32step16"?"/original/":"/restored/original/reference-step-word/");
 return[python,"-I","-S","-B",here+"/"+profile+"/compare_component.py","--native",folder+"/observed/native","--reference",originalRoot+C.profiles[profile].reference_originals.mathematics_relative_path,"--output",folder+"/qualification"];
}
function checkContext(c){
 T.keys(c,C.context_keys,"seven complete original context fields");need(Object.values(c).every(x=>typeof x==="string"),"original context string values");
 const o=fixed.original_run;need(c.GITHUB_REPOSITORY===fixed.repository&&c.GITHUB_SHA===o.head&&c.GITHUB_RUN_ID===String(o.run_id)&&c.GITHUB_RUN_ATTEMPT===String(o.attempt),"same actual producing repository/head/run/attempt");
 need(c.GITHUB_WORKFLOW_REF.startsWith(fixed.repository+"/")&&c.GITHUB_WORKFLOW_REF.includes(C.workflow_path+"@")&&c.GITHUB_REF.startsWith("refs/"),"actual fixed producing workflow and ref");
 return {complete_original_context:c,receiving_run_not_substituted:true};
}
return Object.freeze({C,G,A,EMPTY,normal,expected,files,archive,need,same,own,has,pin,id,truth,abs,local,original,originalPhysical,actualFile,setRoots,setSnapshot,roots:()=>roots,knownIdentity,physical,appFact,inputMap,requiredApp,status,flags,supervised,py,phaseArgv,applicationArgv,checkContext});
}
