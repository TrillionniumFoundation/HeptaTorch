function reviewRequest64(inputs,hashes){
"use strict";const start=Date.now();const need=(v,m)=>{if(!v)throw Error(m);};
const expected={
 controller:{bytes:12376,sha256:"38841067db0d97d180fd9a25a54e6eb79ae16a1dfa721cfa9eea27b97749fc02",git_blob_sha:"0bf1da3d3d8b211a166d3998236cd04cb13f080f"},
 manifest:{bytes:160184,sha256:"97ef98435a8b8bd79f589d30b211c246bae33c9676ba91f1243ee24e5e586a2d",git_blob_sha:"0ba1ab52e6123f673abf53d38fb8fdd5d3899785"},
 builder:{bytes:18797,sha256:"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c",git_blob_sha:"bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376"},
 inspector:{bytes:4962,sha256:"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92",git_blob_sha:"1212da145674c3dd3f2afcd319d02a38b5cf9bc6"},
 parent_profile:{bytes:22499,sha256:"87679e70c5d752d5c08976552c3bf07fd004124e7e99050c2ddccf6da834c240",git_blob_sha:"3c6bae83152db8ab8922c349b0c376402d276842"},
 successor_profile:{bytes:22392,sha256:"6689b2ef6e3bf84c34357051079a803a2b97c02e0a4888f63ce58e74ef8add27",git_blob_sha:"9cfbc607071d74ae8b45c7675df018d7e156109b"}
};
const pins={};for(const name of Object.keys(expected)){pins[name]=hashes(inputs[name]);for(const k of Object.keys(expected[name]))need(pins[name][k]===expected[name][k],"whole fixed input "+name+" "+k);}
const c=inputs.controller,b=inputs.builder,i=inputs.inspector,manifest=JSON.parse(inputs.manifest),pp=JSON.parse(inputs.parent_profile),np=JSON.parse(inputs.successor_profile);
const exact=(s,fragment,label)=>need(s.includes(fragment),"complete source obligation "+label);
function literal(name,next){const marker=name+"=";const at=c.indexOf(marker);need(at>=0,"constant "+name);return JSON.parse(c.slice(at+marker.length,c.indexOf("\n"+next+"=",at)).trim());}
const parent=literal("PARENT_REQUEST","EXPECTED"),expectedOutputs=literal("EXPECTED","RECOVERED"),recovered=literal("RECOVERED","TARGET");
const limits=pp.original14_limits;need(JSON.stringify(limits)===JSON.stringify(np.original14_limits)&&Object.keys(limits).length===14,"two profiles same original14");
need(limits.object_bytes===1048576&&limits.link_bytes===33554432&&limits.objects===64&&limits.results===3,"exact selected original caps");
need(JSON.stringify(pp.builder)===JSON.stringify(np.builder)&&pp.builder.path==="tools/current_runtime/build.py"&&pp.builder.sha256===pins.builder.sha256,"actual profile selector for runpy");
need(manifest.files.length===252&&manifest.logical_files===252,"all252 fixed logical input rows");
const byPath=new Map();for(const row of manifest.files){need(!byPath.has(row.path)&&!row.path.startsWith("/")&&!row.path.split("/").some(x=>x===""||x==="."||x===".."),"unique relative manifest path");byPath.set(row.path,row);need(row.recorded_version_will_not_be_assigned_on_restore===true,"historical versions not reassigned");}
need([...byPath.values()].reduce((n,r)=>n+r.bytes,0)===70997289,"full logical byte count");
need(new Set([...byPath.values()].map(r=>r.sha256)).size===130,"all unique payload identities");
for(const [role,p]of[["parent112",pp],["successor112",np]]){need(byPath.get(role+"/"+p.builder.path).git_blob_sha===pins.builder.git_blob_sha,"profile builder full Git");need(byPath.get(role+"/PROFILE.json").sha256===pins[role==="parent112"?"parent_profile":"successor_profile"].sha256,"full profile member");}
need(byPath.get("controls/native/inspect_stack.py").git_blob_sha===pins.inspector.git_blob_sha,"unchanged whole inspector selected");
const ob=byPath.get("native-unit27/OBJECT.before.o"),oa=byPath.get("native-unit27/OBJECT.after.o");
need(ob.bytes===995848&&oa.bytes===997616&&oa.sha256==="1204211b48f1dc14470dabb19b5137f20cd919be923ab5f3e067e8d49e206076","one actual new27 object identity");
need(parent.bytes===20700500&&recovered["link.request.bin"].bytes===20702268,"actual historical complete request sizes");
need(recovered["link.request.bin"].bytes===parent.bytes+oa.bytes-ob.bytes,"exact header-preserving single-object size relation");
need(oa.bytes<=limits.object_bytes&&recovered["link.request.bin"].bytes<=limits.link_bytes,"new fixed request/object within original caps");
const checks=[
 ['request header','return b"HIACGS01"+struct.pack("<3Q",len(objects),4,0)+b"step"+b"".join(struct.pack("<Q",len(obj))+obj for obj in objects)'],
 ['bounded original request','len(b)<=limits["link_bytes"]and b[:8]==b"HIACGS01"and len(b)>=36'],
 ['exact64 entry flags','struct.unpack_from("<3Q",b,8)==(64,4,0)and b[32:36]==b"step"'],
 ['whole object length field','offset+8<=len(b)'],
 ['whole bounded object','n<=limits["object_bytes"]and n==row["object_bytes"]and offset+n<=len(b)'],
 ['all object identities','pin(obj)=={"bytes":row["object_bytes"],"sha256":row["object_sha256"]}'],
 ['no unparsed or extra input','len(objects)==64 and offset==len(b)and request(objects)==b'],
 ['all capsule members physically read','complete[r["path"]]=read(safe(a.restored252,r["path"]),r)'],
 ['exact before/after source count','len(before_units)==len(after_units)==64'],
 ['historical source/object order','name==ae["name"]==historical["name"]'],
 ['original object source identity','pin(bs)["sha256"]==historical["source_sha256"]'],
 ['new27 full before/after relation','bs==complete["native-unit27/SOURCE.before.hepta"]and src==complete["native-unit27/SOURCE.after.hepta"]and obj==complete["native-unit27/OBJECT.before.o"]'],
 ['whole remaining63 source unchanged','else:use=obj;need(bs==src,"unchanged whole63 source "+name)'],
 ['all old/new inspector calls','oldviews.append(I["inspect"](bs,obj));newviews.append(I["inspect"](src,use));newobjects.append(use)'],
 ['all old/new longest paths','oldstack=I["longest"](oldviews);newstack=I["longest"](newviews)'],
 ['both original stack ceilings','newstack["maximum_path_bytes"]<=limits["stack_path_bytes"]and newstack["required_stack_bytes"]<=limits["stack_bytes"]'],
 ['exact frozen output bytes','if name in frozen:need(b==frozen[name],"entire frozen original result byte equality")'],
 ['exact all generated output pins','recovered.append(put(out/name,b,expected))'],
 ['new physical input rereads','for row in list(WATCH.values()):read(Path(row["path"]),row)'],
 ['source builder imported without main','runpy.run_path(str(sb/newp["builder"]["path"]),run_name="_fixed_original_source_checker")'],
 ['exact original inspector loaded','exec(compile(inspector,"<fixed-original-machine-inspector>","exec"),I)']
];
for(const [label,fragment]of checks)exact(c,fragment,label);
need(!/\b(?:subprocess|ctypes|multiprocessing)\b/.test(c.replace(/"subprocesses_started"/g,""))&&!/\b(?:Popen|fork|posix_spawn|system|execv|execve|spawnv)\s*\(/.test(c),"no direct native or child launch path");
exact(b,'if __name__ == "__main__":\n    raise SystemExit(main())',"original builder main guard");
need(!c.includes('M["main"]')&&!c.includes('M["run"]'),"cold build entry is not called");
const checkSource=b.slice(b.indexOf("def check_sources("),b.indexOf("\n\ndef main("));need(checkSource.length===4073&&!/subprocess|Popen|exec\(|run\(/.test(checkSource),"only source check graph reached");
need(!/subprocess|Popen|os\.|runpy|exec\(|eval\(|open\(/.test(i),"inspector has no process or file launch operation");
for(const f of ["inspect","longest"])need(i.includes("\ndef "+f+"("),"complete original inspector function "+f);
for(const scope of ['"native_tools_executed":False','"subprocesses_started":0','"new_build_or_link":False','"fresh65_qualification":False','"aggregate_cgroup_qualification":False','"runtime_qualification":False','"historical_process_records_replayed":False','"historical_file_versions_assigned":False','"full_prefix_gzip_CRC_or_EOF_inherited":False','"native_image_raw_recovered":False'])exact(c,scope,"separate custody scope "+scope);
return {schema:"heptatorch.precision-independent.request64-recovery-source-review.v1",status:"PASS_STATIC_COMPLETE_FIXED_SOURCE_REVIEW",elapsed_milliseconds:Date.now()-start,input_pins:pins,checks:checks.map(([name])=>({name,status:"SOURCE_PRESENT_AND_REVIEWED"})),logical_manifest:{files:252,unique_payloads:130,bytes:70997289},protocol:{magic:"HIACGS01",object_count:64,entry_length:4,flags:0,entry:"step",fixed_header_bytes:36,object_length_words_bytes:512,parent_request_bytes:parent.bytes,successor_request_bytes:recovered["link.request.bin"].bytes,single_replacement_delta_bytes:oa.bytes-ob.bytes,old_object_bytes:ob.bytes,new_object_bytes:oa.bytes,full_reencode_required:true},source_profiles:{before:pp.source_counts,after:np.source_counts,original14_limits:limits},exact_output_pins:{...expectedOutputs,...recovered},entry_graph:{controller:"runpy original builder with non-main run_name; calls check_sources/read_file only",builder_native_subprocess_function:"nested under uncalled main; not reached",inspector:"fixed inspect and longest only; standard-library imports; no file/process launch",recovered_native_image:false},readback_only_resources:{cpu_seconds:60,wall_seconds:90,address_space_bytes:1073741824,aggregate_cgroup_qualification:false},review_limits:["This review executed only V8 source and fixed-manifest checks. It did not run Python recovery, read all 64 ELF bodies, reconstruct the 20 MB request, or run native tools.","Exact SHA-bound historical outputs constrain accepted reconstructed bytes; this is custody recovery, not a new build, complete native-image recovery or inherited physical process evidence.","The unchanged machine inspector uses Python asserts. Recovery should use ordinary assertions-enabled Python as intended; the original fixed input/output identities remain independently checked with need()."],recovery_controller_executed:false,native_executed:false,H_or_local_process_started:false,qualification_changed:false};
}
