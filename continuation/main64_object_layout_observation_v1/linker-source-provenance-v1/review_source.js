async function reviewFixedImage16LinkerProvenance(IO, H, options) {
  "use strict";
  const checks = [], whole = [], raw = {}, values = {};
  const need = (ok, label) => { if (!ok) throw new Error(label); checks.push(label); };
  const eq = (a,b,label) => need(stable(a) === stable(b),label);
  function stable(x) {
    if (x === null || typeof x !== "object") return JSON.stringify(x);
    if (Array.isArray(x)) return "[" + x.map(stable).join(",") + "]";
    return "{" + Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+stable(x[k])).join(",") + "}";
  }
  const id = p => ({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  async function read(pin,label) {
    need(pin && typeof pin.path==="string" && /^[0-9a-f]{40}$/.test(pin.blob_sha) &&
         Number.isSafeInteger(pin.bytes) && pin.bytes>=0 && pin.bytes<=1048576 &&
         /^[0-9a-f]{64}$/.test(pin.sha256),"complete bounded pin "+label);
    const text = await IO.read(pin);
    eq(H.identity(text),id(pin),"complete three identities "+label);
    whole.push({role:label,...pin});
    return text;
  }
  const inputRaw = await read(options.input,"input");
  const I = JSON.parse(inputRaw);
  need(I.schema==="heptatorch.fixed-image16-linker-source-provenance.input.v1","fixed input schema");
  eq(I.target_native,{bytes:450560,sha256:"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"},"exact original tool target");
  eq(I.origin_source_contract,{repository:"TrillionniumFoundation/Hepta",commit:"f33d8da316de8fdf27b504371f1a5310997ff548",tree:"378bc0dc613befc7006f1514bd2229357ae0d07c"},"fixed upstream authoring commit");
  need(I.source_snapshot.repository==="TrillionniumFoundation/HeptaTorch" &&
       I.source_snapshot.commit==="dd358f8830c275a67e1dd5f7343f7ab0da7e3e64" &&
       I.source_snapshot.tree==="5315f5913f11a2f9229d43cd920b3866fa663fa1","immutable exact package locator");
  need(Object.keys(I.roles).length===18 && I.fixed_origin_paths.length===15 &&
       I.upstream_origin_paths.length===3,"selected complete source and report roster");
  for(const [name,pin] of Object.entries(I.roles)) raw[name]=await read(pin,name);
  for(const [name,pin] of Object.entries(I.derived)) raw["derived:"+name]=await read(pin,"derived:"+name);
  for(const [name,pin] of Object.entries(I.observation_programs)) raw["observation:"+name]=await read(pin,"observation:"+name);
  for(const origin of [...I.fixed_origin_paths,...I.upstream_origin_paths]) {
    eq(id(origin),id(I.roles[origin.key]),"same original and retained alias "+origin.key);
    eq(origin.alias,I.roles[origin.key],"exact alias locator "+origin.key);
    need(origin.mode==="100644","original regular Git file mode "+origin.key);
    need(origin.repository==="TrillionniumFoundation/Hepta" ?
       origin.commit===I.origin_source_contract.commit && origin.tree===I.origin_source_contract.tree :
       origin.commit===I.source_snapshot.commit && origin.tree===I.source_snapshot.tree,
       "observed fixed commit/tree record "+origin.key);
  }
  const S = Function(raw["observation:strict_json"]+";return createStoppedDiagnosticSourceDecoder")()(H);
  function parse(role) {
    const decoded=S.parseBody(raw[role]);
    need(Array.isArray(decoded.unsafe_integer_lexemes),"strict integer lexeme accounting "+role);
    values[role]=decoded.value;
    return decoded;
  }
  const lock=parse("image16:native-lock.json").value;
  const contract=parse("hepta-contract").value;
  const coldDecoded=parse("report:cold-pair.json"), cold=coldDecoded.value;
  const capacity=parse("report:capacity-admission.json").value;
  const sourceChecks=parse("report:source-checks.json").value;
  eq(lock.native,I.target_native,"native lock targets exact original tool");
  eq({input_bytes:lock.input_bytes,image_bytes:lock.image_bytes,workspace_bytes:lock.workspace_bytes,stack_bytes:lock.stack_bytes},
     {input_bytes:33554432,image_bytes:16777216,workspace_bytes:33554432,stack_bytes:8388608},"four unchanged Image16 tool caps");
  eq(lock.upstream_commit,I.origin_source_contract.commit,"lock upstream commit");
  eq(lock.source_helper_sha256,I.roles["image16:source.py"].sha256,"lock complete source helper");
  eq(lock.original_entropy_source_sha256,I.roles["entropy-source"].sha256,"lock complete predecessor HIA");
  eq(lock.original_bootstrap_sha256,I.roles["input32-build"].sha256,"lock complete predecessor bootstrap");
  eq(lock.compiler_sha256,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f","fixed compiler pin");
  for(const key of ["hepta-filter","hepta-linker-generator"]) {
    const origin=I.upstream_origin_paths.find(p=>p.key===key);
    eq(contract.source_identity.files[origin.path],origin.sha256,"fixed Hepta contract whole source "+key);
  }
  function contains(text,needle,label) { need(text.includes(needle),label); }
  contains(raw["input32-build"],'UPSTREAM = "'+I.origin_source_contract.commit+'"',"bootstrap checks actual fixed upstream");
  contains(raw["input32-build"],'need(head == UPSTREAM, "fixed upstream commit")',"actual original checkout identity gate");
  contains(raw["input32-build"],I.roles["hepta-contract"].sha256,"bootstrap full authoring contract");
  contains(raw["input32-build"],I.roles["stack-startup"].sha256,"bootstrap full guarded startup source");
  contains(raw["frozen-generator"],I.roles["hepta-contract"].sha256,"entropy renderer same frozen authoring contract");
  contains(raw["frozen-generator"],"names={n.name:'f'+str(i) for i,n in enumerate(nodes)}","whole authoring declaration order maps f0..f43");
  contains(raw["frozen-generator"],"b=LinkerBuilder(n,names,sigs,total);b.statements(n.body)","fixed linker authoring lowering entry");
  contains(raw["frozen-generator"],"(out/'linker.hepta').write_bytes(raw)","whole entropy HIA production path");
  for(const key of ["entropy-authoring","entropy-source","entropy-startup"])
    contains(raw["entropy-pins"],I.roles[key].sha256,"whole pinned entropy original "+key);
  function functions(text) {
    const ms=[...text.matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)];
    const map=Object.fromEntries(ms.map(m=>[m[1],m[0]]));
    need(ms.length===44 && Object.keys(map).length===44 &&
         [...text.matchAll(/^fn /gm)].length===44,"complete unique 44 HIA functions");
    return map;
  }
  const before=functions(raw["entropy-source"]);
  let derived={...before};
  const changes=[...raw["image16:source.py"].matchAll(/^\s*\("(f\d+)", "(v\d+)", (\d+), (\d+), "([^"]+)"\),$/gm)]
    .map(m=>({function:m[1],variable:m[2],original:m[3],replacement:m[4],purpose:m[5]}));
  eq(changes.map(x=>[x.function,x.variable,x.original,x.replacement]),[
    ["f0","v5","16777216","33554432"],["f0","v29","8388608","33554432"],
    ["f0","v205","8388608","16777216"],["f0","v223","8388608","16777216"],
    ["f0","v553","3145728","16777216"],["f0","v554","8388608","16777216"],
    ["f1","v938","8388608","16777216"],["f5","v555","3145728","16777216"],
    ["f5","v596","3145728","16777216"]
  ],"all nine exact fixed SSA literal changes");
  const instruction=(v,x)=>"  "+v+':u64 = const() {"value":'+x+"}\n";
  for(const row of changes) {
    const a=instruction(row.variable,row.original),b=instruction(row.variable,row.replacement);
    need(derived[row.function].split(a).length===2 && !derived[row.function].includes(b),"unique SSA before and absent after "+row.variable);
    derived[row.function]=derived[row.function].replace(a,b);
  }
  const changed=Object.keys(before).filter(n=>before[n]!==derived[n]);
  eq(changed,["f0","f1","f5"],"only three HIA functions changed");
  let final=raw["entropy-source"];
  for(const n of changed){need(final.split(before[n]).length===2,"one whole HIA body "+n);final=final.replace(before[n],derived[n]);}
  eq(final,raw["derived:hia"],"whole 307129-byte HIA derivation");
  eq(H.identity(final).sha256,lock.entropy_source_sha256,"derived HIA lock identity");
  const after=functions(final);
  eq(after,derived,"complete resulting function map");
  let inverse={...after};
  for(const row of [...changes].reverse()) {
    const a=instruction(row.variable,row.original),b=instruction(row.variable,row.replacement);
    need(inverse[row.function].split(b).length===2,"unique SSA inverse "+row.variable);
    inverse[row.function]=inverse[row.function].replace(b,a);
  }
  let restored=final;
  for(const n of changed){eq(inverse[n],before[n],"whole function inverse "+n);restored=restored.replace(after[n],inverse[n]);}
  eq(restored,raw["entropy-source"],"complete HIA inverse including envelope and order");
  const authorMatches=[...raw["entropy-authoring"].matchAll(/^def (\w+)\([^\n]*\n[\s\S]*?(?=^def |(?![\s\S]))/gm)];
  need(authorMatches.length===44,"complete 44 original authoring functions");
  const author=Object.fromEntries(authorMatches.map(m=>[m[1],m[0]]));
  const names=authorMatches.map(m=>m[1]);
  eq(names.slice(0,6),["link","objects","symbols","read_symbol","relocations","relocate_one"],"entry and object authoring indices");
  const functionFacts=[];
  for(let i=0;i<44;i++) {
    const name="f"+i;
    need(before[name] && after[name],"same whole function name "+name);
    eq(before[name].split("\n")[0],after[name].split("\n")[0],"same whole ABI header "+name);
    if(!changed.includes(name))eq(before[name],after[name],"unchanged complete function "+name);
    functionFacts.push({hia:name,authoring:names[i],before:H.identity(before[name]),after:H.identity(after[name]),authoring_identity:H.identity(author[names[i]]),changed:changed.includes(name)});
  }
  const bootstrap=deriveImage16Bootstrap(raw["input32-build"],raw["image16:build.py"]);
  need(bootstrap.changes.length===11,"complete eleven bootstrap source edits");
  eq(bootstrap.result,raw["derived:bootstrap"],"whole bootstrap derivation and inverse");
  const bootstrapChanges=bootstrap.changes.map(([purpose,before,after])=>({purpose,before,after,before_identity:H.identity(before),after_identity:H.identity(after)}));
  contains(raw["derived:bootstrap"],"old_prefix, _, _, _ = startup.filter_prefix(filter_generator, STACK_BYTES, 16 << 20, 8 << 20)","original bootstrap prefix remains original bounds");
  contains(raw["derived:bootstrap"],"prefix, hole, layout, prefix_authoring = startup.filter_prefix(filter_generator, STACK_BYTES, WORK_BYTES, INPUT_BYTES)","new tool filter gets declared 32 MiB workspace and IO");
  for(const line of [
    '_, obj = native("compile-bootstrap", compiler, boot)',
    'bridge, _ = native("link-bootstrap", old_linker, request(obj), True)',
    '_, obj = native("compile-entropy", compiler, wide_entropy)',
    '_, executable = native("link-entropy", bridge, request(obj), True)'
  ]) contains(raw["input32-build"],line,"old four-process recipe "+line),contains(raw["derived:bootstrap"],line,"unchanged four-process recipe "+line);
  contains(raw["derived:bootstrap"],'env={"PATH": ""}, timeout=120',"original tool environment and deadline");
  const templateStart=raw["hepta-filter"].indexOf("def template(");
  const templateEnd=raw["hepta-filter"].indexOf("\n\ndef source_program(",templateStart);
  need(templateStart>=0 && templateEnd>templateStart,"complete fixed template boundaries");
  const template=raw["hepta-filter"].slice(templateStart,templateEnd);
  const fs=raw["stack-startup"].slice(raw["stack-startup"].indexOf("def filter_prefix("));
  const old=fs.match(/    old = """([\s\S]*?)"""/),replacement=fs.match(/    new = """([\s\S]*?)"""/);
  need(old && replacement && template.split(old[1]).length===2,"whole guarded filter unique ABI substitution");
  const filter=template.replace(old[1],replacement[1]);
  eq(filter.replace(replacement[1],old[1]),template,"complete guarded filter inverse");
  eq(filter,raw["derived:filter"],"whole fixed 3085-byte guarded filter");
  for(const line of [
    "emit('83 f8 fe');branch('0f 84','space')",
    "emit('3d');word(output_bytes);branch('0f 87','invalid')",
    "for name,status in (('success',0),('invalid',2),('space',3),('io',4),('usage',64)):",
    "emit('44 8b 74 24 30')","emit('44 89 f0')"
  ]) contains(filter,line,"original real filter status/ABI route "+line);
  contains(fs,"namespace = dict(module.template.__globals__, WIRE_BYTES=io_bytes,","wire limit from actual caller");
  contains(fs,"prefix, hole = namespace['template'](output_bytes=io_bytes, workspace_bytes=workspace_bytes)","exact output/workspace caller fields");
  const limitsText=raw["observation:observer"].match(/^LIMITS = (\{[\s\S]*?\})/m);
  const originalLimitsText=raw["observation:original"].match(/^LIMITS = (\{[\s\S]*?\})/m);
  need(limitsText&&originalLimitsText,"whole literal limit maps");
  eq(limitsText[0],originalLimitsText[0],"all original fourteen builder limit literals unchanged");
  const limits=JSON.parse(limitsText[1]);
  need(Object.keys(limits).length===14,"original fourteen limit population");
  eq(limits,{source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:33554432,image_bytes:16777216,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096},"actual current fixed limits");
  contains(raw["observation:observer"],'LINKER = "'+I.target_native.sha256+'"',"observing builder uses original target");
  contains(raw["observation:original"],'LINKER = "'+I.target_native.sha256+'"',"original builder same exact target");
  const observerMain=raw["observation:observer"].slice(raw["observation:observer"].indexOf("def main("));
  const requiredOrder=[
   'view = inspector.inspect(raw, obj)',
   'report["units"][-1]["object_layout_observation"] = observe_object_layout(name, obj, view)',
   'budget = inspector.longest(views)',
   'require(budget["maximum_path_bytes"] <= LIMITS["stack_path_bytes"]',
   'request = b"HIACGS01" + struct.pack("<3Q", len(objects), 4, 0) + b"step"',
   'require(len(request) <= LIMITS["link_bytes"]',
   'image = run(linker, request, "link", out / "link.stdout")',
   'require(len(image) <= LIMITS["image_bytes"]'
  ];
  let cursor=-1;for(const needle of requiredOrder){const at=observerMain.indexOf(needle);need(at>cursor,"original physical order "+needle);cursor=at;}
  contains(observerMain,'require(process.returncode == 0 and not stderr, "native tool refused: " + label)',"child exit/stderr checked before output image gate");
  contains(observerMain,'cwd=out, env={"PATH": ""}, timeout=120)',"observed original process isolation and deadline");
  const blocks=fn=>Object.fromEntries([...fn.matchAll(/^block (b\d+)\([^\n]*\n[\s\S]*?(?=^block |^end\n)/gm)].map(m=>[m[1],m[0]]));
  const f0=blocks(after.f0),f1=blocks(after.f1);
  for(const needle of [
   'v935:u64 = select(v933,v934,v929)',
   'v937:u64 = call(v936,v926) {"function":"f11"}',
   'v938:u64 = const() {"value":16777216}',
   'v939:bool = compare.gt(v937,v938)',
   'v940:u64 = int.sub.wrap(v938,v937)',
   'v941:bool = compare.gt(v925,v940)',
   'v942:bool = bool.or(v939,v941)',
   'branch v942 b68(v911,v912)'
  ]) contains(f1.b67,needle,"complete fixed section-cap SSA "+needle);
  contains(f1.b68,'v981:u64 = const() {"value":0}',"section-cap returns zero");
  contains(f1.b68,'ret(v981)',"section-cap zero actual return");
  contains(f0.b24,'v187:u64 = call(v166,v168) {"function":"f1"}',"entry invokes real objects checker");
  contains(f0.b24,'branch v188 b25(v166,v167,v168)',"zero objects routes to invalid");
  contains(f0.b25,'v199:u64 = const() {"value":4294967295}',"section failure propagates exact invalid status");
  contains(f0.b25,'ret(v200)',"invalid u32 returned through fixed ABI");
  for(const [block,needle] of [
   ["b26",'v205:u64 = const() {"value":16777216}'],
   ["b27",'v223:u64 = const() {"value":16777216}'],
   ["b29",'v238:u64 = const() {"value":4294967294}'],
   ["b31",'const() {"value":4294967294}']
  ]) contains(f0[block],needle,"separate final extent/output no-space route "+block);
  const guardRows=[
    ["request","link",["if count == 0 or count > 64","if name != 4","if objects(s, w) == 0:"]],
    ["object-header","objects",["size < 64","uint(s, pos + 16, 8) != 4299030529","uint(s, pos + 58, 2) != 64"]],
    ["object-sections","objects",["count > 4096 - get(w, 8)","if kind != 8 and within(size, offset, extent) == 0:","if align > 4096 or (align & (align - 1)) != 0:"]],
    ["object-allocated","objects",["if (kind != 1 and kind != 8)","field = 40","field = 48","out = aligned(get(w, field), align)"]],
    ["canonical-layout","module_layout",["get(w, record + 24) != 9","module_section(s, table + 64, 1, 1, 6, 16, 0)","symbols != aligned(64 + text, 8)","get(w, record + 8) != stack + stack_bytes + 576"]],
    ["metadata-counts","module_layout",["count == 0 or count > 256 or functions < count or functions > 256","metadata_bytes != 64 + count * 256"]],
    ["metadata-ABI","module_signature_valid",["parameters > 16 or results > 3","effects & 18446744073709551600"]],
    ["external-ABI","module_links",["while j < 192:","uint(s, imported + j, 8) != uint(s, target + j, 8)"]],
    ["entry-ABI","module_entry",["uint(s, at + 16, 8) != 4","uint(s, at + 24, 8) != 2","uint(s, at + 32, 8) != 15"]],
    ["stack-header","stack_layout",["size != 64 + count * 64 + aligned(count * width, 8)","uint(s, at + 8, 8) != 1","uint(s, at + 40, 8) != width"]],
    ["stack-path","stack_unit_cost",["value > 8384512 or best > 8384512 - value","if color == 1:"]],
    ["machine-calls","stack_machine_calls",["if text_size > 1048576:","if stack_scan_function(s, w, get(w, 13391872 + i * 8), phase) == 0:","if byte(s, matrix + i) != byte(w, 13252608 + i):"]],
    ["relocation","relocate_one",["if kind != 2 and kind != 4 and kind != 10 and kind != 11:","if get(w, 32) >= 32768:","value > 2147483647 and value < 18446744071562067968"]]
  ];
  const guards=[];
  for(const [category,name,needles]of guardRows) {
    for(const needle of needles)contains(author[name],needle,"original full-source guard "+category+": "+needle);
    const index=names.indexOf(name);need(index>=0,"known fixed authoring/HIA ordinal "+name);
    guards.push({category,authoring:name,hia:"f"+index,authoring_identity:H.identity(author[name]),derived_hia_identity:H.identity(after["f"+index]),source_anchors:needles});
  }
  need(coldDecoded.unsafe_integer_lexemes.length===0,"historical report has no rounded integer tokens");
  need(cold.status==="PASS_IMAGE16_COMPLETE_COLD_TOOL_BYTE_IDENTITY","historical whole report status retained as reported");
  eq(cold.native,I.target_native,"historical cold pair native descriptor");
  need(cold.compared_files===440&&Object.keys(cold.compared_artifacts).length===440,"whole report contains 440 descriptors");
  for(const side of ["first","second"]) {
    eq(cold[side].native,I.target_native,"reported native descriptor "+side);
    need(cold[side].process_count===4&&cold[side].input_count===415,"reported four-process/415-input count "+side);
    eq(cold[side].artifacts,cold.compared_artifacts,"all 440 reported artifact descriptors "+side);
    need(cold[side].complete_bootstrap_inverse===true&&cold[side].complete_source_inverse===true,"historical inverse flags "+side);
  }
  const two=p=>({bytes:p.bytes,sha256:p.sha256});
  for(const [path,wholeRole]of [["linker.hepta","derived:hia"],["compile-entropy/input.bin","derived:hia"],["derived-build.py","derived:bootstrap"],["bootstrap-startup-authoring.txt","derived:filter"]]) {
    eq(cold.compared_artifacts[path],two(H.identity(raw[wholeRole])),"whole reproduced source bound to historical compilation descriptor "+path);
  }
  for(const path of ["generator-session-linker-image16","link-entropy/stdout.bin","link-entropy/tool"])
    eq(cold.compared_artifacts[path],I.target_native,"exact historical final tool descriptor "+path);
  for(const prefix of ["compile-bootstrap","link-bootstrap","compile-entropy","link-entropy"]) {
    eq(cold.compared_artifacts[prefix+"/stderr.bin"],{bytes:0,sha256:H.identity("").sha256},"reported complete empty original stream "+prefix);
    const product=prefix.startsWith("compile")?"object.o":"tool";
    eq(cold.compared_artifacts[prefix+"/stdout.bin"],cold.compared_artifacts[prefix+"/"+product],"reported stdout equals product descriptor "+prefix);
  }
  eq(capacity.new_linker,I.target_native,"historical capacity metadata targets same tool");
  eq(capacity.bound_reports["build/linker-image16-cold-pair-v1.json"],two(I.roles["report:cold-pair.json"]),"historical metadata binds complete cold report");
  for(const key of ["image16:build.py","image16:source.py","image16:native-lock.json","image16:cold_pair.py"]) {
    const orig=I.fixed_origin_paths.find(x=>x.key===key);
    eq(capacity.admission_producer_sources[orig.path],two(orig),"reported producer identity "+key);
    eq(sourceChecks.files[orig.path],two(orig),"reported source-check identity "+key);
  }
  const observedFields=[
    ["whole-object-ELF-header",["object","header","header_prefix_hex"],["f1"],"Header and declared bounds can be compared from complete observation values; payload bytes are not recreated."],
    ["section-header-and-capacity",["section_headers","allocated_sections"],["f1","f11"],"Recompute ordered allocation using exact decimal u64 and alignment. Do not sum raw object sizes or use a pre-assumed executable size."],
    ["canonical-layout-and-header-counts",["canonical_metadata","canonical_stack"],["f20","f32"],"Complete declared headers and section extents are available. Interface records, matrix rows and code bytes are not supplied by header summaries."],
    ["pre-link-stack-check",["fixed_stack_inspector","stack"],["f33","f34","f42"],"The builder separately checks the inspector result. Header/hash correspondence alone cannot independently prove instruction/call-graph validation."],
    ["original-tool-status",["processes","status","error"],["f0"],"Exit and stderr report the real child gate; exit2 is shared by multiple linker rejection causes."],
    ["payload-only-conditions",["file_payload_sha256"],["f2","f4","f5","f21","f22","f23","f24","f26","f27","f28","f29","f30","f31","f35","f36","f37","f38","f39","f40","f41","f42","f43"],"Hashes bind whole sections but do not expose or reconstruct their symbols, signatures, relocations, stack rows or machine bytes."]
  ];
  for(const [,fields]of observedFields)for(const field of fields)contains(raw["observation:observer"],'"'+field+'"',"real observer field "+field);
  const critical=[
    ["f1","b67",f1.b67],["f1","b68",f1.b68],["f0","b24",f0.b24],["f0","b25",f0.b25],
    ["f0","b26",f0.b26],["f0","b27",f0.b27],["f0","b28",f0.b28],["f0","b29",f0.b29],["f0","b30",f0.b30],["f0","b31",f0.b31]
  ].map(([fn,block,body])=>({function:fn,block,identity:H.identity(body),body}));
  const report={
    schema:"heptatorch.fixed-image16-linker-source-provenance.finding.v1",
    status:"PASS_FIXED_SOURCE_RECIPE_AND_REJECTION_ROUTE_REVIEW",
    input:options.input,checks:checks.length,whole_read:{files:whole.length,bytes:whole.reduce((n,p)=>n+p.bytes,0),identities:whole},
    target_native:I.target_native,
    source_locator:{snapshot:I.source_snapshot,upstream:I.origin_source_contract,selected_original_paths:I.fixed_origin_paths.map(x=>({repository:x.repository,commit:x.commit,path:x.path,...id(x)})),upstream_original_paths:I.upstream_origin_paths.map(x=>({repository:x.repository,commit:x.commit,path:x.path,...id(x)}))},
    source_derivation:{complete_source_before:I.roles["entropy-source"],complete_source_after:I.derived.hia,functions:44,changed_functions:changed,unchanged_complete_functions:41,whole_source_inverse:true,whole_ABI_headers_unchanged:true,nine_changes:changes,all_function_identities:functionFacts,bitmap_interval:[16777216,33554432],inherited_workspace_interval:[0,16777216]},
    bootstrap_derivation:{before:I.roles["input32-build"],after:I.derived.bootstrap,whole_inverse:true,edits:bootstrapChanges,original_native_process_recipe_unchanged:true},
    filter_derivation:{original:I.roles["hepta-filter"],guarded_startup:I.roles["stack-startup"],derived:I.derived.filter,whole_template_inverse:true,full_original_template:template,one_original_call_block:old[1],one_guarded_call_block:replacement[1],status_map:{success:0,invalid:2,space:3,io:4,usage:64},actual_filter_io_bytes:33554432,actual_filter_workspace_bytes:33554432},
    historical_provenance:{whole_cold_report:I.roles["report:cold-pair.json"],reported_status:cold.status,reported_processes_each:4,reported_inputs_each:415,reported_artifacts:440,all_descriptor_maps_equal:true,reproduced_HIA_bootstrap_and_filter_match_report:true,compile_and_link_descriptors:Object.fromEntries(Object.entries(cold.compared_artifacts).filter(([k])=>!k.startsWith("input-snapshots/"))),whole_native_binary_or_440_raw_artifacts_reread:false,qualification_claim:"The complete historical report and content lock bind the exact recipe to the 450560-byte native identity. This review does not re-execute that recipe or independently re-read its 440 raw artifacts."},
    rejection_routes:{
      section_accumulation:{condition:"For an allocated section, out=aligned(cursor,alignment); out>16777216 OR extent>16777216-out.",source:"f1 b67/b68",intermediate_u64:"0",entry_u32:"4294967295",filter_exit:2},
      final_data_or_output:{condition:"Aligned final nonwritable extent/data exceeds the 16 MiB image domain, writable extent exceeds remaining capacity, or output buffer is shorter than total.",source:"f0 b26..b31",entry_u32:"4294967294",filter_exit:3},
      implication:"Exit2 cannot exclude an Image16 section-accumulation capacity rejection. It also does not identify that rejection as the observed cause.",
      critical_complete_blocks:critical,other_source_guard_families:guards
    },
    observation_mapping:observedFields.map(([category,fields,functions,boundary])=>({category,fields,functions,boundary})),
    conditional_canonical_layout:{requires:"All original nine-section module-layout predicates must hold; only section1 is allocated, flags6 and alignment16. Objects remain in the original request order.",initial_nonwritable_cursor:"4096",per_object:"out=align(cursor,16); check the original f1 bound; cursor=out+text_size",final_image:"align(cursor,4096) when writable allocation remains zero",actual_image_or_capacity_calculated:false},
    unchanged_builder_limits:limits,
    limitations:I.limitations,
    independent_followup:true,previous_diagnostic_reader_or_input_modified:false,
    assertion_labels:checks
  };
  return report;
}
function deriveImage16Bootstrap(original, builder) {
 const start=original.indexOf("        old = b'  v29:u64 = const()");
 const stop=original.indexOf('        (out / "bootstrap-authoring.txt")',start);
 if(start<0||stop<=start)throw Error("complete entropy block");
 const entropy=original.slice(start,stop);
 const anchor="    changes = [\n", tail="    ]\n    derived = original\n";
 const lo=builder.indexOf(anchor), hi=builder.indexOf(tail,lo);
 if(lo<0||hi<lo||builder.indexOf(anchor,lo+1)!==-1)throw Error("unique fixed changes list");
 const source="["+builder.slice(lo+anchor.length,hi)+"]";
 let p=0;
 const space=()=>{while(/\s/.test(source[p]||"")&&p<source.length)p++;};
 const token=c=>{space();if(source[p]!==c)throw Error("expected "+c+" at "+p);p++;};
 function quoted(){space();const q=source[p++];if(q!=="'"&&q!=='"')throw Error("Python string expected");let out="";
  while(p<source.length){const c=source[p++];if(c===q)return out;if(c!=="\\"){out+=c;continue;}
   const e=source[p++];const escapes={n:"\n",r:"\r",t:"\t","\\":"\\","'":"'",'"':'"'};
   if(!Object.prototype.hasOwnProperty.call(escapes,e))throw Error("unsupported literal escape "+e);out+=escapes[e];
  }throw Error("unterminated literal");
 }
 function value(){space();if(source.startsWith("entropy_block",p)){p+="entropy_block".length;return entropy;}
  let out="",seen=false;while(true){space();if(source[p]!=="'"&&source[p]!=='"')break;seen=true;out+=quoted();}
  if(!seen)throw Error("only literal strings and fixed entropy_block");return out;
 }
 const changes=[];token("[");while(true){space();if(source[p]==="]"){p++;break;}token("(");const row=[value()];token(",");row.push(value());token(",");row.push(value());token(")");token(",");changes.push(row);}
 space();if(p!==source.length||changes.length!==11)throw Error("complete eleven edits");
 let result=original;
 for(const [label,before,after]of changes){if(!before||result.split(before).length!==2)throw Error("one forward "+label);result=result.replace(before,after);}
 let reverse=result;for(const [label,before,after]of [...changes].reverse()){if(!after||reverse.split(after).length!==2)throw Error("one inverse "+label);reverse=reverse.replace(after,before);}
 if(reverse!==original)throw Error("complete bootstrap inverse");
 return {result,changes};
}
return reviewFixedImage16LinkerProvenance;