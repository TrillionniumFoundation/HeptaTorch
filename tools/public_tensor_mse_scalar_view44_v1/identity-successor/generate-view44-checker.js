function generateView44PublicChecker(I,U,G){
"use strict";
const checks=[],need=(ok,label)=>{if(!ok)throw Error("view44 checker: "+label);checks.push(label);};
const fixed={parent_checker:"2ca310bd75a6dbcebe05a4d164695c7b45f72a01",history_fragment:"4f07641978565d8ae9f5d3f0283d8c47f63dea23",entry_fragment:"4300f7f8d198ce2821196ddeb7983ce72c0b80d6"};
const roles=Object.keys(fixed),R={},pins={},ident=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
need(I.schema==="heptatorch.mse-scalar-view44.public-checker-input.v1","input schema");
need(Array.isArray(I.inputs)&&I.inputs.length===3,"exact three complete inputs");
for(const row of I.inputs){
 need(roles.includes(row.role)&&!Object.hasOwn(R,row.role)&&typeof row.complete_utf8==="string","unique complete input");
 const p=ident(row.complete_utf8);
 need(p.blob_sha===fixed[row.role]&&p.blob_sha===row.blob_sha&&p.bytes===row.bytes&&p.sha256===row.sha256,"whole fixed source "+row.role);
 R[row.role]=row.complete_utf8;pins[row.role]={path:row.path,...p};
}
const addon="\n"+R.history_fragment+"\n"+R.entry_fragment+"\n";
const edits=[
 {before:"def check(args):\n    public, inputs = C.sources(args.contract_sha256)\n",after:"def check_original_scalar(args, public, inputs):\n",occurrences:1},
 {before:"source_contract=C.identity(inputs.read(ROOT / PUBLIC / \"contract.json\")),\n            source=public[\"candidate_source\"], source_population=public[\"source_population\"],",after:"source_contract=C.identity(inputs.read(ROOT / PUBLIC / \"contract.json\", args.contract_identity)),\n            source=public[\"candidate_source\"], source_population=public[\"source_population\"],",occurrences:1},
 {before:"\ndef main():\n",after:addon+"\ndef main():\n",occurrences:1}
];
let after=R.parent_checker;
for(const e of edits){need(after.split(e.before).length-1===e.occurrences,"exact whole checker forward");after=after.split(e.before).join(e.after);}
let inverse=after;
for(const e of [...edits].reverse()){need(inverse.split(e.after).length-1===e.occurrences,"exact whole checker inverse");inverse=inverse.split(e.after).join(e.before);}
need(inverse===R.parent_checker,"complete prior scalar checker byte inverse");
need((after.match(/^def check\(args\):$/gm)||[]).length===1&&
     (after.match(/^def check_original_scalar\(/gm)||[]).length===1&&
     (after.match(/^def check_original_loan\(/gm)||[]).length===1,"one current and two explicit original entries");
need(after.includes('raise ValueError("view44 historical SOURCE adapter cannot execute modules")'),"new history adapter never executes modules");
const entry=R.entry_fragment;
need(entry.indexOf("original_return_raw = C.encode(original_return)")<entry.indexOf("saved_raw = backing.read(saved_path)"),"complete historical return retained before saved report read");
need(entry.includes('C.need(saved_raw == original_return_raw,')&&entry.includes("C.decode(saved_raw)"),"full encoded byte comparison plus strict decode");
need(entry.includes("compile(raw, str(C.relative(ROOT, path))")&&entry.includes("len(compiled) == 23"),"compile every actual current production Python source");
need(entry.includes("validate_scalar(public, parent, mapping, source, native)")&&entry.includes("check_installer_native_path(installer_raw, public)"),"actual whole current native/public and installer checks");
need(entry.includes("scalar_binding_controls(package, public, native, ancestor)")&&entry.includes("scalar_profile_controls(package, public)"),"all current strict binding/profile refusal controls retained");
const path=pins.parent_checker.path;
return{schema:"heptatorch.mse-scalar-view44.public-checker-successor.v1",status:"SOURCE_ONLY_UNEXECUTED",inputs:roles.map(role=>({role,...pins[role]})),complete_files:[{role:"checker",method:"literal",before:{path,...ident(R.parent_checker),complete_utf8:R.parent_checker},after:{path,...ident(after),complete_utf8:after},literal_edits:edits}],checks:checks.length,complete_checks:checks,actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false};
}
