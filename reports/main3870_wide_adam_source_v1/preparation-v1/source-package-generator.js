function generateWideAdam3870SourcePackage(input, identity) {
"use strict";
const checks=[];
function need(ok,label){if(!ok)throw new Error(label);checks.push(label);}
const pin=x=>({bytes:x.bytes,sha256:x.sha256});
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const encode=x=>JSON.stringify(x,null,2)+"\n";
const source={bytes:12638503,sha256:"a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d"};
const parent={bytes:12195074,sha256:"c55d5622e9b5c7ff249b8f254175187d34876fec56748a888859d60cc11e2d53"};
const owner={bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"};
const rng={bytes:23515,sha256:"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"};
need(input.base.length===97,"all97 complete frozen production inputs");
need(new Set(input.base.map(x=>x.path)).size===97,"unique relative source inputs");
for(const row of input.base){need(/^[A-Za-z0-9_.\/-]+$/.test(row.path)&&!row.path.startsWith("/")&&!row.path.split("/").includes(".."),"canonical "+row.path);need(/^[0-9a-f]{40}$/.test(row.blob_sha)&&Number.isSafeInteger(row.bytes)&&row.bytes>0&&/^[0-9a-f]{64}$/.test(row.sha256),"whole immutable "+row.path);}
const by=Object.fromEntries(input.base.map(x=>[x.path,x]));
need(same(pin(by["owners.hepta"]),owner)&&same(pin(by["rng03.hepta"]),rng),"unchanged original Owner and RNG");
need(same(pin(by["units/owners.hepta"]),owner)&&same(pin(by["units/rng03.hepta"]),rng),"same support bytes in partition");
need(same(identity(input.manifest_raw),input.manifest_identity),"whole original emitted manifest");
const manifest=JSON.parse(input.manifest_raw);
need(manifest.units.length===63&&manifest.runtime.sha256===source.sha256&&manifest.runtime.functions===3870,"actual complete manifest63 and source");
for(const row of manifest.units)need(by[row.path]&&by[row.path].sha256===row.sha256,"complete frozen emitted "+row.name);
need(input.parts.length===5&&input.parts.reduce((n,p)=>n+p.bytes,0)===source.bytes,"all five complete source parts");
let at=0;for(const p of input.parts){need(p.offset===at&&same(pin(p),pin(by["source/aggregate.part-"+p.ordinal+".hepta"])),"ordered whole source interval "+p.ordinal);at+=p.bytes;}
need(input.qualified_native_image===null&&input.native_executed===false&&input.Python_executed===false,"unexecuted qualifications remain explicit");
const readme=[
"# Current c55d to wide Adam3870 — source component",
"",
"This independent package adds the existing main wide-option implementation to the fixed c55d3777 lineage. The previous3777 and Adam16 gates are unchanged. No native image or runtime qualification is transferred.",
"",
"## Exact source and derivation",
"",
"Parent:12195074 bytes / "+parent.sha256+".",
"Result:12638503 bytes / "+source.sha256+";3870 core functions.",
"Six complete stages change20 original bodies and add93 functions;3757 other bodies and all3777 original ABIs remain byte-identical. Every stage carries complete before/after bodies and global/coordinate inverses. The corrected multiply-before-divide Adam/AMSGrad tails are retained.",
"",
"HTOPT064 retains its original persistence behavior. HTOPT065 adds wide options with F64 parameters. HTOPT066 adds F32/F64 STEP72; options71..79, state/geometry/serialization and existing fallback paths remain explicit. The current entry aliases are rebased from this c55d lineage. The obsolete65 Storage fork is not installed.",
"",
"The unchanged26483-byte Owner has21 imports; both retained/Saved6 preparation paths require opcode57, so optimizerSTEP72 does not select them. No general claim is made that every wide-protocol backward frame is outside those paths.",
"",
"## Source evidence and actual limits",
"",
"The complete hosted source review performed307860 typed-call/CFG/SSA/Owner checks. Full original emission/reparse verified63 objects:61 core plus RNG and Owner,3898 definitions,3881 exports,5842 imports and43366 calls. Maximum group:65 functions,3597 instructions,990 blocks,256 signatures and318986 source bytes. Original64-object and all native limits are unchanged.",
"",
"The actual source prediction is39504 external calls. The old strict global32768 prediction remains false. Native ELF relocation counts, object sizes, stack paths, the streamed linker and the new image must be measured separately.",
"",
"## Executable CPython source admission",
"",
"Run under CPython3.12 with -I -S -B:",
"",
"    python3.12 -I -S -B prepare.py --producer-root <fixed-repository> --output <fresh-directory-outside-repository>",
"",
"prepare.py reads the five exact published c55d parent parts, invokes compose.py, emits every frozen unit through partition.py, and invokes the unchanged build_portable.py with --check-only. It starts no compiler, linker, native executable, HIA VM or Torch process. This Python path has not yet executed at publication preparation time.",
"",
"compose.py keeps complete source-admission.json and deterministic lossless900000-byte parts. prepare.py likewise retains its complete report and ordered parts. Failure records and original statuses remain visible; a source PASS does not imply numerical or runtime PASS.",
"",
"## Preserved fixture boundaries",
"",
"The original48-case mixed/F32 and8-case F64 fixtures, original426 option-boundary workload and independent oracle source, fixed Torch Adam source and licenses are included verbatim. The426 defaults function belongs to the standalone two-function options harness; it is not falsely advertised as a public runtime export. Their previous results are historical, not this image's results.",
"",
"Public snapshot coverage is the original12 fields; the historical reference archives carry14. All zero-tolerance/signed-zero rules, case objects and original resource conditions remain intact. The four original math-versus-platform power differences remain in fixtures/pow/prior-four-platform-differences.json; no difference is hidden or normalized.",
"",
"Native/Python/Torch/VM execution and current-image fixture qualification remain HOLD. The source package and preflight workflow use their own exact inputs, not old matrix467 global pins.",
""
].join("\n");
const index={schema:"heptatorch.current3870-wide-adam.whole-source-index.v1",source,functions:3870,parent,parent_publication:input.parent_publication,donor_publication:input.donor_publication,parts:input.parts.map(p=>({ordinal:p.ordinal,offset:p.offset,path:"source/aggregate.part-"+p.ordinal+".hepta",...pin(p),blob_sha:p.blob_sha})),Owner_source:owner,RNG_source:rng,construction:input.construction,complete_source_review:input.review,complete_emission:input.emission,source_only:true,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,native_image:null,qualification:"HOLD"};
const scope={schema:"heptatorch.current3870-wide-adam.fixture-source-scope.v1",donor_publication:input.donor_publication,files:Object.fromEntries(input.base.filter(r=>r.path.startsWith("fixtures/")).map(r=>[r.path,pin(r)])),current_source:source,source_only:true,fixture_objects_changed:false,qualification_transferred:false,public_fields:12,archived_reference_fields:14,public48:{cases:48,cycles:384,snapshots:9312,protocol:"HTOPT066",executed_on_current_image:false},public8:{cases:8,cycles:64,snapshots:1552,protocol:"HTOPT065",executed_on_current_image:false},options426:{option_cases:280,defaults_cases:146,whole_unsigned64_JSON_tokens_preserved:true,scope:"standalone original two-function options harness; no claim that defaults_valid is a runtime export",executed_on_current_image:false},historical_pow_differences:{cases:[687,1042,1390,2551],complete_original_payload_retained:true,not_waived:true},fixed_Torch_source_present:true,fixed_Torch_environment_received:false,fresh_Torch_executed:false,qualification:"HOLD"};
const files={"README.md":readme,"source-index.json":encode(index),"fixtures/scope.json":encode(scope),"manifest.json":input.manifest_raw};
const all={...Object.fromEntries(input.base.map(r=>[r.path,pin(r)])),...Object.fromEntries(Object.entries(files).map(([n,r])=>[n,identity(r)]))};
files["source-lock.json"]=encode({schema:"heptatorch.current-c55d-wide-adam.source-lock.v1",source,parent,Owner_source:owner,RNG_source:rng,files:Object.fromEntries(Object.entries(all).sort((a,b)=>a[0].localeCompare(b[0]))),native_executed:false,Python_executed:false,qualification:"HOLD"});
need(Object.keys(all).length===101,"complete101 locked files plus lock");
return {files,report:{schema:"heptatorch.current3870-wide-adam.source-package-generation.v1",status:"PASS_COMPLETE_SOURCE_PACKAGE_GENERATION_ONLY",checks:checks.length,complete_checks:checks,source,parent,base_files:97,new_files:5,total_files:102,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"}};
}