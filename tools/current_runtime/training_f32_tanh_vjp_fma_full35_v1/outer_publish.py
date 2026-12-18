"""Full-body old-domain proof for the actual publish wrapper chain.

The original command proof is retained. A single declared call normalization is
permitted only after proving that the complete current wrappers delegate to the
byte-identical original publish_tensor on the original low-rank domain.
"""
import hashlib,itertools,re
def need(v,m):
    if not v:raise ValueError("actual FMA publish domain: "+m)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
READ_OPS=frozenset(("bit.and","bit.or","bool.and","bool.or","buffer.load","call","compare.eq","compare.ge","compare.gt","compare.le","compare.lt","compare.ne","const","int.add.wrap","int.cast","int.div.checked","int.mul.wrap","int.rem.checked","int.shl.checked","int.shr.checked","int.sub.wrap","select"))
def readonly(actual,roots,basis):
    seen=set();todo=list(roots);records={}
    while todo:
        name=todo.pop()
        if name in seen:continue
        need(name in actual,"complete closed read-only callee "+name);seen.add(name)
        _,blocks=basis.blocks(actual[name]);callees=set();operations=set()
        for block in blocks.values():
            for line in block["lines"]:
                if line.startswith(("  ret(","  branch ","  jump ")):continue
                _,_,op,_,extra=basis.instruction(line);operations.add(op)
                need(op in READ_OPS,"no writes, allocation, error or external effect in complete read-only closure "+name)
                if op=="call":
                    need(set(extra)=={"function"},"explicit complete callee");callees.add(extra["function"])
        todo.extend(callees)
        records[name]=dict(**identity(actual[name]),callees=sorted(callees),operations=sorted(operations))
    return dict(roots=list(roots),complete_functions=len(records),functions=records,all_operations_read_only=True,no_external_calls=True)
def local_rank_cone(body,basis):
    entry,blocks=basis.blocks(body)
    need(entry=="start","actual local guard entry")
    # Every possible prefix branch either exits through the literal zero block
    # or reaches the complete fields block. Those prefixes are checked against
    # the whole frozen body before this lemma is used.
    need(blocks["start"]["lines"][-1]=="  branch v3 basic(start_s,start_node) zero()\n"
         and blocks["basic"]["lines"][-1]=="  branch v6 fields(basic_s,basic_node) zero()\n",
         "all local prefix paths enter the exact fields gate or return zero")
    field=blocks["fields"];defs={}
    for line in field["lines"][:-1]:
        name,kind,op,args,extra=basis.instruction(line)
        need(name not in defs,"unique complete field SSA")
        need(op in READ_OPS and (op!="call" or extra["function"] in ("getw","dptr")),"read-only local field prefix")
        defs[name]=(kind,op,args,extra)
    need(defs["v7"]==("u64","call",["fields_s","fields_node"],{"function":"dptr"})
         and defs["v8"]==("u64","call",["fields_s","v7"],{"function":"getw"})
         and defs["v66"]==("u64","const",[],{"value":4})
         and defs["v67"]==("bool","compare.gt",["v8","v66"],{}),
         "rank falsifier reads exactly the current node rank and compares it with four")
    def terms(name):
        row=defs[name]
        return set().union(*(terms(x) for x in row[2])) if row[1]=="bool.and" else {name}
    cone=terms("v98")
    need("v67" in cone and field["lines"][-1]=="  branch v98 parent(fields_s,fields_node,v14,v17) zero()\n",
         "false rank predicate dominates every successful local edge")
    need(blocks["zero"]["lines"]==['  v144:u64 = const() {"value":0}\n','  ret(v144)\n'],"literal complete local zero return")
    return dict(body=identity(body),original_rank_interval=[0,4],conjuncts=sorted(cone),
                exact_false_conjunct="v67 = rank > 4",all_other_field_values_arbitrary=True,
                all_success_paths_excluded=True,complete_zero_body=identity(blocks["zero"]["raw"]))
def selections(actual,canonical,basis,guard,dispatch):
    need(dispatch.rename(actual["rankn_previous_valid"],"rankn_previous_valid","valid")==canonical["valid"],
         "complete original valid body, not an assumed success stub")
    closures=readonly(actual,("ranknf64suffix_basic","ranknmmad3128_leaf","f64ranknfill3219_readonly_rankn_previous_valid"),basis)
    local=local_rank_cone(actual["ranknf64suffix_local"],basis)
    state=guard.Symbol("original-state");node=guard.Symbol("original-existing-node",minimum=1)
    pointer=guard.Symbol("original-node-descriptor")
    rank=guard.Symbol("arbitrary-original-rank",minimum=0,maximum=4)
    def dptr(args):
        need(len(args)==2 and args[0]==state,"original state descriptor reads")
        return guard.Symbol("original-descriptor-"+str(args[1]))
    def getrank(args):
        need(len(args)==2 and args[0]==state and isinstance(args[1],guard.Symbol)
             and args[1].offset==0,"only complete descriptor rank read")
        return rank
    # Check the complete selected CFG: all paths exit zero or enter ranks;
    # ranks sees both existing parents and returns zero for the full rank interval.
    _,sb=basis.blocks(actual["ranknmmad3128_selected"])
    need(set(sb)=={"start","kind","parents","ranks","no"},"all selected blocks covered")
    expected_edges={
      "start":"  branch v3 kind(start_s,start_node) no()\n",
      "kind":"  branch v22 parents(kind_s,kind_node,v4) no()\n",
      "parents":"  branch v37 ranks(parents_s,v25,v28) no()\n"}
    for block,edge in expected_edges.items():
        need(sb[block]["lines"][-1]==edge,"complete selected prefix edge "+block)
        for line in sb[block]["lines"][:-1]:
            _,_,op,_,extra=basis.instruction(line)
            need(op in READ_OPS and (op!="call" or extra["function"] in ("rankn_previous_valid","dptr","getw","ranknmmad3128_dtype")),
                 "no unaccounted selected-prefix effect")
    need(sb["no"]["lines"]==['  v50:u64 = const() {"value":0}\n','  ret(v50)\n'],"complete selected zero return")
    vm=guard.GuardVM(actual,readers={"dptr":dptr,"getw":getrank})
    value=vm.run("ranknmmad3128_selected",(state,guard.Symbol("existing-left-parent",minimum=1),guard.Symbol("existing-right-parent",minimum=1)),entry="ranks")
    need(value==0,"all low-rank parents exclude selected matmul route")
    selected=dict(complete_body=identity(actual["ranknmmad3128_selected"]),prefix_edges=expected_edges,all_early_paths_return_zero=True,ranks=vm.evidence())
    def zero(args):need(args==(state,node),"exact proven selector operands");return 0
    node_inline=("ranknf64suffix_previous_ranknmmad3128_node","ranknf64suffix_matmul_held_body")
    vm=guard.GuardVM(actual,inline=node_inline,delegates={"ranknmmad3128_selected":zero})
    need(vm.run("ranknmmad3128_node",(state,node))==0,"complete matmul node selector closes at proved false predicate")
    node_proof=vm.evidence()
    chain_inline=("ranknf64prefix_previous_ranknf64suffix_chain","ranknf64prefix_chain")
    vm=guard.GuardVM(actual,inline=chain_inline,delegates={"ranknf64suffix_local":zero})
    need(vm.run("ranknf64suffix_chain",(state,node))==0,"complete suffix/prefix chain false")
    chain_proof=vm.evidence()
    graph_rows=[]
    for dtype,leaf_result in itertools.product(range(4),(0,1,guard.Symbol("arbitrary-non-one-predicate-result",minimum=2))):
        def leaf(args):need(args==(state,node),"exact complete readonly leaf call");return leaf_result
        def dg(args):need(args==(state,node),"exact graph descriptor");return pointer
        def gg(args):
            need(args[0]==state and isinstance(args[1],guard.Symbol) and args[1].name==pointer.name,"exact graph field")
            need(args[1].offset in (0,576),"only rank and dtype on the proved graph path")
            return rank if args[1].offset==0 else dtype
        vm=guard.GuardVM(actual,readers={"dptr":dg,"getw":gg},inline=("ranknf64prefix_previous_ranknf64suffix_graph","ranknf64prefix_leaf"),
                         delegates={"ranknmmad3128_node":zero,"ranknf64suffix_chain":zero,"ranknmmad3128_leaf":leaf})
        need(vm.run("ranknf64suffix_graph",(state,node))==0,"whole graph selector zero for every readonly predicate partition")
        graph_rows.append(dict(dtype=dtype,leaf_result_partition=str(leaf_result),actual=vm.evidence()))
    detach_rows=[]
    for verdict in (0,1,guard.Symbol("non-one-readonly-verdict",minimum=2)):
        def valid(args):need(args==(state,node),"exact readonly valid operands");return verdict
        vm=guard.GuardVM(actual,readers={"dptr":dptr,"getw":getrank},delegates={"f64ranknfill3219_readonly_rankn_previous_valid":valid})
        need(vm.run("rankndetach3227_candidate",(state,node))==0,"whole low-rank detach predicate zero")
        detach_rows.append(vm.evidence())
    return dict(readonly_closures=closures,local_rank_falsifier=local,selected_matmul=selected,
                complete_matmul_node=node_proof,complete_suffix_chain=chain_proof,complete_graph=graph_rows,
                complete_detach=detach_rows,required_all_original_graph_ranks=[0,4],
                predicates_not_replaced_by_unproved_boolean_results=True)
def prove(actual,canonical,basis,guard,dispatch):
    for n,p in PINS.items():need(identity(actual[n])==p,"complete pinned publication body "+n)
    need(actual["publish_tensor"]==canonical["publish_tensor"],"whole original publish_tensor retained without edits")
    for n in ("getw","dptr","tensor_dtype","terror"):
        need(actual[n]==canonical[n],"whole unchanged original primitive "+n)
    predicates=selections(actual,canonical,basis,guard,dispatch)
    wrappers=("ranknf64legacy3_previous_int64mm2962_publish","rankndetach3227_previous_int64mm2962_publish",
              "ranknmmad3128_matmul_publish","ranknmm_restore_v1_publish","ranknmm_restore_v1_previous_publish","int64mm_v2_publish","ranknmm_restore_v1_dtype")
    state=guard.Symbol("original-state");node=guard.Symbol("original-published-result",minimum=1)
    pointer=guard.Symbol("original-result-descriptor")
    opaque=guard.Symbol("opaque-complete-original-publish-result")
    rows=[]
    for opcode,dtype in itertools.product(range(120),range(4)):
        calls=[]
        def valid(args):need(args==(state,node),"exact original valid operands");return 1
        def dptr(args):need(args==(state,node),"exact original result descriptor");return pointer
        def getw(args):need(args==(state,pointer),"only original rank field reached");return guard.Symbol("original-rank",minimum=0,maximum=4)
        def td(args):need(args==(state,node),"exact original dtype operands");return dtype
        def zero(args):need(args==(state,node),"exact proved selector operands");return 0
        def terminal(args):
            need(args==(state,node),"exact two original publication arguments")
            calls.append(args);return opaque
        vm=guard.GuardVM(actual,inline=wrappers,readers={"dptr":dptr,"getw":getw,"tensor_dtype":td},
                         delegates={"rankn_previous_valid":valid,"ranknf64suffix_chain":zero,"rankndetach3227_candidate":zero,"ranknmmad3128_selected":zero,"publish_tensor":terminal})
        need(vm.run("int64mm2962_publish",(state,node,opcode))==opaque and len(calls)==1,"single complete unchanged original publication and return")
        rows.append(dict(opcode=opcode,dtype=dtype,actual=vm.evidence()))
    failure_rows=[]
    fail_inline=set(wrappers)|{"publish_tensor","valid","rankn_previous_valid","terror","ranknf64suffix_chain",
        "ranknf64prefix_previous_ranknf64suffix_chain","ranknf64prefix_chain","ranknf64suffix_local",
        "rankndetach3227_candidate","f64ranknfill3219_readonly_rankn_previous_valid"}
    for opcode,kind in itertools.product(range(120),("existing-error-1","existing-error-other","zero-node","out-of-range","dead-node")):
        outcomes=[]
        for is_actual in (False,True):
            error=[1 if kind=="existing-error-1" else guard.Symbol("old-nonzero-error",minimum=2) if kind=="existing-error-other" else 0]
            target=0 if kind in ("existing-error-1","existing-error-other","zero-node") else 8 if kind=="out-of-range" else 1
            writes=[]
            def getw(args):
                need(args[0]==state,"original failed state")
                if args[1]==0:return error[0]
                if args[1]==8:return 8
                need(isinstance(args[1],guard.Symbol) and args[1]==guard.add(pointer,304) and kind=="dead-node","only original dead descriptor live word")
                return 0
            def dp(args):need(args==(state,1) and kind=="dead-node","only bounded original dead descriptor");return pointer
            def put(args):
                need(args==(state,0,1) and error[0]==0,"only complete original first-error write")
                writes.append(args);error[0]=1;return 0
            bodies=actual if is_actual else canonical
            vm=guard.GuardVM(bodies,readers={"getw":getw,"dptr":dp},inline=fail_inline if is_actual else {"valid","terror"},delegates={"putw":put},max_steps=4096)
            value=vm.run("int64mm2962_publish" if is_actual else "publish_tensor",(state,target,opcode) if is_actual else (state,target))
            need(value==0,"complete failed publication returns original zero")
            outcomes.append((value,error[0],writes,vm.evidence()))
        need(outcomes[0][:3]==outcomes[1][:3],"all original failure/error writes and return unchanged")
        failure_rows.append(dict(opcode=opcode,kind=kind,original=outcomes[0][3],actual=outcomes[1][3]))
    current=b'  v1940:u64 = call(v1916,v1924,v1920) {"function":"int64mm2962_publish"}\n'
    previous=b'  v1940:u64 = call(v1916,v1924) {"function":"publish_tensor"}\n'
    body=actual[dispatch.LEGACY]
    need(body.count(current)==1 and previous not in body,"one complete current b122 publication call")
    normalized=body.replace(current,previous,1)
    need(normalized.count(previous)==1 and normalized.replace(previous,current,1)==body,"full single publication call normalization inverse")
    normalized_actual=dict(actual);normalized_actual[dispatch.LEGACY]=normalized
    retained=dispatch.retained_bodies(normalized_actual,canonical,basis)
    return dict(schema="heptatorch.fma3395.original-publish-domain.v1",status="PASS_CONDITIONAL_SOURCE_DOMAIN_ONLY",
                complete_pins=PINS,proven_selector_closure=predicates,success_cases=len(rows),success_paths=rows,
                failure_cases=len(failure_rows),failure_paths=failure_rows,
                whole_original_publish=identity(actual["publish_tensor"]),original_retained_body_proof=retained,
                actual_call=identity(current),original_call=identity(previous),
                complete_single_call_inverse=True,all_other_original_command_bytes_and_predicates_retained=True,
                source_normalization_is_not_a_runtime_modification=True,
                domain=dict(opcodes=[0,119],dtypes=[0,1,2,3],all_original_graph_ranks=[0,4],original_public_count=[0,1]),
                native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)

PINS = {
  "publish_tensor": {
    "bytes": 1732,
    "sha256": "70d58608335c6ef51adb51cc3258dd35034ff9aafa036756c4b10297fd1dc227"
  },
  "int64mm2962_publish": {
    "bytes": 957,
    "sha256": "5f9726f4556b4e3b5141f0d15cadbf05b8feda73cf40e966b75640fc95cf4be3"
  },
  "ranknf64legacy3_previous_int64mm2962_publish": {
    "bytes": 1866,
    "sha256": "995035d0053f00ba8050fe4d3e623653aa69ad2903ddb9865a8ee1d0540a5115"
  },
  "rankndetach3227_previous_int64mm2962_publish": {
    "bytes": 1419,
    "sha256": "7d6eb71e9d83443a644349437aaa912a3804cdb13aa17da2719c0f909847349e"
  },
  "ranknmmad3128_matmul_publish": {
    "bytes": 696,
    "sha256": "67ca874803654a09bbc1563d9dc4a7414d0bd3b8f6b3cf2aa65390ebaadac8de"
  },
  "ranknmm_restore_v1_publish": {
    "bytes": 10254,
    "sha256": "ebca1690a00db1eb4a1d2accf6ae808e537c7e6fd9c0cfd61cd3184387871a1e"
  },
  "ranknmm_restore_v1_previous_publish": {
    "bytes": 1247,
    "sha256": "6e12876f40b7308f5b701303f9c03f5260921d9dde3c3e4070c867e4d115c640"
  },
  "int64mm_v2_publish": {
    "bytes": 10243,
    "sha256": "212d6a0d692e4dccd51068abc1a92e8acbe7847243c19f4a3fc11e499251a523"
  },
  "ranknmm_restore_v1_dtype": {
    "bytes": 596,
    "sha256": "ccea3dc31549439ae392f336d6b173c3e4d9d6f08ff609c4c024f41571fd4d5e"
  },
  "ranknf64suffix_local": {
    "bytes": 6403,
    "sha256": "61c6b17b9ee1a1c3a7a3e99831a58013279ec30ca0550e4dced3ad69517422a2"
  },
  "ranknmmad3128_selected": {
    "bytes": 2362,
    "sha256": "93e62309c2dba303bd10a3d8a95901d74721cc773054fbd29a050172af6e35c9"
  },
  "ranknf64suffix_chain": {
    "bytes": 534,
    "sha256": "acfe1ba9dda64ca2bb7e2ead7f49e71ed8c4c9969d2659e9a3baea7ff9622eda"
  },
  "ranknf64prefix_previous_ranknf64suffix_chain": {
    "bytes": 1839,
    "sha256": "3844ff569695214237f08455cde29234231833433e4fdcea98b6d38b4b645bdf"
  },
  "ranknf64prefix_chain": {
    "bytes": 1130,
    "sha256": "f4f507d85262f3f4e6a5f2fd94b075941741f32b5813a41c36abb4a035c6e14d"
  },
  "ranknf64suffix_graph": {
    "bytes": 533,
    "sha256": "273a8ff8834326ece1e5c47d2feb01bb4283aba9f822be32a64f93e16b1132b2"
  },
  "ranknf64prefix_previous_ranknf64suffix_graph": {
    "bytes": 1154,
    "sha256": "ed6de3274fd101443dd69b73c6d5861be8b637872a9c4e7f96f4e83389de77e3"
  },
  "ranknf64prefix_leaf": {
    "bytes": 1031,
    "sha256": "872718287a0b9c3e554b8d963e5621f571937453560f7f1521f05f74548acc3c"
  },
  "ranknmmad3128_node": {
    "bytes": 1597,
    "sha256": "3693d017dc09b872442b4e638005d3e497fcda72b2f6b404134c73cce6b5c31a"
  },
  "ranknf64suffix_previous_ranknmmad3128_node": {
    "bytes": 4997,
    "sha256": "bb3125f5cf94bb53c0f83a1b708057fc24880e15ced807b6be3400469802552b"
  },
  "ranknf64suffix_matmul_held_body": {
    "bytes": 5052,
    "sha256": "2294518c8493f1749502e7129a56887d6c33d34a1e4dc1ce591bb3845ee03562"
  },
  "rankndetach3227_candidate": {
    "bytes": 900,
    "sha256": "a9b40d2623a826840f216d5774d448023401d04365fe283fe36d422a283cc052"
  },
  "rankn_previous_valid": {
    "bytes": 1244,
    "sha256": "edf3332ebd46e5646fb7a68e77ae60632b54baf2d33a349106e2de73fa009051"
  },
  "f64ranknfill3219_readonly_rankn_previous_valid": {
    "bytes": 1238,
    "sha256": "a8de43e04b367c58d498d908d9468422d4c4a66cbaa42e1d2d7906072309f885"
  }
}
