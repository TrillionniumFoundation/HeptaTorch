"""Actual fixed3397 command-argument prefixes on the original ordinary tensor domain.

Every original 480 opcode/dtype predicate is executed unchanged on the retained
whole original tail. The actual prefix proof covers the existing resource
opcode domain 0..119 except independently qualified unary opcode3, all U64
positions, original dtype0..3 and rank0..4. Every call and branch uses the
complete actual HIA body. Read-only selectors are proved, never guessed.

This conditional source proof requires the original admitted Owner/descriptor
domain and the explicit lookup observation relation. It does not qualify native
numerics, termination, memory safety, or the independent unary3 implementation.
"""
import hashlib,json,re

TERMINAL="unifiedhalf2876_previous_command_argument"
PREFIXES=("command_argument","ranknf64legacy3_previous_command_argument",
    "rankndetach3227_previous_command_argument","ranknmmad3128_previous_command_argument",
    "f64zero3143_previous_argument","f64clonejoin_previous_argument",
    "f64sgd2971_previous_command_argument","ranknmm_restore_v1_previous_argument",
    "int64mm_v1_previous_argument","halfmmad2962_previous_command_argument",
    "trainingf64_previous_command_argument")
INLINE=PREFIXES+("rankndetach3227_candidate","f64sgd2971_selected",
    "ranknmm_restore_v1_dtype","tensor_dtype","public_node")
OPCODE_CELLS=((0,2),(4,7),(8,8),(9,9),(10,17),(18,18),(19,19),(20,31),(32,32),(33,119))
EARLY_REQUIRED=((8,1),(9,1),(18,1),(19,1),(32,1),(32,2))

def need(value,message):
    if not value:raise ValueError("actual3397 original argument: "+message)

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def whole_tail(actual,old,basis,dispatch):
    alias=actual[TERMINAL];head=("fn "+TERMINAL+"(").encode()
    need(alias.startswith(head) and alias.count(head)==1,"one complete retained alias declaration")
    normal=b"fn command_argument("+alias[len(head):]
    need(head+normal[len(b"fn command_argument("):]==alias,"whole retained alias header inverse")
    labeled=dict(actual);labeled["command_argument"]=normal
    proof=dispatch.command_argument_domain(labeled,old,basis)
    need(proof["complete_cases"]==480 and len(proof["cases"])==480,
        "all original 120 by 4 argument predicates remain intact")
    return dict(actual_retained_alias=pin(alias),normalized_retained_body=pin(normal),
        canonical_original_body=pin(old["command_argument"]),whole_header_inverse=True,
        retained_alias_is_not_the_actual_entry=True,
        unchanged_original480_predicate=proof)

def prefix_inventory(actual,g,readonly):
    rows={}
    for name in INLINE+(TERMINAL,"scalar_previous_command_argument"):
        declared,entry,blocks=g.parse(actual[name]);need(declared==name,"whole actual declaration")
        calls=set();ops=set()
        for label,(_,lines) in blocks.items():
            need(lines,"nonempty whole block")
            for i,line in enumerate(lines):
                if g.EDGE.fullmatch(line) or re.fullmatch(r"  ret\([A-Za-z_][A-Za-z0-9_]*\)\n",line):
                    need(i==len(lines)-1,"one complete final terminator")
                    continue
                m=g.ASSIGN.fullmatch(line)
                need(m is not None and i<len(lines)-1,"complete whole instruction")
                ops.add(m[3])
                need(m[3] in readonly.READONLY_OPS,"no direct write or unknown operation")
                if m[3]=="call":
                    extra=json.loads(m[5])
                    need(set(extra)=={"function"},"one static call target")
                    calls.add(extra["function"])
            need(g.EDGE.fullmatch(lines[-1]) or re.fullmatch(r"  ret\([A-Za-z_][A-Za-z0-9_]*\)\n",lines[-1]),
                "complete whole block terminator")
        rows[name]=dict(pin(actual[name]),entry=entry,blocks=len(blocks),calls=sorted(calls),operations=sorted(ops))
    return rows

def required_failure_proofs(actual,old,partition):
    g=partition.load_guard();state=g.Symbol("same-original-state")
    token=g.Symbol("same-original-public-token")
    previous_error=g.Symbol("original-prior-error",minimum=1)
    facts=[]
    for opcode,position in EARLY_REQUIRED:
      for had_error in (False,True):
       paths={}
       for subject,bodies,root in (("actual-retained-whole-tail",actual,TERMINAL),
                                  ("canonical-whole-tail",old,"command_argument")):
        effects=[];vm=None
        def lookup(args):
            need(args==(state,token),"the same original public token")
            if vm.current_error==0:
                vm.current_error=1;effects.append(dict(error=1,origin="proved-original-public-lookup"))
            return 0
        def get(args):
            need(args==(state,0),"only original error word may be observed")
            return vm.current_error
        vm=g.GuardVM(bodies,readers={"getw":get},delegates={"public_node":lookup},
            inline={"scalar_previous_command_argument"},max_steps=512)
        vm.current_error=previous_error if had_error else 0
        value=vm.run(root,(state,opcode,position,token))
        need(value==0 and sum(c["function"]=="public_node" for c in vm.calls)==1,
            "every actual early lookup tuple is a required original public lookup")
        need(vm.current_error==(previous_error if had_error else 1),
            "complete original zero return and first-error semantics")
        paths[subject]=dict(returned=value,error=partition.serial(vm.current_error,g),
            writes=list(effects),evidence=vm.evidence())
       need({k:v for k,v in paths["actual-retained-whole-tail"].items() if k!="evidence"}==
            {k:v for k,v in paths["canonical-whole-tail"].items() if k!="evidence"},
            "whole original failure bodies preserve exact return and writes")
       facts.append(dict(opcode=opcode,position=position,prior_error_nonzero=had_error,paths=paths))
    return dict(complete_required_tuples=[list(x) for x in EARLY_REQUIRED],complete_cases=len(facts),
        full_actual_and_canonical_bodies_executed=True,source_only=True,cases=facts)

def prove_prefixes(actual,partition,readonly,f64,lookup):
    g=partition.load_guard()
    need(f64["status"]=="PASS_COMPLETE_F64_GUARD_REJECTION_ON_ORIGINAL_DTYPE_DOMAIN"
        and f64["unfinished_branches"]==f64["discarded_branches"]==0,
        "completed same-source F64/Half selector proof")
    need(lookup["status"]=="PASS_COMPLETE_LOOKUP_RESULT_AND_ERROR_EFFECT_PARTITIONS"
        and lookup["unfinished_branches"]==lookup["discarded_branches"]==0,
        "completed same-source public lookup result/effect proof")
    inventory=prefix_inventory(actual,g,readonly)
    pure=readonly.readonly_closure(actual,("dptr","getw","tensor_dtype",
        "f64ranknfill3219_readonly_rankn_previous_valid","ranknmm_restore_v1_dtype","f64sgd2971_selected"),g)
    need(set(range(120))-{3}=={x for lo,hi in OPCODE_CELLS for x in range(lo,hi+1)},
        "the complete original resource opcode population")
    need(all(OPCODE_CELLS[i][1]<OPCODE_CELLS[i+1][0] for i in range(len(OPCODE_CELLS)-1)),
        "disjoint ordered full opcode cells")
    positions=((0,0),(1,1),(2,2),(3,3),(4,g.U64_MAX))
    need(positions[0][0]==0 and positions[-1][1]==g.U64_MAX
        and all(positions[i][1]+1==positions[i+1][0] for i in range(len(positions)-1)),
        "entire unsigned position domain without sampling")
    state=g.Symbol("same-original-state")
    token=g.Symbol("same-original-public-token")
    node=g.Symbol("same-resolved-original-node",minimum=1)
    pointer=g.Symbol("same-complete-original-descriptor",minimum=1,maximum=g.U64_MAX-672)
    rank=g.Symbol("original-rank",minimum=0,maximum=4)
    dtype=g.Symbol("original-dtype",minimum=0,maximum=3)
    old_return=g.Symbol("unchanged-effectful-original-tail-return")
    prior_error=g.Symbol("original-prior-error",minimum=1)
    detach_return=g.Symbol("entire-readonly-detach-validator-return")
    cases=[]
    for olo,ohi in OPCODE_CELLS:
     for plo,phi in positions:
      for outcome in ("success","zero-new-error","zero-prior-error"):
       opcode=g.Symbol("original-opcode",minimum=olo,maximum=ohi)
       position=g.Symbol("original-position",minimum=plo,maximum=phi)
       args=(state,opcode,position,token)
       def make_vm():
        vm=None;events=[]
        def resolved(operands):
            need(operands==(state,token),"same state and original opaque token at every lookup")
            vm.lookup_calls+=1
            if outcome=="success":return node
            if vm.current_error==0:
                vm.current_error=1
                events.append(dict(event="original-lookup-error",error=1))
            return 0
        def descriptor(operands):
            need(operands==(state,node),"complete descriptor belongs to the original resolved node")
            return pointer
        def get(operands):
            need(operands[0]==state,"same original state for every descriptor read")
            if operands[1]==pointer:return rank
            if operands[1]==g.add(pointer,576):return dtype
            raise ValueError("unadmitted original prefix word "+str(operands))
        def rejected_f64(operands):
            need(operands==(state,node),"same-source proved F64 rejection arguments")
            return 0
        def rejected_half(operands):
            need(operands==(state,node),"same-source proved Half rejection arguments")
            return 0
        def detach(operands):
            need(operands==(state,node),"complete readonly detach validator arguments")
            return detach_return
        def terminal(operands):
            need(operands==args,"all four complete original arguments preserved in order")
            need(vm.lookup_calls==0 or outcome=="success",
                "a failed prefix lookup never reaches the original tail")
            events.append(dict(event="same-entire-effectful-original-tail",arguments=partition.serial(operands,g),
                arbitrary_U64_return=partition.serial(old_return,g),all_original_side_effects_preserved=True))
            vm.tail_calls+=1
            return old_return
        vm=g.GuardVM(actual,readers={"dptr":descriptor,"getw":get,
            "f64ad_node_valid":rejected_f64,"halfclone2806_selected":rejected_half,
            "f64ranknfill3219_readonly_rankn_previous_valid":detach},
            delegates={"rankn_previous_public_node":resolved,TERMINAL:terminal},
            inline=INLINE,max_steps=4096)
        vm.current_error=prior_error if outcome=="zero-prior-error" else 0
        vm.lookup_calls=0;vm.tail_calls=0;vm.semantic_events=events
        return vm
       def check(value,vm):
        if vm.lookup_calls and outcome!="success":
            need(olo==ohi and plo==phi and (olo,plo) in EARLY_REQUIRED,
                "every early lookup failure is one of the full old required tuples")
            need(value==0 and vm.tail_calls==0 and vm.lookup_calls==1,
                "one original failed lookup, zero return, no later side effect")
            need(vm.current_error==(prior_error if outcome=="zero-prior-error" else 1),
                "original failure error state retained")
            expected=[] if outcome=="zero-prior-error" else [dict(event="original-lookup-error",error=1)]
            need(vm.semantic_events==expected,"exact first-error writes only")
            classification="same-proved-original-required-lookup-failure"
        else:
            need(value==old_return and vm.tail_calls==1,
                "one whole original tail with its arbitrary return and every original effect")
            need(len(vm.semantic_events)==1 and vm.semantic_events[0]["event"]=="same-entire-effectful-original-tail",
                "all successful prefix lookups and selectors are readonly")
            classification="same-entire-original-tail"
        return dict(classification=classification,lookup_calls=vm.lookup_calls,tail_calls=vm.tail_calls,
            error=partition.serial(vm.current_error,g),semantic_events=vm.semantic_events,
            same_arguments_and_return=True,no_unproved_selector_assumption=True)
       proof=partition.complete(g,make_vm,"command_argument",args,check,
            maximum_leaves=128,maximum_attempts=1023)
       cases.append(dict(opcode_bounds=[olo,ohi],position_bounds=[plo,phi],lookup_outcome=outcome,proof=proof))
    return dict(status="PASS_COMPLETE_ACTUAL_PREFIXES_ON_ORIGINAL_RESOURCE_DOMAIN",
        whole_actual_functions=inventory,complete_readonly_callees=pure,
        opcode_cells=[list(c) for c in OPCODE_CELLS],opcode_population=119,
        positions="all U64",position_cells=[list(c) for c in positions],
        dtype_interval=[0,3],rank_interval=[0,4],complete_cases=len(cases),
        completed_leaves=sum(x["proof"]["leaf_count"] for x in cases),cases=cases,
        unfinished_branches=0,discarded_branches=0,
        all_original_effectful_tail_arguments_and_returns_preserved=True,
        all_extra_successful_lookups_and_selectors_readonly=True,
        every_first_failure_retains_original_error_side_effect=True,
        arbitrary_readonly_validator_returns_not_assumed_zero_or_one=True,
        actual_opcode3_requires_its_existing_independent_unary_gate=True)

def prove(actual,old,basis,dispatch,partition,readonly,lookup_helper,binary):
    retained=whole_tail(actual,old,basis,dispatch)
    f64=readonly.prove_f64_rejection(actual,partition)
    lookup=lookup_helper.prove_lookup_effects(actual,old,partition,readonly,binary)
    failure=required_failure_proofs(actual,old,partition)
    prefix=prove_prefixes(actual,partition,readonly,f64,lookup)
    return dict(schema="heptatorch.original35.actual3397-argument-domain.r150.v1",
        status="PASS_CONDITIONAL_ORIGINAL_RESOURCE_ARGUMENT_DOMAIN",
        retained_original480_predicate=retained,F64_and_Half_clone_rejection=f64,
        public_lookup_result_and_effects=lookup,complete_required_lookup_failures=failure,
        actual_prefixes=prefix,original480_predicate_unchanged=True,
        original480_predicate_cases=retained["unchanged_original480_predicate"]["complete_cases"],
        actual_entry_presented_as_actual_entry=True,
        actual_function_bodies_simplified=False,original_predicates_waived=False,
        all_extra_successful_observations_proved_readonly=True,
        first_failure_return_and_error_side_effects_preserved=True,
        required_prerequisites=[
            "Original admitted normal Tensor Owner and descriptor/memory domain",
            "Independently bound actual/canonical lookup observations as stated in the complete lookup helper",
            "Normal return semantics of complete readonly calls; no separate termination claim",
            "Actual opcode3 remains bound to its existing independent unary gate"],
        source_only=True,native_executed=False,Torch_executed=False,
        independent_memory_safety_certificate=False,original33_qualified=False,original35_qualified=False)
