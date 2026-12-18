"""Complete public lookup effects for original public counts0/1 and ranks0..4.
All conclusions retain the original admitted descriptor/memory domain and
normal-return semantics. No numerical/native qualification is inferred.
"""
import hashlib,json,re

def need(v,m):
    if not v:raise ValueError("original public lookup effects: "+m)

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def prove_lookup_effects(actual,old,partition,readonly,binary):
    g=partition.load_guard()
    before=b'  v87:u64 = const() {"value":1}\n  v88:bool = compare.ne(v86,v87)\n'
    after=(b'  public_count:u64 = call(v86) {"function":"native_softmin_protocol_public_count"}\n'
           b'  v87:u64 = const() {"value":0}\n  v88:bool = compare.eq(public_count,v87)\n')
    alias=actual["rankn_previous_public_node"];header=b"fn rankn_previous_public_node("
    need(alias.startswith(header),"whole actual lookup alias declaration")
    renamed=b"fn public_node("+alias[len(header):]
    need(renamed.count(after)==1 and renamed.replace(after,before,1)==old["public_node"],"whole original public lookup inverse")
    need(old["public_node"].count(before)==1 and header+old["public_node"].replace(before,after,1)[len(b"fn public_node("):]==alias,"whole original public lookup forward roundtrip")
    need(actual["resolve_handle"]==old["resolve_handle"] and actual["terror"]==old["terror"],"whole original resolver and error writer")
    error_proof=binary.successful_validation_readonly(actual,old,partition,lambda b:hashlib.sha256(b).hexdigest())
    pure=readonly.readonly_closure(actual,("getw","dptr","so_uget","so_tensor_live","native_softmin_protocol_public_count"),g)
    declared,entry,blocks=g.parse(actual["resolve_handle"]);error_blocks=[]
    for label,(_,lines) in blocks.items():
        for i,line in enumerate(lines):
            m=g.ASSIGN.fullmatch(line)
            if not m:continue
            if m[3]=="call":
                target=json.loads(m[5])["function"]
                if target=="terror":
                    need(i==len(lines)-2 and lines[-1]=="  ret("+m[1]+")\n","every resolver error call immediately returns original zero")
                    error_blocks.append(label)
                else:need(target in pure["complete_function_bodies"],"every other resolver call readonly")
            else:need(m[3] in readonly.READONLY_OPS,"no other resolver write")
    need(error_blocks==["b7"],"entire single original resolver error block")
    zero_vm=g.GuardVM(actual,inline={"so_tensor_live","so_slot_lookup"},max_steps=256)
    state=g.Symbol("original-lookup-state")
    need(zero_vm.run("so_tensor_live",(state,0))==0,"actual zero handle cannot be a live Tensor")
    count_proofs=[]
    for count in (0,1):
        vm=g.GuardVM(actual,max_steps=128)
        value=vm.run("native_softmin_protocol_public_count",(count,))
        need(value==count and (value==0)==(count!=1),"exact original public visibility decision")
        count_proofs.append(dict(count=count,evidence=vm.evidence()))
    token=g.Symbol("original-public-token")
    handle=g.Symbol("resolved-nonzero-handle",minimum=1)
    row=g.Symbol("actual-live-Tensor-row",minimum=1,maximum=g.U64_MAX-64)
    node=g.Symbol("actual-node-index")
    pointer=g.Symbol("actual-complete-descriptor",minimum=1,maximum=g.U64_MAX-672)
    next_index=g.Symbol("original-next-index",minimum=1)
    owned=g.Symbol("original-owned-word")
    descriptor_handle=g.Symbol("descriptor-Tensor-handle")
    original_error=g.Symbol("original-existing-error",minimum=1)
    rank=g.Symbol("original-rank",minimum=0,maximum=4)
    cases=[]
    for initial_error in (0,1):
      for resolution in ("zero-without-error","zero-with-error","nonzero-without-error"):
       for live in (0,1):
        for public_count in (0,1):
         paths={}
         for subject,bodies,root in (("actual",actual,"public_node"),("canonical-body-with-same-read-observations",old,"public_node")):
          def make_vm():
            effects=[]
            error=original_error if initial_error else 0
            vm=None
            def apply_error(code,origin):
                need(code==1,"the original lookup failure code")
                if vm.current_error==0:vm.current_error=1;effects.append(dict(origin=origin,error=1))
                return 0
            def resolve(args):
                need(args==(state,token),"original opaque token preserved")
                if resolution=="zero-with-error":apply_error(1,"original-resolve_handle")
                return handle if resolution=="nonzero-without-error" else 0
            def tensor(args):
                need(args[0]==state and args[1] in (0,handle),"actual resolved handle origin")
                if args[1]==0:return 0
                return row if live else 0
            def uget(args):
                need(args==(state,g.add(row,48)),"only live Tensor node index")
                return node
            def dp(args):
                need(args==(state,node),"actual resolved node descriptor")
                return pointer
            def get(args):
                need(args[0]==state,"unchanged state origin")
                where=args[1]
                if where==0:return vm.current_error
                if where==8:return next_index
                for off,value in ((0,rank),(304,owned),(192,descriptor_handle),(200,public_count)):
                    if where==g.add(pointer,off):return value
                raise ValueError("unadmitted lookup word "+str(args))
            def terror(args):
                need(args==(state,1),"original lookup error arguments")
                return apply_error(1,"original-public_node")
            vm=g.GuardVM(bodies,readers={"getw":get,"dptr":dp,"so_uget":uget,"so_tensor_live":tensor},
                delegates={"resolve_handle":resolve,"terror":terror},
                inline={"public_node","rankn_previous_public_node","native_softmin_protocol_public_count"}&set(bodies),
                max_steps=1024)
            vm.current_error=error;vm.lookup_effects=effects
            return vm
          def check(value,vm):
            if value==0:
                need(vm.current_error!=0,"a zero lookup preserves a prior error or records original error1")
            else:
                need(value==node and vm.current_error==0 and not vm.lookup_effects,
                    "every nonzero lookup return has no state write")
            return dict(value=partition.serial(value,g),error=partition.serial(vm.current_error,g),
                writes=vm.lookup_effects,success_implies_no_state_write=value==0 or not vm.lookup_effects)
          proof=partition.complete(g,make_vm,root,(state,token),check,maximum_leaves=128,maximum_attempts=1023)
          paths[subject]=proof
         def outcomes(p):
            return sorted(json.dumps(dict(choices=x["choices"],verification=x["verification"]),sort_keys=True)
                for x in p["leaves"])
         need(outcomes(paths["actual"])==outcomes(paths["canonical-body-with-same-read-observations"]),
              "all full actual and original-body failure/result/effect partitions agree")
         cases.append(dict(initial_error_nonzero=initial_error,resolution=resolution,
             actual_live_row_nonzero=live,original_public_count=public_count,paths=paths))
    return dict(schema="heptatorch.original3335-actual-public-lookup-effects.r147.v1",
        status="PASS_COMPLETE_LOOKUP_RESULT_AND_ERROR_EFFECT_PARTITIONS",
        actual=pin(alias),canonical=pin(old["public_node"]),whole_alias_and_visibility_inverse=True,
        complete_forward_roundtrip=True,original_public_counts=[0,1],original_rank_interval=[0,4],
        original_error_writer=error_proof,complete_readonly_callees=pure,
        original_resolver=pin(actual["resolve_handle"]),resolver_error_blocks=error_blocks,
        every_nonzero_resolver_return_has_no_write=True,
        complete_zero_handle_proof=zero_vm.evidence(),public_count_proofs=count_proofs,
        complete_cases=len(cases),completed_leaves=sum(p["leaf_count"] for c in cases for p in c["paths"].values()),
        cases=cases,unfinished_branches=0,discarded_branches=0,
        shared_guard_changed=False,first_failure_side_effects_retained=True,
        repeated_successful_lookup_readonly=True,
        common_actual_reader_observations_explicit=True,
        actual_vs_canonical_Tensor_owner_semantics_not_proved_by_this_helper=True,
        prerequisite="The existing original Owner/memory domain and independently bound actual lookup observations",
        independent_memory_safety_or_termination_certificate=False,
        native_executed=False,Torch_executed=False,original35_qualified=False)
