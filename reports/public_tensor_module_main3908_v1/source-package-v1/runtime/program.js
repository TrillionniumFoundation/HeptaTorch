function composeModuleRuntime(I,U){
"use strict";
const checks=[], edits=[];
function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error(label);}
function identity(raw){return U.identity(raw);}
const original=I.original,fragments=I.fragments;let out=original;
function replace(label,before,after){need(typeof before==="string"&&before.length&&out.split(before).length===2,label+":unique full before");const at=out.indexOf(before);out=out.slice(0,at)+after+out.slice(at+before.length);edits.push({label,at,before,after});}
function method(raw,klass,name){
const start=raw.indexOf("\nclass "+klass+":")+1;need(start>0,"class "+klass+" exists");
let end=raw.indexOf("\nclass ",start+1);if(end<0)end=raw.indexOf("\ndef tensor(",start);if(end<0)end=raw.length;
const section=raw.slice(start,end), re=new RegExp("^    def "+name+"\\(","gm"),found=[...section.matchAll(re)];
need(found.length===1,klass+"."+name+" one direct definition");const offset=start+found[0].index;
let after=raw.indexOf("\n",offset)+1;
while(after<end){const next=raw.indexOf("\n",after),line=raw.slice(after,next<0?end:next);
if(/^    (?:def |@)/.test(line)||/^class |^def /.test(line))break;after=next<0?end:next+1;}
return raw.slice(offset,after);
}
need(identity(original).bytes===50783&&identity(original).sha256==="f4f420c067d683587fbac4910f29fb781271504642424f4df08f4a315ef99b3e","entire continuation Runtime parent");
need(I.source_spec.bytes===3269&&I.source_spec.sha256==="73e8aeb1827f52ba70a9bc2908f4b647f03131a531e8adfc545301d40595db45","complete fixed new source spec");
replace("module documentation",original.slice(0,original.indexOf('"""',3)+3),
'"""Public Module state on the existing continuation Runtime and original Owner.\n\nThe independently admitted3919 image combines repaired Exp, explicit no-grad\nstate-copy60200 and typed local forwarding. Registration stays in Python;\nall Tensor arithmetic, gradients, casts, layout and writes execute in HIA.\nThe finite CPU rank0..4 scope and every unqualified boundary remain explicit.\n"""');
replace("ExitStack import","from contextvars import ContextVar\n","from contextvars import ContextVar\nfrom contextlib import ExitStack\n");
replace("new immutable source spec",original.match(/^_SPEC = .+$/m)[0],"_SPEC = "+JSON.stringify(I.source_spec));
replace("dtype from real public96",method(original,"Tensor","dtype"),'    def dtype(self):\n        runtime = self._live()\n        return runtime._dtype_object(runtime._metadata(self)["dtype_code"])\n\n');
replace("zero-grad original clear or native8",method(original,"Tensor","zero_grad"),'    def zero_grad(self, *, set_to_none=True):\n        """Clear the binding or zero its original native Storage in place."""\n        if type(set_to_none) is not bool:\n            raise TypeError("set_to_none must be a bool")\n        runtime = self._live()\n        return runtime._clear_grad(self) if set_to_none else runtime._zero_grad_values(self)\n\n');
replace("Runtime precise source-owned description",'    """One source-owned main3908 process and Owner.\n\n    build is the complete private current.py --profile main3908-exp output. dtype_runtime\n    is an original cold directory admitted by heptatorch.values. Caller hashes\n    are not accepted. An omitted journal creates and retains a private folder.\n    """','    """One newly qualified composed3919 process and original Owner.\n\n    build is this image\'s complete low-level gate; repository is its exact source\n    tree. dtype_runtime is still the independently qualified original dtype\n    cold directory. All binary identities come from source-owned admissions.\n    """');
replace("explicit composed repository parameter","    def __init__(self, build, *, dtype_runtime, side=\"a\", journal=None):","    def __init__(self, build, *, dtype_runtime, repository, side=\"a\", journal=None):");
replace("pass explicit source repository","            self._load(build, dtype_runtime)\n","            self._load(build, dtype_runtime, repository)\n");
replace("complete new low-level admission",method(original,"Runtime","_load"),fragments.load);
let save=method(original,"Runtime","_save"),newsave=save.replace('schema="heptatorch.public.tensor-autograd-runtime.v1"','schema="heptatorch.public.module-state-runtime.v1"').replace('profile="main3908-f32-autograd-v1"','profile="main3908-module-state-v1"').replace('native_variant="main3908-exp"','native_variant="main3908-exp-state60200-localforwarders"');need(save!==newsave,"save metadata differs");replace("saved runtime scope only; original journal algorithm",save,newsave);
let adopt=method(original,"Runtime","_adopt_locked"),newadopt=adopt.replace("def _adopt_locked(self, record):","def _adopt_locked(self, record, *, instance=None):").replaceAll("_need(", "self._postcondition(").replace("            value = Tensor(self, handle, _KEY)","            value = Tensor(self, handle, _KEY) if instance is None else instance\n            if instance is not None:\n                Tensor.__init__(instance, self, handle, _KEY)");
replace("Parameter single capability adoption with failed-reply guard",adopt,newadopt);
const oldtensor=method(original,"Runtime","tensor");replace("preserve complete original F32 constructor under private name",oldtensor,oldtensor.replace("    def tensor(","    def _tensor_f32("));
const metadata=fragments.metadata,cutRead=metadata.indexOf("    def _read_values("),cutLinear=metadata.indexOf("    def linear(");
need(cutRead>0&&cutLinear>cutRead,"three explicit metadata-fragment functions");
replace("typed metadata exact physical/leaf bridge",method(original,"Runtime","_metadata_locked"),metadata.slice(0,cutRead));
replace("typed logical presentation bytes",method(original,"Runtime","_read_values"),metadata.slice(cutRead,cutLinear));
const tclose=method(original,"Tensor","close");replace("public Tensor ownership/state methods",tclose,fragments.tensor_methods+tclose);
const collect=method(original,"Runtime","collect");replace("new Runtime native bridge methods",collect,fragments.postconditions+fragments.ownership+fragments.typed+fragments.copy+fragments.constructor+metadata.slice(cutLinear)+collect);
let reversed=out;for(let n=edits.length-1;n>=0;n--){const e=edits[n];need(reversed.slice(e.at,e.at+e.after.length)===e.after,e.label+":exact inverse coordinate");reversed=reversed.slice(0,e.at)+e.before+reversed.slice(e.at+e.after.length);}
need(reversed===original,"complete Runtime inverse equals original bytes");
for(const name of ["_exchange_locked","_release_locked","_drain_locked","_require_tensor","_grad","_clear_grad","_close_tensor","_terminate_after_failure","close","__enter__","__exit__","__del__"]){need(method(out,"Runtime",name)===method(original,"Runtime",name),"complete original Runtime."+name+" unchanged");}
for(const name of ["__init__","_live","close","__enter__","__exit__"]){need(method(out,"Tensor",name)===method(original,"Tensor",name),"complete original Tensor."+name+" unchanged");}
need(out.includes("native_query=payload.hex()")&&out.includes('native_dtype_query=typed["payload"].hex()'),"both full metadata payloads preserved");
need(!out.includes("current.verify_completed")&&!out.includes('current.catalog()'),"no previous Exp image admission substituted");
need(out.includes("(60200, 1, 1, destination._handle, ref(2), 1)")&&out.includes("(60018, 1, 1, ref(1), destination_fact[\"dtype_code\"], 1)"),"explicit ordered cast-copy Owner frame");
need(out.includes("self._wire.Payload(config), len(config)")&&out.includes("self._wire.Payload(payload), len(payload)"),"both actual111 complete payload length fields");
return {schema:"heptatorch.module-state.public-runtime-composition.v1",status:"PASS_SOURCE_COMPOSITION_ONLY",original:{identity:identity(original),complete_text:original},candidate:{identity:identity(out),complete_text:out},complete_edits:edits,checks,complete_inverse_equal:true,CPython_executed:false,native_executed:false,Torch_executed:false};
}