function deriveTypedPermuteSourceWorkflow(I,B,H){
const checks=[];function need(v,m){if(!v)throw Error(m);checks.push(m);}const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);const id=(raw,p)=>{const a=H.identity(raw);return["blob_sha","bytes","sha256"].every(k=>a[k]===p[k]);};
need(I.schema==="heptatorch.typed-permute-noad.source-workflow-construction-input.v1","fixed input schema");
need(I.donor.blob_sha==="d32470a14f3b7f5ec0ab53b7dc372cdf53acab57","exact published donor");
need(I.source_files.length===11&&new Set(I.source_files.map(p=>p.path)).size===11,"eleven source files");
for(const p of[I.donor,...I.source_files])need(typeof B[p.blob_sha]==="string"&&id(B[p.blob_sha],p),"whole input "+p.path);
const declarationRaw=JSON.stringify(I.declaration,null,2)+"\n";need(id(declarationRaw,I.declaration_pin)&&same(I.declaration.files,I.source_files),"whole declaration binding");
need(I.declaration.expected_controls===26&&I.declaration.expected_negative_controls===18&&I.declaration.expected_complete_function_examinations===260,"fixed SOURCE scope");
const checker=I.source_files.find(p=>p.role==="checker"),checkerRaw=B[checker.blob_sha];
const pm=checkerRaw.match(/^PINS = json.loads\((".*")\)$/m);need(!!pm&&same(JSON.parse(JSON.parse(pm[1])),I.source_files.filter(p=>p.role!=="checker")),"checker ten exact source inputs");
let raw=B[I.donor.blob_sha],before=raw;need(/^[\x00-\x7f]*$/.test(raw)&&I.literal_edits.length===60,"60 ASCII byte edits");
for(const[i,e]of I.literal_edits.entries()){const at=e.offset_in_current_before_bytes;need(raw.slice(at,at+e.before.length)===e.before,"forward "+i);raw=raw.slice(0,at)+e.after+raw.slice(at+e.before.length);}
need(id(raw,I.workflow_pin),"whole output identity");let restored=raw;
for(let i=I.literal_edits.length-1;i>=0;i--){const e=I.literal_edits[i],at=e.offset_in_current_before_bytes;need(restored.slice(at,at+e.after.length)===e.after,"inverse "+i);restored=restored.slice(0,at)+e.before+restored.slice(at+e.after.length);}need(restored===before,"whole original restored");
const m=raw.match(/^          pins=json.loads\((".*")\)$/m);need(!!m&&same(JSON.parse(JSON.parse(m[1])),[I.declaration_pin,...I.source_files]),"twelve exact workflow inputs");
const paths=raw.slice(raw.indexOf("    paths:\n"),raw.indexOf("  workflow_dispatch: {}")).split("\n").filter(x=>x.startsWith("      - ")).map(x=>x.slice(8));need(same(paths,[I.workflow_pin.path,I.declaration_pin.path,...I.source_files.map(p=>p.path)].sort()),"thirteen exact triggers");
need((raw.match(/^      - name:/gm)||[]).length===6&&!/public_tensor_arg_reduce|arg46|public.arg-reduce/.test(raw),"six steps without stale source paths");
need(raw.includes("python3.12 -I -S -B "+checker.path+" \\")&&raw.includes('--repository "$GITHUB_WORKSPACE"')&&raw.includes('--output "$TYPED_SOURCE_SCOPE/typed26"'),"actual SOURCE CLI");
need(raw.includes("|| control_exit=$?")&&raw.includes('exit "$control_exit"'),"original exit retained");
need(raw.includes('("typed26",26,"heptatorch.typed-permute-noad.source-controls.v1"),):')&&raw.includes('len(report["complete_function_checks"])==260'),"exact report census");
for(const flag of["CPython_source_compiled","original_parser_structure_ssa_executed","entire_changed_units_reversed","actual_suite_compiled_only"])need(raw.includes('report["'+flag+'"] is True'),"true flag "+flag);
for(const flag of["actual_suite_executed","numerical_tensor_math_performed","HIA_execution","native_executed","HIA_compiler_executed","Torch_executed","global64_callgraph_checked"])need(raw.includes('report["'+flag+'"] is False'),"false flag "+flag);
const fn=(text,name)=>{const lines=text.split("\n"),start=lines.findIndex(s=>s.startsWith("          def "+name+"("));need(start>=0,"transport "+name);let end=start+1;while(end<lines.length&&!/^          \S/.test(lines[end]))end++;return lines.slice(start,end).join("\n");};
for(const name of["whole","emit"])need(fn(raw,name)===fn(before,name),"unchanged whole transport "+name);
need(raw.indexOf("for name in names:")<raw.indexOf('preflight=json.loads(retained[')&&raw.includes("size=12288"),"complete records before verdict");
need(raw.includes("if: always()")&&raw.includes("include-hidden-files: true")&&raw.includes("if-no-files-found: error"),"always complete artifacts");
return{schema:"heptatorch.typed-permute-noad.source-workflow-construction-return.v1",status:"PASS_FINITE_CONSTRUCTION_CPYTHON_PENDING",input:I,checked:checks.length,checks,files:[{pin:checker,complete_after:checkerRaw},{pin:I.declaration_pin,complete_after:declarationRaw},{pin:I.workflow_pin,complete_after:raw}],complete_before:before,complete_inverse:restored,actual_CPython:false,actual_HIA_compiler:false,actual_Torch:false,actual_native:false,ref_mutation:false};
}
