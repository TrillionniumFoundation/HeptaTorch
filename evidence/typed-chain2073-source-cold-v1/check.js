(function check2073Package(I,h) {
 const need=(ok,m)=>{if(!ok)throw Error(m)}, pin=s=>{const b=h.utf8(s);return {bytes:b.length,sha256:h.sha256(b),git_blob_sha1:h.gitBlob(b)}};
 const canon=v=>JSON.stringify(v&&typeof v==="object"?(Array.isArray(v)?v.map(x=>JSON.parse(canon(x))):Object.fromEntries(Object.keys(v).sort().map(k=>[k,JSON.parse(canon(v[k]))]))):v);
 const eq=(a,b,m)=>need(canon(a)===canon(b),m);
 const plain=p=>Object.fromEntries(["bytes","sha256","git_blob_sha1"].map(k=>[k,p[k]]));
 const applied=(before,edits)=>{let x=before;for(const e of edits){need(x.split(e.before).length-1===e.count,"forward edit count");x=x.split(e.before).join(e.after);}return x};
 const inverse=(after,edits)=>{let x=after;for(const e of [...edits].reverse()){need(x.split(e.after).length-1===e.count,"reverse edit count");x=x.split(e.after).join(e.before);}return x};
 const fn=(s,n)=>{const a=s.indexOf("def "+n+"(");need(a>=0,"Python function "+n);let b=s.indexOf("\ndef ",a+1),c=s.indexOf("\nif __name__",a+1);if(b<0||(c>=0&&c<b))b=c;if(b<0)b=s.length;return s.slice(a,b)};
 need(Object.keys(I.inputs).length===28 && Object.keys(I.utf8_inputs).length===27,"28 inputs/27 complete UTF8");
 for(const [p,r] of Object.entries(I.utf8_inputs)){eq(pin(r.text),plain(r),"whole input "+p);eq(plain(r),I.inputs[p],"frozen input "+p);}
 need(Object.keys(I.new_files).length===7,"all7 new publication files");
 for(const [p,r] of Object.entries(I.new_files)){eq(pin(r.text),plain(r),"new file "+p);need(r.actual_git===r.git_blob_sha1 && r.full_readback===true,"actual creation/full fetch "+p);}
 const B="tools/ci/typed_chain2073_cold_v1/",P="tools/current_runtime/typed_view_chain218_v1/";
 const build=I.new_files[B+"build.py"].text,source=I.new_files[B+"source.py"].text,pair=I.new_files[B+"pair.py"].text;
 eq(build,I.derivations.build.after.text,"whole new build");eq(applied(I.derivations.build.before.text,I.derivations.build.edits),build,"build forward");eq(inverse(build,I.derivations.build.edits),I.derivations.build.before.text,"build inverse");
 need(I.derivations.build.edits.length===8 && I.derivations.build.retained_helpers.length===11,"build edit/helper populations");
 for(const n of I.derivations.build.retained_helpers)eq(fn(build,n),fn(I.derivations.build.before.text,n),"whole unchanged helper "+n);
 for(const s of [source,pair])for(const n of ["need","pin","signature","read","canonical_file","write_new","json_bytes","dump_new","load_pinned"])eq(fn(s,n),fn(build,n),"whole source/pair primitive "+n);
 const reader=I.new_files[B+"artifacts38.py"].text,rd=I.derivations.reader;
 eq(applied(rd.before,rd.edits),reader,"reader forward");eq(inverse(reader,rd.edits),rd.before,"reader reverse");
 const sourcePin=plain(I.new_files[B+"source.py"]), buildPin=plain(I.new_files[B+"build.py"]);
 for(const s of [source,pair]){const m=/BUILD_PIN = (\{[\s\S]*?\n\})/.exec(s);need(m,"build literal pin");eq(JSON.parse(m[1]),buildPin,"bound entire build helper");}
 eq(JSON.parse(/SOURCE_PIN = (\{[\s\S]*?\n\})/.exec(pair)[1]),sourcePin,"bound entire formal SOURCE helper");
 const parent=I.utf8_inputs["tools/current_runtime/transpose_copy168_bool2044_v1/aggregate.hepta"].text,candidate=I.utf8_inputs[P+"aggregate.hepta"].text;
 const product=JSON.parse(I.utf8_inputs[P+"source-contract.json"].text), inv=JSON.parse(I.utf8_inputs[P+"whole-inverse.json"].text);
 eq(pin(parent),product.parent,"complete actual parent");eq(pin(candidate),product.candidate,"complete actual candidate");
 need(Object.values(product.actual).every(x=>x===null),"inactive original product qualifications remain null");
 function bodies(s){
  const r=new Map(), sig=new Map(), header=/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(s);need(header,"aggregate header");
  let at=header[0].length;
  while(at<s.length){const m=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([A-Za-z_][A-Za-z_0-9]*)\)\n/.exec(s.slice(at));need(m,"entire aggregate header");
   const end=s.indexOf("\nend\n",at+m[0].length);need(end>=0&&!r.has(m[1]),"unique complete body");
   const body=s.slice(at,end+5),params=m[2]?m[2].split(","):[],results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(",").sort():[];
   need(params.length<=16 && results.length<=3 && new Set(effects).size===effects.length,"original ABI limits");
   need(params.every(x=>/^[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*$/.test(x)),"full typed declaration");
   const blocks=[...body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm)];need(blocks.length>0&&blocks.length<=256&&blocks.every(x=>!x[1]||x[1].split(",").length<=16),"full block parameter limits");
   r.set(m[1],body);sig.set(m[1],[params.map(x=>x.split(":")[1]),results,effects]);at=end+5;
  }
  need(at===s.length,"all source bytes consumed");return {r,sig,header:header[0],names:[...r.keys()]};
 }
 const a=bodies(parent),b=bodies(candidate);need(a.names.length===2044&&b.names.length===2073,"whole function populations");
 eq(a.header,inv.header,"fixed original header");eq(a.names,inv.order,"whole parent order");eq(b.names.slice(0,2044),a.names,"retained complete function order");eq(b.names.slice(2044),inv.added_order,"all29 added ordering");
 const changed=a.names.filter(n=>a.r.get(n)!==b.r.get(n)),unchanged=a.names.filter(n=>a.r.get(n)===b.r.get(n));
 eq([...changed].sort(),["command","tensor_row_release","u1542_rankn_adview_descriptor_valid","u1542_rankn_adview_public_state_valid"].sort(),"only4 replacements");
 for(const n of a.names)eq(a.sig.get(n),b.sig.get(n),"all2044 original ABI declarations");
 for(const r of inv.replaced){eq(a.r.get(r.name),r.before,"whole replacement preimage");eq(b.r.get(r.name),r.after,"whole replacement postimage");eq(pin(r.before),r.before_pin,"replacement before pin");eq(pin(r.after),r.after_pin,"replacement after pin");}
 need(inv.replaced.length===4&&inv.added.length===29&&inv.unchanged.length===2040,"explicit complete inverse populations");
 for(const r of inv.added){eq(b.r.get(r.name),r.text,"whole addition");eq(pin(r.text),r.pin,"added body identity");}
 eq(inv.unchanged.map(r=>r.name),unchanged,"complete unchanged census");
 for(const r of inv.unchanged)eq(pin(a.r.get(r.name)),plain(r),"whole retained body identity");
 eq(inv.protected,product.protected,"whole protected census");
 for(const r of product.protected){need(a.r.get(r.name)===b.r.get(r.name),"protected body unchanged");eq(pin(b.r.get(r.name)),plain(r),"protected body pin");}
 for(const n of changed){const alias="tad218_previous_"+n;eq(a.r.get(n).replace("fn "+n+"(","fn "+alias+"("),b.r.get(alias),"whole explicit fallback body");}
 eq([...Object.keys(product.functions_full_identity)].sort(),[...changed,...inv.added_order].sort(),"33 full changed/addition identity set");
 for(const [n,p] of Object.entries(product.functions_full_identity))eq(pin(b.r.get(n)),p,"full33 contract pin "+n);
 const restored=a.header+a.names.map(n=>changed.includes(n)?a.r.get(n):b.r.get(n)).join("");
 const composed=a.header+a.names.map(n=>changed.includes(n)?b.r.get(n):a.r.get(n)).join("")+inv.added_order.map(n=>b.r.get(n)).join("");
 eq(restored,parent,"entire parent restored");eq(composed,candidate,"entire candidate recomposed");
 need((candidate.match(/^block /gm)||[]).length===22659 && (candidate.match(/ = /g)||[]).length===88990,"actual whole2073 syntax counts");
 const fullNew=eval(I.partition_port)(candidate,I.utf8_inputs["tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"].text,I.utf8_inputs["tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"].text,"typed_chain2073_v1",h);
 const expected=JSON.parse(I.new_files[B+"expected-partition.json"].text);
 eq(fullNew.manifest,expected.manifest,"new formal partition predicted manifest reproduction");
 eq(fullNew.units.map(r=>({name:r.name,...pin(r.text)})),expected.units,"all38 complete generated unit identities");
 need(fullNew.summary.units===38&&fullNew.summary.core_units===36&&fullNew.summary.global_exports===2084,"new bounded partition");
 need(I.parent_replay.all37_actual_unit_bodies_matched===true && I.parent_replay.actual_pair==="eaf55b33db4ef86795bafb8d8ff90a31117d1dea","earlier full actual parent replay");
 const wg=eval("("+I.workflow_generator+")")(I.workflow_parent,I.inputs),wf=I.new_files[".github/workflows/typed-chain2073-source-cold.yml"].text;
 eq(wg.value,wf,"entire workflow regenerated");eq(wg.edits,I.derivations.workflow.edits,"all workflow transformations");
 eq(inverse(wf,wg.edits),I.workflow_parent,"complete workflow inverse");
 need(wg.paths.length===29&&new Set(wg.paths).size===29&&!wf.includes("workflow_dispatch:"),"finite29-path push only");
 need(wf.includes("branches: [codex/hia-native-20261210-closure]") && wf.includes("timeout-minutes: 90") && wf.includes("cancel-in-progress: false"),"fixed branch and original scheduling");
 for(const script of ["source.py","build.py","pair.py"])need(wf.includes('python3.12 -I -S -B "$GITHUB_WORKSPACE/'+B+script+'"'),"absolute frozen entry path "+script);
 need((wf.match(/--output "\$RUNNER_TEMP\/typed-chain2073-source-cold-ci\/(first|second)"/g)||[]).length===2,"two exact fresh build roots");
 need(source.includes("len(output_records) == 41")&&source.includes("formal_original_python_parser_executed=True")&&source.includes("formal_original_python_partition_executed=True"),"explicit actual formal SOURCE output gates");
 need(pair.includes("len(source_input_paths) == 23")&&pair.includes("len(source_generated) == 44")&&pair.includes("len(source_report['complete_output_inventory']) == 47")&&pair.includes("len(input_paths) == 64"),"complete declared source/cold inventory interfaces");
 need(pair.includes("samefile(p, q)")&&pair.includes("pair['compared_files'] == 120")&&pair.includes("build.validate_new_build(")&&pair.includes("stage_record("),"complete independent reader and supervisor rebind");
 need(build.includes("len(expected_inputs) == 44")&&build.includes("len(binding['artifacts']) == 120")&&build.includes("report['units_planned'] == len(report['units']) == 38")&&build.includes("len(report['processes']) == 39"),"actual complete38/39/44/120 build interface");
 for(const name of ["PROCESS_LIMITS","BACKEND_LIMITS"]){const old=I.derivations.build.before.text;const begin=old.indexOf(name+" = "),end=old.indexOf("\n",old.indexOf(")",begin))+1;need(build.includes(old.slice(begin,end)),"original entire resource declaration "+name);}
 const originalReader=I.utf8_inputs["tests/native_extensions_v3/cold_pair.py"].text;
 let derived=originalReader;const changes=[
 ['report["units_planned"] == 36','report["units_planned"] == 38',1],
 ['"complete fresh declared-profile, 36-unit native build receipt"','"complete fresh declared-profile, 38-unit native build receipt"',1],
 ['range(34)','range(36)',1],['len(report["processes"]) == 37','len(report["processes"]) == 39',1],
 ['struct.pack("<3Q", 36, 4, 0)','struct.pack("<3Q", 38, 4, 0)',1],['units=36','units=38',2]];
 for(const [from,to,count] of changes){need(derived.split(from).length-1===count,"original reader literal count");derived=derived.split(from).join(to);}
 let reverse=derived;for(const [from,to,count]of [...changes].reverse()){need(reverse.split(to).length-1===count,"reader inverse literal count");reverse=reverse.split(to).join(from);}eq(reverse,originalReader,"entire original36 reader recovered");
 for(const text of [build,source,pair,reader])need(!/__debug__[A-Za-z0-9_]/.test(text),"no merged debug keyword");
 return {schema:"heptatorch.typed-chain2073.final-source-static-review.v1",status:"PASS_COMPLETE_SOURCE_AND_INVERSES_JS_ONLY",
 input_files:28,whole_UTF8_inputs:27,new_files:7,workflow_paths:29,Python_AST_planned:13,Python_AST_executed:false,
 build_edits:8,unchanged_build_helpers:11,original_primitives_in_SOURCE_and_pair:9,reader_edits:rd.edits.length,workflow_edits:wg.edits.length,
 source:pin(candidate),parent:pin(parent),functions:2073,changed:4,added:29,unchanged:2040,original_ABIs:2044,
 protected_functions:product.protected.length,complete_parent_inverse:true,complete_candidate_forward:true,
 full_new_partition_JS_reproduction:{functions:2073,blocks:22659,instructions:88990,core_units:36,units:38,global_exports:2084,maximum_unit_bytes:fullNew.summary.max_unit_bytes,maximum_unit_blocks:fullNew.summary.max_unit_blocks,maximum_unit_instructions:fullNew.summary.max_unit_instructions,maximum_unit_signatures:fullNew.summary.max_unit_signatures},
 planned_tool_processes_per_build:39,planned_artifacts:120,planned_builder_inputs:44,planned_controller_inputs:64,planned_SOURCE_inputs:23,planned_SOURCE_outputs_before_report:47,
 full_derived_reader:pin(derived),preserved_original36_reader:pin(originalReader),resource_limits_unchanged:true,
 formal_Python_parser_executed:false,compiler_executed:false,ELF:null,native:null,ROOT_ref_or_H_changed:false};
})