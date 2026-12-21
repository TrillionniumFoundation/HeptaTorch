function generateScalarPublicChecker(I,U,G){
"use strict";
const checks=[],need=(ok,label)=>{if(!ok)throw Error("scalar checker: "+label);checks.push(label);};
const fixed={"parent_checker":"d349f571650d22dfaeaa9bf068d32a218028c249","history_template":"c8ca436862be059d70889cd2bcd15dfd9dc0f4da","entry_template":"3846983504c8e814b67cf00963f3e99b302fa0f2"};
const roles=["parent_checker","history_template","entry_template"],R={},pins={};
const ident=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
need(I.schema==="heptatorch.mse-scalar-broadcast.public-checker-input.v1","input schema");
need(Array.isArray(I.inputs)&&I.inputs.length===3,"exact three whole inputs");
for(const row of I.inputs){
need(roles.includes(row.role)&&!Object.hasOwn(R,row.role),"unique input role");
const id=ident(row.complete_utf8);
need(id.blob_sha===fixed[row.role]&&id.blob_sha===row.blob_sha&&id.bytes===row.bytes&&id.sha256===row.sha256,"whole fixed input "+row.role);
R[row.role]=row.complete_utf8;pins[row.role]={path:row.path,...id};
}
const parent=R.parent_checker,derived=[];
function getFunction(name){
const marker="def "+name+"(",start=parent.indexOf("\n"+marker)+1;
need(start>0&&parent.slice(start).startsWith(marker),"whole original function "+name);
let end=parent.indexOf("\ndef ",start+1);if(end<0)end=parent.length;
return parent.slice(start,end);
}
function changedFunction(name,edits){
let raw=getFunction(name),before=raw;
for(const e of edits){need(raw.split(e.before).length-1===1,"function exact edit "+name);raw=raw.replace(e.before,e.after);}
let inverse=raw;for(const e of [...edits].reverse()){need(inverse.split(e.after).length-1===1,"function inverse "+name);inverse=inverse.replace(e.after,e.before);}
need(inverse===before,"whole function inverse "+name);
derived.push({from:name,before,after:raw,edits});return raw;
}
const bindings=changedFunction("check_bindings",[
 {before:"def check_bindings(package, public, native):\n",after:"def check_scalar_bindings(package, public, native):\n    SOURCE = public[\"candidate_source\"]\n    COUNTS = public[\"source_population\"]\n    PROBE = public[\"qualification_only_counts\"]\n"},
 {before:'== native["profile"] == "main3908-unified-f64-mse-reduction-loan-native-v1",',after:'== native["profile"],'},
 {before:'(("f64_mse_mean", "_MSE_FUNCTION_COMPONENT"),\n                            ("f64_mse_reductions", "_MSE_REDUCTIONS_COMPONENT")):',after:'(("f64_mse_mean", "_MSE_FUNCTION_COMPONENT"),\n                            ("f64_mse_reductions", "_MSE_REDUCTIONS_COMPONENT"),\n                            ("f64_mse_scalar_broadcast", "_MSE_SCALAR_BROADCAST_COMPONENT")):'}
]);
const validate=changedFunction("validate",[
 {before:"def validate(public, parent, mapping, source, native):\n",after:"def validate_scalar(public, parent, mapping, source, native):\n    SOURCE = public[\"candidate_source\"]\n    COUNTS = public[\"source_population\"]\n    PROBE = public[\"qualification_only_counts\"]\n"}
]);
const refusals=changedFunction("loan_binding_controls",[
 {before:"def loan_binding_controls(package, public, native, ancestor):",after:"def scalar_binding_controls(package, public, native, ancestor):"},
 {before:"            check_bindings(candidate, public, native)",after:"            check_scalar_bindings(candidate, public, native)"}
]);
const addon="\n"+R.history_template+"\n"+bindings+"\n\n"+validate+"\n\n"+refusals+"\n\n"+R.entry_template+"\n";
const edits=[
 {before:"def check(args):\n    public, inputs = C.sources(args.contract_sha256)\n",after:"def check_original_loan(args, public, inputs, module_inputs):\n",occurrences:1},
 {before:'P = inputs.module(C.relative(ROOT, checker_pin["path"]), checker_pin,',after:'P = module_inputs.module(C.relative(ROOT, checker_pin["path"]), checker_pin,',occurrences:1},
 {before:'source_contract=C.identity(inputs.read(ROOT / PUBLIC / "contract.json")),',after:'source_contract=C.identity(inputs.read(ROOT / PUBLIC / "contract.json", args.contract_identity)),',occurrences:1},
 {before:"\ndef main():\n",after:addon+"\ndef main():\n",occurrences:1}
];
let after=parent;
for(const e of edits){need(after.split(e.before).length-1===e.occurrences,"whole checker forward cardinality");after=after.split(e.before).join(e.after);}
let inverse=after;
for(const e of [...edits].reverse()){need(inverse.split(e.after).length-1===e.occurrences,"whole checker inverse cardinality");inverse=inverse.split(e.after).join(e.before);}
need(inverse===parent,"whole original checker exact inverse");
need((after.match(/^def check\(args\):$/gm)||[]).length===1,"one current check entry");
need((after.match(/^def check_original_loan\(/gm)||[]).length===1,"one complete historical check entry");
need(after.includes('raise ValueError("scalar historical SOURCE adapter cannot execute modules")'),"historical adapter never executes modules");
need(after.indexOf('original_return_raw = C.encode(original_return)')<after.indexOf('saved_raw = backing.read(saved_path)'),"complete original return captured before saved report read");
need(after.includes('C.need(saved_raw == original_return_raw,'),"whole original byte return comparison");
const path=pins.parent_checker.path;
const row={role:"checker",method:"literal",before:{path,...ident(parent),complete_utf8:parent},after:{path,...ident(after),complete_utf8:after},literal_edits:edits};
return{schema:"heptatorch.mse-scalar-broadcast.public-checker-successor.v1",status:"SOURCE_ONLY_UNEXECUTED",inputs:roles.map(role=>({role,...pins[role]})),complete_files:[row],new_pure_functions_derived_from_complete_originals:derived,checks:checks.length,complete_checks:checks,actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false};
}
