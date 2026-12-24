async function reviewI64DivRemRollback(H,IO,inputPin) {
  const checks=[],reads=[];
  function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
  function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  async function read(pin){
    const raw=await IO.read(pin), id=H.identity(raw);
    need(id.blob_sha===pin.blob_sha&&id.bytes===pin.bytes&&id.sha256===pin.sha256,"whole "+pin.path);
    reads.push(pin);return raw;
  }
  const I=JSON.parse(await read(inputPin)), P=JSON.parse(await read(I.original_source_proof));
  const C=JSON.parse(await read(I.core_input)), ready=JSON.parse(await read(I.core_ready));
  const K=JSON.parse(await read(C.original_contract));
  need(I.schema==="heptatorch.i64-divrem.owner-transaction-review-input.v1","review schema");
  const units={},F={};
  const results=await Promise.allSettled(Object.entries(I.units).map(async([name,pin])=>[name,await read(pin)]));
  for(const r of results){if(r.status!=="fulfilled")throw r.reason;units[r.value[0]]=r.value[1];}
  for(const [unit,pin] of Object.entries(I.units)){
    const expected=K.after_source70["tools/current_runtime/source/units/"+unit+".hepta"];
    need(expected&&expected.bytes===pin.bytes&&expected.sha256===pin.sha256,"original complete source70 member "+unit);
  }
  for(const [name,e] of Object.entries(I.functions)){
    const u=units[e.unit], m=[...u.matchAll(new RegExp("^fn "+name+"\\([^\\n]*\\) entry\\([^\\n]*\\)$","gm"))];
    need(m.length===1,"one local "+name);
    const end=u.indexOf("\nend\n",m[0].index);need(end>m[0].index,"complete "+name);
    const body=u.slice(m[0].index,end+5),id=H.identity(body);
    need(id.blob_sha===e.blob_sha&&id.bytes===e.bytes&&id.sha256===e.sha256&&
      (e.unit==="owners" ? ["step","tensor_step","step_impl","make_trial"].includes(name)&&P.ownership[name]===undefined : P.ownership[name]===e.unit),
         "original full function and owner "+name);
    F[name]={unit:e.unit,identity:id,UTF16_string_offset:m[0].index,body};
  }
  const allowed=new Set(["const","buffer.len","buffer.load","call","compare.eq","compare.ne","compare.lt",
    "compare.le","compare.gt","compare.ge","bool.and","bool.or","bit.and","bit.or","int.cast","int.add.wrap",
    "int.sub.wrap","int.mul.wrap","int.shl.checked","int.shr.checked","select"]);
  const closed=[],seen=new Set();
  function visit(name){
    if(seen.has(name))return;seen.add(name);need(!!F[name],"complete callee "+name);
    const ops=[],calls=[];
    for(const line of F[name].body.split("\n")){
      if(!line||/^(fn |block |end$|  (ret\(|branch |jump ))/.test(line))continue;
      const m=/^  [^=]+ = ([a-z][a-z0-9_.]*)\(/.exec(line);
      need(!!m&&allowed.has(m[1]),"readonly instruction "+name+":"+line);
      ops.push(m[1]);
      if(m[1]==="call"){const c=/\{"function":"([A-Za-z0-9_]+)"\}$/.exec(line);need(!!c,"explicit callee");calls.push(c[1]);}
    }
    closed.push({name,unit:F[name].unit,identity:F[name].identity,opcodes:[...new Set(ops)].sort(),calls:[...new Set(calls)]});
    calls.forEach(visit);
  }
  visit("state_header");
  need(closed.length===15&&same(closed.map(x=>x.name),I.header_closed_functions),"whole fifteen-function readonly closure");
  function block(name,label){
    const raw=F[name].body,m=[...raw.matchAll(new RegExp("^block "+label+"\\(","gm"))];
    need(m.length===1,"unique block "+name+"."+label);
    const s=m[0].index,n=raw.indexOf("\nblock ",s+1),e=raw.indexOf("\nend\n",s);
    return raw.slice(s,(n<0?e:Math.min(n,e))+1);
  }
  const evidence={};
  function contains(name,label,text){const b=block(name,label);need(b.includes(text),name+"."+label+" contains "+text);evidence[name+"."+label]=b;}

  contains("make_trial","b0","trial:buffer,ok:bool = buffer.try_new(amount)");
  contains("make_trial","clone","source3:readbuf = borrow.read(s3)");
  contains("make_trial","clone","target3:mutbuf = borrow.mut(t3)");
  contains("clone_state","b3","buffer.copy_range(v21,v20,v31,v31,v32)");
  contains("step_impl","execute","m8:mutbuf = borrow.mut(trial8)");
  contains("step_impl","execute",'call(s8,o8,m8,rw_execute) {"function":"entry"}');
  contains("step_impl","execute",'{"function":"native_targeted_grad_commit_error"}');
  contains("step_impl","refusal",'space10:u64 = const() {"value":3}');
  contains("step_impl","refusal","allocation10:bool = compare.eq(status10,space10)");
  contains("step_impl","failed","_ = owner.drop(trialf)");
  contains("step_impl","failed","ret(originalf,resultf)");
  contains("step_impl","scalar_error_rollback","ret(roriginal,rreturned)");
  contains("step_impl","semantic_commit","ret(cnext,semantic_error_result)");
  const routes=[
    ["unary57_previous_142_commit_error_v1","request","native_targeted_grad_error_single_request"],
    ["unary57_commit_error_v1","request","unary57_error_single_request_v1"],
    ["f64axis_commit_error_v1","request","unary57_error_single_request_v1"],
    ["native_targeted_grad_commit_error","r41_sm_guard_request","unary57_error_single_request_v1"]];
  for(const [name,label,pred] of routes)contains(name,label,'{"function":"'+pred+'"}');
  const predicate142=F.native_targeted_grad_error_single_request.body;
  const predicate57=F.unary57_error_single_request_v1.body;
  need(predicate142.includes('v26:u64 = const() {"value":142}')&&predicate142.includes("v27:bool = compare.eq(v25,v26)")
    &&predicate142.includes("v28:bool = bool.and(v23,v27)")&&predicate142.includes("v49:u64 = select(v46,v47,v48)"),
    "complete142 predicate false conjunction for actual150");
  need(predicate57.includes('v22:u64 = const() {"value":57}')&&predicate57.includes("v23:bool = compare.eq(v21,v22)")
    &&predicate57.includes("v47:bool = bool.and(v46,v23)")&&predicate57.includes("v55:u64 = select(v52,v53,v54)"),
    "complete57 predicate false conjunction for actual150");
  const fill=await read(I.current_fill),command=await read(I.current_command),native=await read(I.native_worker);
  need(fill.includes('zero_division_status:u64 = const() {"value":7}')&&fill.includes("branch refuse_division zero_divisor(el_s) calculate("),
    "new zero divisor is ordinary7 before current element write");
  contains("rankn_i64_default_tensor","empty_gate","branch empty validate(eg_s,eg_node) fill(");
  contains("ua2019_entry","b54",'v765:u64 = const() {"value":24}');
  contains("rankn_i64_dim_previous_command","start",'binary_opcode:u64 = const() {"value":150}');
  need(command.includes('ac_six:u64 = const() {"value":6}')&&I.refusal_status===7,"current opcode150 action4..6 entry");
  need(same(C.native_contract,I.expected_actual_native_gate)&&C.native_contract.preserve_complete_Owner_on_refusal===true
    &&C.native_contract.next_success_after_every_refusal_preserves_complete_Owner===true,"original actual rollback and next-success gates retained");
  need(native.includes("next_success"),"complete native worker retains next-success checks");
  return {schema:"heptatorch.i64-divrem.original-owner-transaction-review.v1",status:"PASS_SOURCE_CAUSAL_ROLLBACK_PATH_ONLY",
    input:inputPin,whole_inputs:reads.sort((a,b)=>a.path.localeCompare(b.path)),checks:checks.length,complete_checked_predicates:checks.slice().sort(),
    original_function_facts:Object.fromEntries(Object.entries(F).map(([n,x])=>[n,{unit:x.unit,identity:x.identity,UTF16_string_offset:x.UTF16_string_offset}])),
    readonly_preflight_closure:closed,exact_complete_blocks:evidence,
    complete_semantic_request_predicates:{opcode142:predicate142,opcode57:predicate57},
    complete_semantic_commit_router:F.native_targeted_grad_commit_error.body,
    conclusion:{no_additional_HIA_change_required_for_current_opcode150_status7:true,
      complete_trial_dropped_and_original_Owner_returned:true,all_four_commit_exceptions_exclude_opcode150:true,
      semantic_request_opcodes:[142,57],empty_output_skips_fill:true,
      scope:"Whole original source causality only. No native rollback observation or numeric qualification is transferred."},
    actual_native_gate:C.native_contract,authority:{CPython_executed:false,HIA_compiled:false,native_HIA_executed:false,
      actual_Owner_rollback_observed:false,numeric_qualification:false,full_PyTorch_qualification:false}};
}
