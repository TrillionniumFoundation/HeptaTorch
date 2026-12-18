"""Prove the complete current binary wrappers on the original arithmetic domain.

No Tensor kernel is executed. Complete body pins constrain all paths; the
unchanged original bounded GuardVM proves every original operation/dtype cell
and all unsigned requires-grad comparison partitions. The old copysign/base
proof is executed unchanged on its actual complete retained body.
"""
import hashlib
import itertools
PINS = {
  "binary": {
    "bytes": 5074,
    "sha256": "d9c49f27ae3a01e726dbde1052fac27c3a483c990d523dbaf8465dab1b86a0cd"
  },
  "f64binaryad_previous_binary": {
    "bytes": 3908,
    "sha256": "fa6f0f634d365c55a43c54a3567baa26cbd6b02722e4c909116bc28a173d6c27"
  },
  "f64inplacead_previous_binary": {
    "bytes": 3951,
    "sha256": "674f6804174e2dd8935b98e76384a2da7101ab99857c78410a860e7f9abd12e6"
  },
  "halfscalar2975_previous_binary": {
    "bytes": 3794,
    "sha256": "4807993684b40526e5d241c0b49954d68dc7d78dba7bce2e194680a385e16960"
  },
  "rankn_previous_valid": {
    "bytes": 1244,
    "sha256": "edf3332ebd46e5646fb7a68e77ae60632b54baf2d33a349106e2de73fa009051"
  },
  "valid": {
    "bytes": 692,
    "sha256": "c000e0c516eb395221d6421ce5acac12d1357c46bfa3822ec2fbaefbb9598f94"
  },
  "getw": {
    "bytes": 809,
    "sha256": "ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a"
  },
  "dptr": {
    "bytes": 475,
    "sha256": "627f829d54a0c64dd485990989efbcb37d34f56b23d6e6e819dd110f9c12f038"
  },
  "tensor_dtype": {
    "bytes": 269,
    "sha256": "357e064da75d4c12f9d75e51647b993a8465a50f8aa2640cd805536a227ecc18"
  }
}
def need(value,message):
    if not value: raise ValueError("actual3395 binary domain: "+message)
def identity(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def prove(actual,canonical,basis,guard,dispatch):
    for name,pin in PINS.items():
        need(name in actual and identity(actual[name])==pin,"whole pinned current body: "+name)
    for name in ("dptr","getw","tensor_dtype"):
        need(actual[name]==canonical[name],"whole original read-only primitive: "+name)
    # This original proof establishes the complete rank0..4 valid delegation.
    # The legacy valid alias returns nonzero only through its no-write success
    # path; source errors are preserved by the first original call below.
    lookup=dispatch.lookup_domains(actual,canonical,guard)
    old_base=dispatch.rename(actual["halfscalar2975_previous_binary"],
                             "halfscalar2975_previous_binary","binary")
    inner=dict(actual);inner["binary"]=old_base
    retained=basis.resource_binary_path(inner,canonical)
    state=guard.Symbol("original-state")
    left=guard.Symbol("original-left-node",minimum=1)
    right=guard.Symbol("original-right-node",minimum=1)
    returned=guard.Symbol("opaque-original-binary-result")
    wrappers=("binary","f64binaryad_previous_binary","f64inplacead_previous_binary")
    inline=wrappers[1:]
    result=[]
    def one(operation,dt_left,dt_right,grad_left,grad_right,same_node,valid_case):
        l=left;r=left if same_node else right
        pleft=guard.Symbol("original-left-descriptor-address")
        pright=pleft if same_node else guard.Symbol("original-right-descriptor-address")
        left_success=valid_case!="left-failure"
        right_success=valid_case=="both-success"
        valid_calls=[];base_calls=[]
        def valid(args):
            need(len(args)==2 and args[0]==state and args[1] in (l,r),"original complete valid argument identity")
            valid_calls.append(args[1])
            successful=left_success if args[1]==l else right_success
            return guard.Symbol("original-nonzero-valid",minimum=1) if successful else 0
        def dptr(args):
            need(valid_case=="both-success" and args in ((state,l),(state,r)),
                 "only successful original nodes have descriptors inspected")
            return pleft if args[1]==l else pright
        def getw(args):
            need(valid_case=="both-success" and len(args)==2 and args[0]==state
                 and isinstance(args[1],guard.Symbol),"only symbolic descriptor field reads")
            address=args[1]
            need(address.name in (pleft.name,pright.name) and address.offset in (32,576),
                 "exact requires-grad or dtype field and no other read")
            is_left=address.name==pleft.name
            return ((grad_left if is_left else grad_right) if address.offset==32
                    else (dt_left if is_left else dt_right))
        def base(args):
            need(valid_case=="both-success" and args==(state,operation,l,r),
                 "all original binary operands and opcode reach retained whole body unchanged")
            base_calls.append(args)
            return returned
        vm=guard.GuardVM(actual,readers={"dptr":dptr,"getw":getw},
                         delegates={"valid":valid,"halfscalar2975_previous_binary":base},
                         inline=inline,max_steps=4096)
        value=vm.run("binary",(state,operation,l,r))
        if valid_case=="both-success":
            need(value==returned and len(base_calls)==1,"one retained body and exact opaque result")
            need(valid_calls==[l,r]*3,"all six additional successful validations are original read-only paths")
            need({x["function"] for x in vm.calls}<=set(inline)|{"valid","dptr","getw","halfscalar2975_previous_binary"},
                 "no Tensor kernel, record, error, allocator or mutation on original valid domain")
        else:
            wanted=[l] if valid_case=="left-failure" else [l,r]
            need(value==0 and not base_calls and valid_calls==wanted,
                 "original first failing valid call, return and error-order preserved")
            need({x["function"] for x in vm.calls}=={"valid"},"invalid operands perform no descriptor or kernel work")
        return dict(operation=operation if type(operation) is int else "all-u64",
                    left_dtype=dt_left,right_dtype=dt_right,
                    left_flag_partition=grad_left if type(grad_left) is int else "2..U64_MAX",
                    right_flag_partition=grad_right if type(grad_right) is int else "2..U64_MAX",
                    same_node=same_node,valid_case=valid_case,actual=vm.evidence())
    # Invalid prefix never reads operation/dtype/grad. Its one opaque opcode
    # therefore proves the entire u64 operation domain, not a sample.
    any_operation=guard.Symbol("unread-original-operation")
    for same_node,case in ((False,"left-failure"),(False,"right-failure"),(True,"left-failure")):
        result.append(one(any_operation,None,None,None,None,same_node,case))
    # Original arithmetic operation domain is exactly four values. All original
    # dtype pairs are explicit. Flag comparisons have exactly three disjoint
    # exhaustive u64 cells: {0}, {1}, and [2,U64_MAX].
    flag_cells=(0,1,guard.Symbol("original-flag-ge2",minimum=2))
    for op,dl,dr,gl,gr in itertools.product((1,2,3,4),range(4),range(4),flag_cells,flag_cells):
        result.append(one(op,dl,dr,gl,gr,False,"both-success"))
    for op,dtype,flag in itertools.product((1,2,3,4),range(4),flag_cells):
        result.append(one(op,dtype,dtype,flag,flag,True,"both-success"))
    need(len(result)==627,"complete invalid plus distinct and same-node partition")
    return dict(schema="heptatorch.current3395.original-binary-wrapper-domain.v1",
                status="PASS_CONDITIONAL_SOURCE_DOMAIN_ONLY",
                complete_actual_bodies=PINS,original_lookup_domain=lookup,
                retained_complete_base=retained,complete_cases=len(result),cases=result,
                original_binary_operations=[1,2,3,4],original_dtype_domain=[0,1,2,3],
                original_rank_interval=[0,4],requires_grad_partition=[[0,0],[1,1],[2,(1<<64)-1]],
                two_input_alias_partition=["same logical descriptor","distinct logical descriptors"],
                additional_validations_on_success_are_complete_old_no_write_success_paths=True,
                all_original_failure_order_return_and_delegation_arguments_preserved=True,
                no_Tensor_kernel_or_new_mutation_executed=True,native_qualified=False,
                current_F64_Half_and_new_op16_require_their_independent_gates=True)
