function deriveArgSourceWorkflow(I,B,H){
const checks=[];function need(v,s){if(!v)throw Error(s);checks.push(s);}function id(raw,p){const a=H.identity(raw);return["blob_sha","bytes","sha256"].every(k=>a[k]===p[k]);}function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
need(I.schema==="heptatorch.public.arg-reduce.source-workflow-construction-input.v1","fixed input schema");
need(I.donor.blob_sha==="6eebcdd417c7dfd59aee8d48ab6d2c4dd236b0de","actual successful donor identity");
const expected=["62d744f943d07914be10c18de2b037db9da32a20","4f18439cdfa73fe66c515f8bbc8f40e2faab2519","7ee13998981e546355eec0736b3f907d61855e25","195712ed27fbdcf03595158dbf5d0aee5064fe94"];
need(same(I.source_files.map(p=>p.blob_sha),expected),"four frozen implementation source identities");
for(const p of[I.donor,...I.source_files])need(typeof B[p.blob_sha]==="string"&&id(B[p.blob_sha],p),"whole fixed source "+p.path);
const declarationRaw=JSON.stringify(I.declaration,null,2)+"\n";
need(id(declarationRaw,I.declaration_pin),"whole declaration identity");
need(I.declaration.schema==="heptatorch.public-arg-reduce.independent-source-inputs.v1"&&I.declaration.expected_arg_controls===46,"declaration SOURCE46 schema and exact population");
need(same(I.declaration.files,I.source_files)&&I.declaration.original_checker_program_unchanged&&I.declaration.explicit_nonnumeric_call_recorder,"whole original source declaration binding");
let raw=B[I.donor.blob_sha];const before=raw;
need(/^[\x00-\x7f]*$/.test(raw),"ASCII byte offset domain");
need(I.literal_edits.length===48,"48 exact sequential derivation edits");
for(const [i,e]of I.literal_edits.entries()){need(raw.slice(e.offset_in_current_before_bytes,e.offset_in_current_before_bytes+e.before.length)===e.before,"exact forward bytes "+i);raw=raw.slice(0,e.offset_in_current_before_bytes)+e.after+raw.slice(e.offset_in_current_before_bytes+e.before.length);}
need(id(raw,I.workflow_pin),"whole expected workflow output");
let restored=raw;
for(let i=I.literal_edits.length-1;i>=0;i--){const e=I.literal_edits[i],p=e.offset_in_current_before_bytes;need(restored.slice(p,p+e.after.length)===e.after,"exact inverse bytes "+i);restored=restored.slice(0,p)+e.before+restored.slice(p+e.after.length);}
need(restored===before,"whole inverse restores successful Mean SOURCE workflow");
const m=raw.match(/^          pins=json\.loads\((".*")\)$/m);need(!!m,"fixed pins literal present");
const pins=JSON.parse(JSON.parse(m[1]));need(same(pins,[I.declaration_pin,...I.source_files]),"all five complete runtime pin triples exact");
const paths=raw.slice(raw.indexOf("    paths:\n"),raw.indexOf("  workflow_dispatch: {}")).split("\n").filter(x=>x.startsWith("      - ")).map(x=>x.slice(8));
need(same(paths,[I.workflow_pin.path,I.declaration_pin.path,...I.source_files.map(x=>x.path)].sort()),"six exact triggers exclude result and evidence paths");
need((raw.match(/^      - name:/gm)||[]).length===6,"six actual workflow steps");
need(!/sum23|mean49|public_tensor_f32_mean|public_tensor_f32_dim_sum/.test(raw),"no stale donor execution sources");
need(raw.includes("python3.12 -I -S -B "+I.source_files[3].path+" \\")&&raw.includes('--base "$GITHUB_WORKSPACE/'+I.source_files[0].path+'" \\')&&raw.includes('--candidate "$GITHUB_WORKSPACE/'+I.source_files[1].path+'" \\')&&raw.includes('--component "$GITHUB_WORKSPACE/'+I.source_files[2].path+'" \\'),"unchanged checker actual CLI and exact four original sources");
need(raw.includes('|| control_exit=$?')&&raw.includes('exit "$control_exit"')&&raw.includes('printf \'%s\\n\' "$control_exit"'),"original exit status retained under bash errexit");
need(raw.includes('("arg46",46,"heptatorch.public.arg-reduce.source-controls.v1"),):'),"original46 report schema and count");
for(const flag of["CPython_source_compiled","actual_selected_source_methods_executed","original_runtime_helpers_preserved_verbatim","call_recorder_is_explicit_fixture"])need(raw.includes('assert report["'+flag+'"] is True'),"required true original report flag "+flag);
for(const flag of["numerical_tensor_math_performed","native_executed","HIA_compiler_executed","Torch_executed"])need(raw.includes('assert report["'+flag+'"] is False'),"required false original report flag "+flag);
need(raw.includes('assert code==0')&&raw.includes('len({row["name"] for row in report["checks"]})==count')&&raw.includes('all(row["status"]=="PASS" for row in report["checks"])'),"original exit, unique population and every status gate preserved");
const funcs=(text,name)=>{const lines=text.split("\n"),start=lines.findIndex(s=>s.startsWith("          def "+name+"("));need(start>=0,"transport function exists "+name);let end=start+1;while(end<lines.length&&(!/^          \S/.test(lines[end])))end++;return lines.slice(start,end).join("\n");};
for(const name of["whole","emit"])need(funcs(raw,name)===funcs(before,name),"complete original transport function unchanged "+name);
need(raw.includes('size=12288')&&raw.includes('for name in names:')&&raw.indexOf('for name in names:')<raw.indexOf('preflight=json.loads(retained['),"all complete source/process records emitted before verdict validation");
need(raw.includes('if: always()')&&raw.includes('include-hidden-files: true')&&raw.includes('if-no-files-found: error'),"always complete artifact retention unchanged");
return{schema:"heptatorch.public.arg-reduce.source-workflow-construction-return.v1",status:"PASS_FINITE_CONSTRUCTION_CPYTHON_PENDING",input:I,checked:checks.length,checks,files:[{pin:I.declaration_pin,complete_after:declarationRaw},{pin:I.workflow_pin,complete_after:raw}],complete_before:before,complete_inverse:restored,actual_CPython:false,actual_HIA_compiler:false,actual_Torch:false,actual_native:false,ref_mutation:false};
}
