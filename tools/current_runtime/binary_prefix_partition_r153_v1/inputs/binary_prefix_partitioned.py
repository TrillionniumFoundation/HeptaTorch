"""Complete actual binary prefixes for the original four operations and dtype domain.
Every added validation is tied to the original whole validation body. The first
failure remains an opaque original validation effect; repeated successful
validations are admitted only after their complete no-write proof.
"""
import itertools
import re

def need(v,m):
    if not v: raise ValueError("actual3397 binary prefix: "+m)

def identity(body,sha):
    return dict(bytes=len(body),sha256=sha(body))

def closure(actual,root):
    pending=[root];found=set()
    while pending:
        n=pending.pop()
        if n in found: continue
        need(n in actual,"complete readonly call closure "+n)
        found.add(n)
        pending.extend(x.decode() for x in re.findall(rb'call\([^\n]*\)\s+\{"function":"([^"]+)"\}',actual[n]))
    return sorted(found)

def successful_validation_readonly(actual,old,partition,sha):
    g=partition.load_guard()
    alias="rankn_previous_valid"
    renamed=actual[alias].replace(("fn "+alias+"(").encode(),b"fn valid(",1)
    need(renamed==old["valid"] and actual["terror"]==old["terror"],"entire original valid and error writer")
    allowed={"const","call","buffer.load","bit.and","bit.or","bit.xor","bool.and","bool.or","bool.not",
        "compare.eq","compare.ge","compare.gt","compare.le","compare.lt","compare.ne","int.add.wrap",
        "int.sub.wrap","int.mul.wrap","int.div.checked","int.rem.checked","int.shl.checked","int.shr.checked","int.cast","select"}
    names=set(closure(actual,"getw"))|set(closure(actual,"dptr"))
    readers={}
    for name in sorted(names):
        body=actual[name]
        ops={x.decode() for x in re.findall(rb'^  \w+:\w+ = ([A-Za-z0-9_.]+)\(',body,re.M)}
        need(ops<=allowed and not re.search(rb'buffer\.(?:store|fill|resize)',body),"complete successful validation reader "+name)
        readers[name]=dict(identity(body,sha),operations=sorted(ops))
    S=g.Symbol("validation-state");X=g.Symbol("arbitrary-original-node");N=g.Symbol("next-index",minimum=1)
    D=g.Symbol("original-complete-descriptor-address",minimum=1,maximum=g.U64_MAX-672)
    terror_cases=[]
    for existing_error in (0,1):
        E=g.Symbol("original-error-argument")
        def make_terror_vm():
            writes=[]
            def get(args):
                need(args==(S,0),"original error word only")
                return 0 if existing_error==0 else g.Symbol("existing-nonzero-error",minimum=1)
            def put(args):
                need(args==(S,0,E),"unchanged original error write")
                writes.append(partition.serial(args,g));return g.Symbol("ignored-put-result")
            vm=g.GuardVM(actual,readers={"getw":get},delegates={"putw":put},inline={"terror"},max_steps=128)
            vm.error_writes=writes;return vm
        def check_terror(value,vm):
            need(value==0 and len(vm.error_writes)==(1 if existing_error==0 else 0),
                 "whole original error writer always returns zero and preserves prior error")
            return dict(returned=value,writes=vm.error_writes)
        terror_cases.append(partition.complete(g,make_terror_vm,"terror",(S,E),check_terror))
    facts=[]
    for error,owned in itertools.product((0,1),(0,1)):
        def make_vm():
            def get(args):
                need(args[0]==S,"original validation state")
                if args[1]==0:return 0 if error==0 else g.Symbol("nonzero-original-error",minimum=1)
                if args[1]==8:return N
                need(args[1]==g.add(D,304),"owned flag from original descriptor")
                return 0 if owned==0 else g.Symbol("nonzero-owned-flag",minimum=1)
            def dp(args):
                need(args==(S,X),"unchanged original dptr arguments");return D
            def terror(args):
                need(args==(S,1),"unchanged original error1");vm.error_effects.append(dict(arguments=partition.serial(args,g)))
                return 0
            vm=g.GuardVM(actual,readers={"getw":get,"dptr":dp},delegates={"terror":terror},inline={alias},max_steps=256)
            vm.error_effects=[];return vm
        def check(value,vm):
            need(value in (0,1),"whole original valid boolean result")
            need(value!=1 or not vm.error_effects,"every successful validation path has no error write")
            return dict(returned=value,error_effects=vm.error_effects,success_implies_no_writes=value!=1 or not vm.error_effects)
        proof=partition.complete(g,make_vm,alias,(S,X),check)
        proof.update(original_error_nonzero=error,owned_nonzero=owned);facts.append(proof)
    return dict(original_body=identity(old["valid"],sha),actual_alias=identity(actual[alias],sha),
        complete_declaration_inverse=True,complete_success_readonly_closure=readers,
        all_symbolic_zero_bound_and_owned_partitions=facts,
        complete_original_error_writer_return_proofs=terror_cases,
        failure_effects_not_assumed_readonly=True,success_returns_one_without_any_state_write=True,
        original_valid_body_not_changed=True)

def prove_binary(actual,old,basis,partition):
    sha=basis.sha
    valid=successful_validation_readonly(actual,old,partition,sha)
    lookup=basis_lookup_domain(actual,old,partition,sha)
    alias="halfscalar2975_previous_binary"
    prefix=("fn "+alias+"(").encode()
    need(actual[alias].startswith(prefix),"complete retained binary declaration")
    normalized=b"fn binary("+actual[alias][len(prefix):]
    need(prefix+normalized[len(b"fn binary("):]==actual[alias],"whole retained alias declaration inverse")
    retained=basis.resource_binary_path(dict(actual,binary=normalized),old)
    need(actual["public_f64_binary"]==old["public_f64_binary"],"complete unchanged terminal binary")
    g=partition.load_guard()
    S=g.Symbol("original-state");L=g.Symbol("original-left-node",minimum=1);R=g.Symbol("original-right-node",minimum=1)
    LP=g.Symbol("complete-left-descriptor",minimum=1,maximum=g.U64_MAX-672)
    RP=g.Symbol("complete-right-descriptor",minimum=1,maximum=g.U64_MAX-672)
    original_operations=(1,2,3,4)
    need(original_operations==tuple(range(1,5)),"complete original finite operation interval")
    DT=[g.Symbol("left-original-dtype",minimum=0,maximum=3),g.Symbol("right-original-dtype",minimum=0,maximum=3)]
    REQ=[g.Symbol("left-requires-grad"),g.Symbol("right-requires-grad")]
    RESULT=g.Symbol("unchanged-original-binary-result")
    facts=[]
    current_inline={"binary","f64binaryad_previous_binary","f64inplacead_previous_binary",alias}
    for O,left_valid,right_valid in itertools.product(original_operations,(0,1),(0,1)):
        records=[]
        for label,bodies,inline in (("actual",actual,current_inline),("canonical",old,{"binary"})):
            def make_vm():
                seen=[];effects=[];extra=[]
                def validation(args):
                    need(args[0]==S and args[1] in (L,R),"original validation arguments")
                    i=0 if args[1]==L else 1;value=(left_valid,right_valid)[i]
                    if args[1] in seen:
                        need(value==1 and valid["success_returns_one_without_any_state_write"],
                             "only repeated successful original validation is readonly")
                        extra.append(dict(node=partition.serial(args[1],g),returned=1))
                    else:
                        seen.append(args[1]);effects.append(dict(function="original-valid",arguments=partition.serial(args,g),returned=value))
                    return value
                def dp(args):
                    need(args[0]==S and args[1] in (L,R),"same descriptor state/node")
                    return LP if args[1]==L else RP
                def get(args):
                    need(args[0]==S and isinstance(args[1],g.Symbol),"original descriptor read")
                    p=args[1];i=0 if p.name==LP.name else 1
                    need(p.name in (LP.name,RP.name) and p.offset in (32,576),"only exact original dtype/requires fields")
                    return DT[i] if p.offset==576 else REQ[i]
                def dtype(args):
                    need(args[0]==S and args[1] in (L,R),"original dtype arguments")
                    return DT[0 if args[1]==L else 1]
                def terminal(args):
                    need(args==(S,O,L,R),"all four original terminal arguments")
                    effects.append(dict(function="public_f64_binary",arguments=partition.serial(args,g),returned=partition.serial(RESULT,g)))
                    return RESULT
                vm=g.GuardVM(bodies,readers={"dptr":dp,"getw":get,"tensor_dtype":dtype},
                    delegates={"valid":validation,"public_f64_binary":terminal},inline=inline,max_steps=1024)
                vm.route_effects=effects;vm.repeated_success_reads=extra;return vm
            expected=RESULT if left_valid and right_valid else 0
            def check(value,vm):
                need(value==expected,"exact original result for every prefix partition")
                expected_effects=[dict(function="original-valid",arguments=partition.serial((S,L),g),returned=left_valid)]
                if left_valid:expected_effects.append(dict(function="original-valid",arguments=partition.serial((S,R),g),returned=right_valid))
                if left_valid and right_valid:expected_effects.append(dict(function="public_f64_binary",arguments=partition.serial((S,O,L,R),g),returned=partition.serial(RESULT,g)))
                need(vm.route_effects==expected_effects,"identical first-failure effects or one unchanged original terminal")
                return dict(effect_sequence=vm.route_effects,repeated_successful_readonly_validations=vm.repeated_success_reads)
            proof=partition.complete(g,make_vm,"binary",(S,O,L,R),check)
            proof.update(origin=label);records.append(proof)
        facts.append(dict(operation=O,left_original_validation=left_valid,right_original_validation=right_valid,paths=records))
    return dict(schema="heptatorch.actual3397.original-resource-binary-prefixes.r150.v1",
        actual_root=identity(actual["binary"],sha),retained_alias=identity(actual[alias],sha),
        declaration_normalized_retained_guard_only=retained,
        normalized_alias_never_presented_as_actual_root=True,
        original_validation_success_readonly=valid,actual_valid_original_rank_domain=lookup,
        actual_prefix_bodies={n:identity(actual[n],sha) for n in sorted(current_inline)},
        unchanged_whole_terminal=identity(actual["public_f64_binary"],sha),
        original_operation_interval=[1,4],original_dtype_interval=[0,3],
        original_rank_interval=[0,4],all_original_validation_failures_preserved=True,
        complete_partitions=facts,extra_mutating_delegates=False,native_executed=False,
        numerical_or_owner_qualification_transferred=False)

def basis_lookup_domain(actual,old,partition,sha):
    g=partition.load_guard();S=g.Symbol("lookup-state");X=g.Symbol("lookup-node")
    P=g.Symbol("complete-original-descriptor",minimum=1,maximum=g.U64_MAX-672);facts=[]
    for status in (0,1):
        def make_vm():
            def original(args):need(args==(S,X),"entire original validation args");return status
            def dp(args):need(status==1 and args==(S,X),"only successful original descriptor");return P
            def get(args):need(status==1 and args==(S,P),"only original rank");return g.Symbol("original-rank",minimum=0,maximum=4)
            return g.GuardVM(actual,readers={"dptr":dp,"getw":get},delegates={"rankn_previous_valid":original},inline={"valid"},max_steps=128)
        def check(value,vm):need(value==status,"all original validation results and effects retained");return dict(returned=value)
        facts.append(partition.complete(g,make_vm,"valid",(S,X),check))
    return dict(actual=identity(actual["valid"],sha),original_alias=identity(actual["rankn_previous_valid"],sha),
        old_result_zero_or_one_exhausted=True,rank_interval=[0,4],complete_proofs=facts)
