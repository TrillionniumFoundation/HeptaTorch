function composeLinearFrontend(I,U){
"use strict";
const checks=[],ledgers=[];
function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error(label);}
function id(raw){return U.identity(raw);}
function alter(role,before,changes){
 let current=before;const edits=[];
 for(const change of changes){
  const at=current.indexOf(change.before);
  need(at>=0&&current.indexOf(change.before,at+change.before.length)<0,role+" exact unique edit "+change.name);
  const next=current.slice(0,at)+change.after+current.slice(at+change.before.length);
  edits.push({name:change.name,at,before:change.before,after:change.after,before_complete_identity:id(current),after_complete_identity:id(next)});
  current=next;
 }
 let reverse=current;
 for(const e of edits.slice().reverse()){
  need(reverse.slice(e.at,e.at+e.after.length)===e.after,role+" exact inverse span "+e.name);
  reverse=reverse.slice(0,e.at)+e.before+reverse.slice(e.at+e.after.length);
 }
 need(reverse===before,role+" complete original inverse");
 let forward=reverse;
 for(const e of edits){
  need(forward.slice(e.at,e.at+e.before.length)===e.before,role+" second forward span "+e.name);
  forward=forward.slice(0,e.at)+e.after+forward.slice(e.at+e.before.length);
 }
 need(forward===current,role+" complete second forward");
 ledgers.push({role,before,after:current,before_identity:id(before),after_identity:id(current),edits});
 return current;
}
need(I.parent_publication==="250cda96e3861cb7fedc30c9fd793936985b0528","actual immutable Module publication");
need(I.qualification.actual_native===false&&I.qualification.actual_Torch===false,"no native or Torch qualification is invented");
const F=I.fragments;
const runtime=alter("Runtime",I.runtime,[
 {name:"scalar parameter helpers",before:"import json\n",after:"import json\nimport math\nimport operator\n"},
 {name:"public Generator and factories",before:'__all__ = ("Runtime", "Tensor", "NativeError", "tensor")',
 after:'__all__ = ("Runtime", "Tensor", "Generator", "NativeError", "tensor", "empty",\n           "manual_seed", "initial_seed", "get_rng_state_bytes", "set_rng_state_bytes")'},
 {name:"original native uniform thin Tensor method",before:"    def copy_(self, source, *, no_grad=False):",
 after:F.tensor_uniform+"    def copy_(self, source, *, no_grad=False):"},
 {name:"new native Generator wrapper",before:"class Runtime:\n",after:F.generator+"class Runtime:\n"},
 {name:"one default Generator in the existing Runtime",before:"        self._handles, self._pending = {}, []\n",
 after:"        self._handles, self._pending = {}, []\n        self._default_generator = None\n"},
 {name:"original kind7 release route",before:"    def _release_locked(self, handle):\n",
 after:"    def _release_locked(self, handle):\n        if (handle >> 24) & 255 == 7:\n            self._release_generator_locked(handle)\n            return\n"},
 {name:"Generator and F32 initialization methods",before:"    def collect(self):\n",
 after:F.runtime_rng_a+F.runtime_rng_b+F.runtime_allocation+"    def collect(self):\n"},
 {name:"break the default Generator strong cycle after Owner closure",before:"                    self._pending.clear()\n",
 after:"                    self._pending.clear()\n                    self._default_generator = None\n"},
 {name:"active Owner factories",before:I.runtime.slice(-180),after:I.runtime.slice(-180)+F.module_functions}
]);
const nn=alter("Module",I.nn,[
 {name:"scalar bound helper",before:"import operator\n",after:"import math\nimport operator\n"},
 {name:"same Runtime and initialization module",before:"from .tensors import Tensor\n",
 after:"from .tensors import Tensor, Runtime, _ACTIVE\nfrom . import _initialization as init\n"},
 {name:"Linear public export",before:'           "Tanh", "MSELoss"]',after:'           "Tanh", "MSELoss", "Linear", "init"]'},
 {name:"new Linear only",before:I.nn.slice(-180),after:I.nn.slice(-180)+F.linear}
]);
need(I.initialization.includes("math.sqrt(3.0) * std"),"original gain/std/bound order");
need(I.initialization.includes('warnings.warn("Initializing zero-element tensors is a no-op", stacklevel=2)'),"original empty Kaiming warning and early no-op");
need(F.runtime_rng_b.includes("rng_restore validates and canonicalizes"),"native state canonicalization is not confused with byte identity");
need(!/torch|numpy/.test(I.initialization.split('"""')[2]||""),"initialization has no Torch or NumPy numerical backend");
const outputs={
 "tensors.py":runtime,
 "nn.py":nn,
 "_initialization.py":I.initialization
};
return {schema:"heptatorch.linear.complete-frontend-component-composition.v1",
 status:"PASS_SOURCE_COMPOSITION_ONLY_IMAGE_BINDING_PENDING",
 parent_publication:I.parent_publication,
 optimizer_source_publication:I.optimizer_source_publication,
 qualification:I.qualification,
 complete_outputs:outputs,
 complete_derivations:ledgers,
 complete_checks:checks};
}
