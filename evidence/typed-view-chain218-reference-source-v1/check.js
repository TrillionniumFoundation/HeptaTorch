function verifyReferenceOnly218(input,u){
const need=(ok,msg)=>{if(!ok)throw Error(msg);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pin=t=>u.pin(t);
const fs=input.files,base="tools/ci/typed_view_chain218_v1/",get=p=>fs[base+p];
need(Object.keys(fs).length===9&&input.manifest.files.length===9,"nine whole sources");
for(const x of input.manifest.files)need(x.actual_created&&x.full_fetch&&x.mode==="100644"&&eq(pin(fs[x.path]),x.pin),"actual leaf "+x.path);
const raw=get("reference/fixed-inputs.json"),p=JSON.parse(raw),old24=JSON.parse(input.prior24),old26=JSON.parse(input.prior26);
need(p.cases.length===30&&p.planned_supported_cases===26&&p.planned_domain_observations===4,"30/26/4");
need(p.actual_reference===null&&p.actual_native===null,"unbound actuals");
need(eq(p.cases.slice(0,24),old24.cases)&&eq(p.cases.slice(0,26),old26.cases),"all original rows unchanged");
const rebuilt=new Function(input.generator+"\nreturn buildChainRecipesV4();")();
need(JSON.stringify(rebuilt,null,2)+"\n"===raw,"entire deterministic fixed plan");
need(new Set(p.cases.map(r=>r.case_id)).size===30,"unique fixed identities");
const direct=p.cases.filter(r=>r.name.startsWith("leaf-direct-branches"));
need(direct.length===6,"six direct leaf cases");
for(const dtype of [5,6])for(const strides of [[4,4,2,2,1],[4,0,2,0,1],[4,17,2,9,1]]){
const rows=direct.filter(r=>r.dtype===dtype&&eq(r.base.strides,strides));need(rows.length===1,"full dtype/layout cross");
const g=rows[0].graph;need(g.length===3&&g[0].parent==="base"&&g[1].parent==="base"&&g[0].kind==="view"&&g[1].kind==="view"&&g[2].kind==="add"&&g[2].left===g[0].name&&g[2].right===g[1].name,"two real distinct direct leaf branches");
}
function body(text,name,indent=""){
const prefix=indent+"def "+name+"(",begin=text.indexOf(prefix);need(begin>=0,"function "+name);
const lines=text.slice(begin).split("\n");let n=1;
while(n<lines.length){const line=lines[n];if(line.trim()&&!line.startsWith(indent+" ")&&!line.startsWith(indent+"\t"))break;n++;}
return lines.slice(0,n).join("\n").trimEnd();
}
const helpers={};
for(const name of ["need","snapshot","make_tensor","images","relations"]){
const a=body(input.ancestors.observer,name),b=body(get("reference/reference-observer.py"),name);need(a===b,"observer "+name);helpers[name]=pin(a);
}
for(const name of ["run","verify"]){
const a=body(input.ancestors.collector,name,"    "),b=body(get("reference/collect.py"),name,"    ");need(a===b,"custody "+name);helpers[name]=pin(a);
}
need(body(input.ancestors.reader,"process")===body(get("native/reference_records.py"),"process"),"original complete process reader");
need(get("reference/reference_support.py")===input.ancestors.support&&get("native/reader_support.py")===input.ancestors.reader_support,"whole original support");
const d=input.workflow_derivation,w=fs[input.manifest.workflow_path];need(d.before===input.ancestors.workflow&&d.after===w,"whole workflow endpoints");
let f=d.before;
for(const e of d.edits)for(const at of [...e.before_offsets].reverse()){need(f.slice(at,at+e.before.length)===e.before,"forward segment");f=f.slice(0,at)+e.after+f.slice(at+e.before.length);}
need(f===w,"whole forward");let b=f;
for(const e of [...d.edits].reverse())for(const at of [...e.after_offsets].reverse()){need(b.slice(at,at+e.after.length)===e.after,"inverse segment");b=b.slice(0,at)+e.before+b.slice(at+e.after.length);}
need(b===d.before,"whole inverse");
const pins=JSON.parse(w.match(/^          expected = (.+)$/m)[1]);need(Object.keys(pins).length===8,"eight pinned sources");
for(const [n,v]of Object.entries(pins)){const q=pin(fs[n]);need(eq(v,[q.bytes,q.sha256]),"workflow pin "+n);}
const paths=w.slice(w.indexOf("    paths:\n")+11,w.indexOf("  workflow_dispatch:")).trim().split("\n").map(v=>v.trim().slice(2));
need(eq(paths,d.trigger_paths)&&paths.length===20&&new Set(paths).size===20,"all twenty exact input/self triggers");
need(w.includes("branches: [codex/hia-native-20261210-closure]"),"published branch");
for(const action of ["actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803","actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"])need(w.includes(action),"fixed action");
need(!/build\.py|heptatorch --|native\/qualify\.py|compile_/.test(w),"reference only");
const observer=get("reference/reference-observer.py"),collector=get("reference/collect.py");
need(!observer.includes("retain_graph=")&&!observer.includes("create_graph="),"actual backward defaults");
for(const s of [get("reference/reference.py"),collector,get("native/reference_records.py")])need(s.includes(pin(raw).sha256)&&s.includes(pin(observer).sha256),"whole input coupling");
need(collector.includes("fcntl.flock(lock, fcntl.LOCK_EX)")&&collector.includes("process.execute(command, destination, 900, cwd=repository)")&&collector.includes("before == after"),"original custody and resource policy");
return {schema:"heptatorch.typed-chain218.reference-only-static-result.v1",status:"PASS_V8_WHOLE_SOURCE_DERIVATION_ONLY",execution_files:9,Python_files:7,fixed_rows:30,supported_inputs:26,separate_domain_observations:4,original24_and26_rows_unchanged:true,direct_leaf_cases:direct.map(r=>({case_id:r.case_id,dtype:r.dtype,strides:r.base.strides})),unchanged_helpers:helpers,whole_workflow_inverse:true,workflow_edits:d.edits.length,trigger_paths:paths,Python_AST:null,YAML_execution:null,Torch_actual:null,native_actual:null,CI_actual:null};
}
