function composeTrainingFunctionalSource(I,U,G) {
  const checks=[], edits=[];
  const need=(ok,label)=>{if(!ok)throw new Error("training functional SOURCE: "+label);checks.push({label,passed:true});};
  const id=s=>({blob_sha:G(s,U),...U.identity(s)});
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  for(const key of ["f64_runtime","typed_runtime","cumsum_runtime","typed_backend","tensor_clone","runtime_clone"]){
    need(typeof I.sources[key]==="string","complete source "+key);
    need(same(id(I.sources[key]),I.pins[key]),"whole identity "+key);
  }
  function rows(s){
    const a=s.split("\n"), out=[],counts={}; let cls=null;
    for(let i=0;i<a.length;i++){
      const c=/^class ([A-Za-z_]\w*)\b/.exec(a[i]);if(c)cls=c[1];else if(/^\S/.test(a[i]))cls=null;
      const m=/^    def ([A-Za-z_]\w*)\(/.exec(a[i]);
      if(m&&cls){let k=i+1;for(;k<a.length;k++)if(/^(?:class |def |    def |    @)/.test(a[k]))break;
        const label=cls+"."+m[1], n=counts[label]=(counts[label]||0)+1;
        out.push({key:label+"#"+n,body:a.slice(i,k).join("\n")});
      }
    }return out;
  }
  const parents={f64:rows(I.sources.f64_runtime),typed:rows(I.sources.typed_runtime),cumsum:rows(I.sources.cumsum_runtime)};
  const get=(a,k)=>{const r=a.filter(x=>x.key===k);need(r.length===1,"unique direct method "+k);return r[0].body;};
  let s=I.sources.f64_runtime;
  function edit(label,before,after){
    const p=s.indexOf(before);need(p>=0&&s.indexOf(before,p+1)<0,"unique edit "+label);
    const b=id(s);s=s.slice(0,p)+after+s.slice(p+before.length);
    edits.push({label,offset:p,before,after,before_image:b,after_image:id(s)});
  }
  edit("two native-result provenance slots",
    '"_matmul_operand", "_grad_acquires", "_linear_f64", "__weakref__")',
    '"_matmul_operand", "_grad_acquires", "_linear_f64",\n                 "_cumsum_grad", "_training_f64_graph", "__weakref__")');
  edit("initialize native-result provenance",
    '        self._matmul_operand, self._grad_acquires, self._linear_f64 = False, False, False',
    '        self._matmul_operand, self._grad_acquires, self._linear_f64 = False, False, False\n        self._cumsum_grad, self._training_f64_graph = False, False');
  edit("retain-grad documentation",
    '"""Enable the original HIA hook for an admitted leaf or matmul node."""',
    '"""Enable native93 for an admitted leaf or a source-bound result path."""');
  edit("public clone method","    def detach(self):",I.sources.tensor_clone.trimEnd()+"\n\n    def detach(self):");
  edit("public cumsum method","    def sum(self):",get(parents.cumsum,"Tensor.cumsum#1")+"\n    def sum(self):");
  edit("retain native-created cumsum and F64 graph provenance",
    '            if not value._matmul_operand and not value._linear_f64:',
    '            if (not value._matmul_operand and not value._linear_f64\n                    and not value._cumsum_grad and not value._training_f64_graph):');
  edit("native32 F64 typed admission",
    '            if not left._matmul_operand or not right._matmul_operand:\n                raise NotImplementedError("matmul currently accepts created leaves and tracked matmul results")',
    '            if not left._matmul_operand or not right._matmul_operand:\n                left_fact = self._metadata_locked(left)\n                right_fact = self._metadata_locked(right)\n                if left_fact["dtype_code"] != 4 or right_fact["dtype_code"] != 4:\n                    raise NotImplementedError("matmul currently accepts created leaves and tracked matmul results")');
  const sum=get(parents.f64,"Runtime._sum#1");
  need(sum.split("                return result").length===2,"one native sum return");
  edit("mark successful typed native sum",sum,sum.replace("                return result",'                result._training_f64_graph = fact["dtype_code"] == 4 and bool(fact["requires_grad"])\n                return result'));
  const as=get(parents.f64,"Runtime._as_strided#1");
  need(as.split("                return result").length===2,"one native as_strided return");
  edit("mark successful typed native as_strided",as,as.replace("                return result",'                result._training_f64_graph = fact["dtype_code"] == 4 and bool(fact["requires_grad"])\n                return result'));
  const view=get(parents.f64,"Runtime._view#1");
  edit("mark successful typed native view",view,view.replace(
    '                self._postcondition(self._metadata_locked(result)["shape"] == shape,\n                      "complete native view shape")\n                return result',
    '                fact = self._metadata_locked(result)\n                self._postcondition(fact["shape"] == shape,\n                      "complete native view shape")\n                result._training_f64_graph = fact["dtype_code"] == 4 and bool(fact["requires_grad"])\n                return result'));
  edit("native cumsum and clone implementations","    def _sum(self, value):",
    get(parents.cumsum,"Runtime._cumsum#1")+"\n"+I.sources.runtime_clone.trimEnd()+"\n\n    def _sum(self, value):");
  const after=rows(s), am=new Map(after.map(r=>[r.key,r.body]));
  need(parents.f64.length===154,"complete F64 parent 154 direct methods");
  need(after.length===158&&am.size===158,"158 unique complete direct methods");
  const changed=["Tensor.__init__#1","Tensor.retain_grad#1","Runtime._retain_grad#1","Runtime._matmul#1","Runtime._sum#1","Runtime._as_strided#1","Runtime._view#1"];
  for(const r of parents.f64)if(!changed.includes(r.key))need(am.get(r.key)===r.body,"complete unchanged method "+r.key);
  for(const key of changed)need(am.has(key)&&am.get(key)!==get(parents.f64,key),"explicit changed method "+key);
  for(const key of ["Tensor.cumsum#1","Runtime._cumsum#1"])need(am.get(key)===get(parents.cumsum,key),"exact complete cumsum method "+key);
  need(am.get("Tensor.clone#1")===I.sources.tensor_clone.trimEnd()+"\n","complete public clone body");
  need(am.get("Runtime._clone#1")===I.sources.runtime_clone.trimEnd()+"\n","complete native clone body");
  for(const key of ["Runtime._exchange_locked#1","Runtime._metadata_locked#1","Runtime._grad#1","Runtime._release_locked#1","Runtime._copy_same_owner_locked#1","Runtime._copy_other_owner_locked#1","Runtime._copy_state#1","Runtime._load#1"]){
    need(am.get(key)===get(parents.f64,key),"original Owner/metadata/grad/copy/admission body "+key);
  }
  need(am.get("Runtime._clone#1").includes("[(18, value._handle)]"),"actual native18 clone");
  need(am.get("Runtime._cumsum#1").includes("[(193, 1, 1, value._handle, dim, 0, 0, 0)]"),"actual native193 cumsum");
  need(am.get("Runtime._matmul#1").includes("[(32, left._handle, right._handle)]"),"original native32 matmul");
  need(am.get("Runtime._as_strided#1").includes("[(111, value._handle, self._wire.Payload(payload), len(payload))]"),"original native111 typed view");
  let reverse=s;
  for(const e of [...edits].reverse()){
    need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"full inverse after "+e.label);
    reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);
    need(same(id(reverse),e.before_image),"full inverse before "+e.label);
  }
  need(reverse===I.sources.f64_runtime,"whole original Runtime recovered");
  return {
    schema:"heptatorch.training.functional-source-composition.v1",
    status:"PASS_FUNCTIONAL_SOURCE_PENDING_COMPLETE_NEW_IMAGE_ADMISSION",
    parent_identities:I.pins,complete_runtime_before:I.sources.f64_runtime,
    complete_runtime_after:s,before_identity:id(I.sources.f64_runtime),after_identity:id(s),
    complete_edits:edits,complete_inverse_before:reverse,
    direct_methods:{before:154,after:158,unchanged:147,changed,added:["Tensor.clone#1","Runtime._clone#1","Tensor.cumsum#1","Runtime._cumsum#1"]},
    scope:{original_typed_backend_retained_as_beforeimage:true,final_joint_source_identity:null,
      native_image:null,temporary_parent_load_body_is_not_unified_admission:true,
      installable_as_joint_package:false,
      required_next_step:"Bind exact unified plan, native gate, source/spec, Runtime._load, optimizer Backend, installer and actual collectors.",
      actual_cpython:false,actual_native:false,actual_torch:false,qualification_transferred:false},
    complete_checks:checks
  };
}