"""Complete current-image relation and bounded original low-rank dtype paths.

Historical800 is an inverse input, never a current executable or PASS receipt.
The current source keeps all original arithmetic kernels. New shared routes are
bound explicitly; full finite numerical, Owner and resource gates remain required.
"""
import hashlib,importlib.util,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
BASELINE="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
SUM="650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35"
ROUTE_PROOF="e4645ef6d41833ebba3a3efb3da4d1821d2bce5379f1547e7a0e9c94f2b9a86b"
ROUTE_PARSER="75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9"
VALID="c000e0c516eb395221d6421ce5acac12d1357c46bfa3822ec2fbaefbb9598f94"
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,pin,name,bind):
    raw=bind(path,pin);spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(bind(path,pin)==raw,"loaded source remains complete and exact")
    return value
def closure(functions,name,parser):
    visited,pending,external=set(),[name],set()
    while pending:
        name=pending.pop()
        if name in visited:continue
        if name not in functions:external.add(name);continue
        visited.add(name);pending.extend(parser.calls(functions[name]))
    return visited,external
def restore(source,bind):
    bind(Path(__file__).resolve())
    m=load(ROOT/"tests/common2019_sum_f32_v1/source_binding.py",SUM,"dtype2019_whole_inverse",bind)
    r=load(ROOT/"tests/common2019_same_f64_5088_v1/source_binding.py",ROUTE_PROOF,"dtype2019_original_command_proof",bind)
    h=load(ROOT/"tests/common2019_same_f64_5088_v1/command_routes.py",ROUTE_PARSER,"dtype2019_complete_route_parser",bind)
    baseline,whole=m.restore_canonical(source,bind)
    _,actual=m.functions(source,2019);_,original=m.functions(baseline,800)
    need(sha(actual["valid"])==VALID and
         m.rename(actual["rankn_previous_valid"],"rankn_previous_valid","valid")==original["valid"],
         "complete original valid body is retained; the only wrapper adds rank>4 rejection")
    kernels={}
    for root,old_count,new_count in (("half_mul_tensor",76,77),
                                     ("half_addsub_tensor",71,72),("half_div_tensor",72,73)):
        old,oe=closure(original,root,m);new,ne=closure(actual,root,m)
        changed={n for n in new&set(original) if actual[n]!=original[n]}
        added=new-set(original)
        need(len(old)==old_count and len(new)==new_count and changed=={"valid"}
             and added=={"rankn_previous_valid"} and old<=new
             and oe==ne=={"round_f16","round_bf16"},
             "entire original/current arithmetic dependency closure: "+root)
        need(all(actual[n]==original[n] for n in old-{"valid"}),
             "every original arithmetic/helper body remains whole-byte identical")
        kernels[root]=dict(original_dependencies=old_count,current_dependencies=new_count,
            unchanged_bodies={n:sha(actual[n]) for n in sorted(old-{"valid"})},
            only_changed_body="valid",valid_body_sha256=VALID,
            retained_original_valid_sha256=sha(actual["rankn_previous_valid"]),
            added_functions=sorted(added),imported_helpers=sorted(ne),
            required_observed_rank_domain=[0,4])
    priority,external=closure(actual,"half_mul_priority",m)
    need(len(priority)==14 and not external and all(actual[n]==original[n] for n in priority),
         "all14 original singleton and physical-order priority bodies")
    for name in ("public_f64_binary","half_mul_previous_binary","half_mul_cast",
                 "half_mul_element","half_addsub_element","half_div_element",
                 "integer_pointwise_axis_order","integer_pointwise_compare_axes"):
        need(actual[name]==original[name],"whole original dtype/arithmetic route: "+name)
    _,ab=h.blocks(actual["binary"]);_,ob=h.blocks(original["binary"])
    added_blocks={"unified_copysign","unified_copysign_dtype","unified_copysign_mixed",
                  "unified_copysign_same","unified_copysign32","unified_copysign64"}
    need(set(ab)==set(ob)|added_blocks,"all and only new copysign dispatch blocks")
    for label in ob:
        body=ab[label]["raw"]
        if label=="validate_right":
            old=b"failure() route(s2,o2,l2,r2)"
            new=b"failure() unified_copysign(s2,o2,l2,r2)"
            need(body.count(new)==1,"one exact new binary guard")
            body=body.replace(new,old,1)
        need(body==ob[label]["raw"],"whole original binary block: "+label)
    guard=ab["unified_copysign"]["lines"]
    need(guard[-1]=="  branch uc_iscopy unified_copysign_dtype(uc_sc,uc_lc,uc_rc) route(uc_sc,uc_oc,uc_lc,uc_rc)\n",
         "all four original arithmetic arguments preserved")
    copysign=h.partition_guard(guard[:-1],"uc_oc","uc_iscopy",lambda op:op==16)
    before=b"  v85:bool = bool.or(rejected_f64,v84)\n"
    after=(b"  rejected_half:bool = bool.and(v84,other_f64_command)\n"
           b"  v85:bool = bool.or(rejected_f64,rejected_half)\n")
    need(actual["to_command"].count(after)==1 and
         actual["to_command"].replace(after,before,1)==original["to_command"],
         "entire explicit Half/BF16 as_strided admission expansion")
    _,tb=h.blocks(actual["to_command"])
    lines=tb["b2"]["lines"]
    need(lines[0]=='  v43:u64 = call(v15,v20) {"function":"tensor_dtype"}\n',
         "one whole original dtype read in typed command dispatcher")
    typed={}
    for dtype in range(7):
        row={}
        for opcode in (108,109,110,111,112,113,114):
            values=h.pure(lines[1:-1],{"v43":dtype,"v19":opcode})[0]
            # This is an explicit changed route, not an assertion of old refusal equivalence.
            need(values["rejected_half"]==(values["v84"] and values["other_f64_command"]),
                 "exact whole Half guard predicate")
            row[str(opcode)]=dict(half_dtype=values["v84"],
                other_f64_command=values["other_f64_command"],rejected=values["v85"])
        typed[str(dtype)]=row
    commands=r.command_routes(actual,original,m,h)
    # The fixture's unary opcode3 is a separate route; the math-only route
    # proof above explicitly excludes it and is not relabelled as a unary proof.
    args=tuple(("argument",i) for i in range(6));name="command";unary_prefix=[]
    def read_opcode(target,operands):
        if target!="getr":return False,None
        need(operands==(args[0],args[3]),"unary wrapper reads only original64bit opcode")
        return True,3
    while name!="softmin_protocol_previous_command":
        need(name in actual and name not in [q["function"] for q in unary_prefix]
             and len(unary_prefix)<64,"finite actual unary command prefix")
        target,operands,path=h.trace(actual[name],args,read_opcode)
        need(operands==args,"all six original unary packet arguments preserved")
        unary_prefix.append(dict(function=name,sha256=sha(actual[name]),target=target,path=path))
        name=target
    need(len(unary_prefix)==47,"all47 actual opcode3 prefix wrappers")
    unary_changes={}
    for name in ("unary","half_neg_tensor","typed_relu_tensor",
                 "native_parameterized_elu_unary","native_parameterized_leaky_unary"):
        unary_changes[name]=dict(current_sha256=sha(actual[name]),
            historical_sha256=sha(original[name]) if name in original else None,
            unchanged=name in original and actual[name]==original[name])
    need(not unary_changes["half_neg_tensor"]["unchanged"] and
         not unary_changes["typed_relu_tensor"]["unchanged"],
         "physical-index changes are recorded explicitly rather than hidden")
    return baseline,dict(schema="heptatorch.current2019.dtype-fixture.complete-source-relation.v1",
        source_sha256=SOURCE,historical_source_sha256=BASELINE,
        complete_current_to800=whole,arithmetic_closures=kernels,
        complete_unchanged_priority14={n:sha(actual[n]) for n in sorted(priority)},
        current_binary_guard=copysign,original_arithmetic_operations=[1,2,3,4],
        original_arithmetic_blocks_and_arguments_unchanged=True,
        actual_nonunary_command_routes=commands,
        actual_opcode3_prefix=unary_prefix,current_unary_body_changes=unary_changes,
        unary_body_changes_not_claimed_universally_equivalent=True,
        actual_dtype_to_command_guard=typed,
        Half_BF16_as_strided111_is_an_explicit_admission_extension=True,
        original_fixture_refusal_expectations_not_implicitly_rewritten=True,
        whole_shared_owner_routes=whole["changed_current_sum_dependencies"],
        required_observed_rank_domain=[0,4],required_observed_dtype_domain=list(range(7)),
        required_observed_graph_operations=[0,3,44],required_observed_public_counts=[0,1],
        required_maximum_Tensor_and_Saved_byte_offset=1073741824,
        all_numerical_Owner_transaction_and_resource_gates_still_required=True,
        historical_source_is_inverse_input_only=True,historical_PASS_transferred=False,
        source_relation_is_not_universal_behavior_equivalence=True,native_executed=False)
