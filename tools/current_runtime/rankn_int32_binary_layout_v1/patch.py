#!/usr/bin/env python3
"""Repair private Int32 generic byte strides over the exact frozen2375 source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
CURRENT=HERE.parent
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
LEDGER_SHA="fd94e04029e56ee9c9a529d01af3ffccfe7ef4fe77a51e8cdf42dce60f85d3c5"
BINARY_PATCH_SHA="68f7847b6407f3e3e5e3a53536956fb50afbaaae40a072d8e6725d23dde3a225"
PARENT_SHA="6ef9da0805e89ec8ee556fddaeb8c985121dcd12861ea22b064d6a5fd0928ddd"
PARENTS=(2375,)
ADDED=("rankn_int32_binary_permuted_strides","rankn_int32_binary_reorder",
       "rankn_int32_binary_layout")
CHANGED=("rankn_int32_binary_tensor",)
TOOLS={
    "tools/current_runtime/dual_autograd_v1/compose.py":
        "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "tools/current_runtime/typed_owned_sgd_v1/compose.py":
        "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "tools/current_runtime/rankn_roll_actual_v1/compose.py":
        "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
}


def need(ok,reason):
    if not ok:
        raise ValueError("complete Int32 binary layout: "+reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path=Path(path).resolve(strict=True)
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary complete single-link source")
    raw=path.read_bytes()
    after=path.lstat()
    fields=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")
    need(len(raw)==before.st_size and
         all(getattr(before,name)==getattr(after,name) for name in fields),"stable complete source bytes")
    return raw


def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def edit(original,edits):
    raw,positions=original,[]
    for row in edits:
        before,after,count=row["before"].encode(),row["after"].encode(),row["count"]
        need(before!=after and type(count) is int and count>0 and raw.count(before)==count,
             "each exact complete-source edit count")
        cursor=0
        for _ in range(count):
            at=raw.index(before,cursor)
            raw=raw[:at]+after+raw[at+len(before):]
            positions.append((at,before,after))
            cursor=at+len(after)
    inverse=raw
    for at,before,after in reversed(positions):
        need(inverse[at:at+len(after)]==after,"every exact original inverse position")
        inverse=inverse[:at]+before+inverse[at+len(after):]
    need(inverse==original,"whole original source inverse")
    return raw


def static_sources():
    inputs={}
    def capture(path,expected=None):
        path=Path(path).resolve(strict=True)
        raw=read(path)
        fact=identity(raw)
        need(expected is None or all(fact[k]==v for k,v in expected.items()),
             "complete fixed source: "+str(path))
        need(inputs.setdefault(str(path),fact)==fact,"repeated entire source unchanged")
        return raw
    ledger=json.loads(capture(HERE/"source-edits.json",dict(sha256=LEDGER_SHA)))
    need(ledger["schema"]=="heptatorch.int32-binary-layout.complete-source-derivations.v1"
         and ledger["parent_functions"]==list(PARENTS)
         and ledger["parent_source_sha256"]==PARENT_SHA and ledger["result_functions"]==2378
         and ledger["added_functions"]==list(ADDED) and ledger["changed_functions"]==list(CHANGED)
         and ledger["new_opcodes"]==[] and ledger["opcode"]==150 and ledger["version"]==1
         and ledger["actions"]=={"1":"add","2":"sub","3":"mul"}
         and ledger["dtype_id"]==7 and ledger["dtype_width"]==4 and ledger["geometry_width"]==8,
         "one explicit original parent and one private32 layout path")
    need(ledger["layout_policy"]==dict(name="private-int32-checked-positive-byte-strides",
         byte_step=4,byte_quotient=4,metadata_word_bytes=8,
         maximum_generic_accumulated_bytes="9223372036854775807",
         zero_extent_sets_accumulator_to_zero=True,
         C_byte_2pow64_remains_explicit_native_domain_gap=True,
         all_existing_I64_and_F32_bodies_unchanged=True,full_binary_contract="HOLD",
         universal_default_layout_compatibility=False),
         "B truth correction retains the explicit existing finite C-domain gap")
    need(set(ledger["complete_source_tools"])==set(TOOLS),"complete source parser and call-auditor census")
    for path,pin in TOOLS.items():
        need(ledger["complete_source_tools"][path]==dict(sha256=pin),"independent exact source-tool pin")
        capture(ROOT/path,dict(sha256=pin))
    primitives=load(CURRENT/"dual_autograd_v1/compose.py","int32_layout_full_functions")
    parser=load(CURRENT/"typed_owned_sgd_v1/compose.py","int32_layout_full_ssa")
    prior=ledger["complete_prior_binary"]
    need(prior["patch_path"]=="tools/current_runtime/rankn_int32_binary_v1/patch.py"
         and prior["patch"]["sha256"]==BINARY_PATCH_SHA
         and prior["source_ledger_path"]=="tools/current_runtime/rankn_int32_binary_v1/source-edits.json",
         "entire frozen original binary derivation")
    capture(ROOT/prior["patch_path"],prior["patch"])
    binary=load(ROOT/prior["patch_path"],"int32_layout_complete_original_binary")
    previous,previous_bodies,previous_inputs=binary.static_sources()
    capture(ROOT/prior["source_ledger_path"],prior["source_ledger"])
    need(previous["kernels"]==prior["kernels"] and previous["command"]==prior["command"]
         and previous["added_functions"]==prior["added_functions"]==list(binary.ADDED)
         and previous["changed_functions"]==prior["changed_functions"]==list(binary.CHANGED)
         and previous["original_fixed_helpers"]==ledger["original_fixed_helpers"],
         "all original binary bodies, controls and complete helper census retained")
    for path,fact in previous_inputs.items():
        capture(path,fact)
    originals,derived={},{}
    rows=ledger["whole_original_derivations"]
    need(tuple(rows)==(*ADDED,*CHANGED),"three complete private helpers and one complete caller inverse")
    for name,row in rows.items():
        raw=capture(ROOT/row["original_path"],row["original_source"])
        bodies=primitives.functions(raw)
        need(b"".join(bodies.values())==raw and row["original_name"] in bodies,
             "every byte of the original HIA container")
        original=bodies[row["original_name"]]
        need(identity(original)==row["original"],"complete original selected function")
        body=edit(original,row["edits"])
        need(identity(body)==row["derived"] and tuple(primitives.functions(body))==(name,),
             "whole private derivation and original inverse: "+name)
        need(primitives.abi(body)==primitives.abi(original),"complete original native callable ABI")
        originals[row["original_name"]]=original
        derived[name]=body
    need(originals[CHANGED[0]]==previous_bodies["added"][CHANGED[0]],
         "the entire changed caller is the frozen binary implementation")
    frozen={}
    need(set(ledger["frozen_current_layout_helpers"])=={
        "rankn_i64_default_permuted_strides","rankn_i64_empty_permuted_strides",
        "rankn_i64_empty_normalize_strides","rankn_f32_binary_layout","rankn_f32_binary_reorder"},
        "current empty-aware64 helper chain and current32 legacy gateway are explicit")
    for name,row in ledger["frozen_current_layout_helpers"].items():
        raw=capture(ROOT/row["path"],row["source"])
        need(tuple(primitives.functions(raw))==(name,) and identity(raw)==row["function"],
             "complete unchanged current receiving layout body")
        frozen[name]=raw
    need(frozen["rankn_i64_default_permuted_strides"]!=
             originals["rankn_i64_default_permuted_strides"]
         and frozen["rankn_f32_binary_layout"]==originals["rankn_f32_binary_layout"]
         and frozen["rankn_f32_binary_reorder"]==originals["rankn_f32_binary_reorder"],
         "the historical strict template is distinct from the current preserved empty-aware64 body")
    kernels=capture(HERE/"kernels.hepta",ledger["kernels"])
    tensor=capture(HERE/"tensor.hepta",ledger["tensor"])
    added=primitives.functions(kernels)
    need(tuple(added)==ADDED and b"".join(added.values())==kernels
         and all(added[name]==derived[name] for name in ADDED) and tensor==derived[CHANGED[0]],
         "all complete emitted HIA bytes equal the four whole original derivations")
    strides=added[ADDED[0]]
    need(strides.count(b'byte_step:u64 = const() {"value":4}')==1
         and strides.count(b'wr_data_width:u64 = const() {"value":4}')==1
         and strides.count(b'width:u64 = const() {"value":8}')==1
         and strides.count(b'wr_eight:u64 = const() {"value":8}')==1
         and b'int.div.checked(wr_bytes,wr_data_width)' in strides
         and b'int.mul.wrap(wr_position,wr_eight)' in strides
         and b'int.mul.wrap(current_axis,wr_eight)' in strides
         and b'signed_max:u64 = const() {"value":9223372036854775807}' in strides,
         "only byte accumulation and quotient use32 bits; every geometry word and capacity bound is unchanged")
    need(set(primitives.direct(strides))=={"getw","putw","rankn_i64_binary_strides","terror"}
         and added[ADDED[1]].count(b'"function":"hold_release"')==1
         and added[ADDED[1]].count(b'"function":"rankn_f32_binary_permutation"')==1
         and added[ADDED[1]].count(b'"function":"rankn_int32_binary_permuted_strides"')==1
         and added[ADDED[2]].count(b'"function":"rankn_int32_binary_reorder"')==1
         and tensor.count(b'"function":"rankn_int32_binary_layout"')==1
         and not any(b'"function":"rankn_i64_empty_' in raw for raw in added.values()),
         "one private checked stride chain retains complete permutation, release and constructor behavior")
    for name,body in {**added,CHANGED[0]:tensor}.items():
        parser.check_ssa(name,body)
        need(len(primitives.abi(body)["parameters"])<=16,"bounded full native signature")
        need(not re.search(rb"\b(?:float|f32|f64)\.",body),"integer and raw geometry operations only")
    capture(Path(__file__).resolve())
    capture(HERE/"README.md")
    for path,fact in inputs.items():
        need(identity(read(path))==fact,"all complete source inputs stable")
    return ledger,dict(originals=originals,derived=derived,added=added,kernels=kernels,
        tensor=tensor,frozen=frozen,binary=binary,previous=previous,
        previous_bodies=previous_bodies),inputs


def check_sources():
    ledger,bodies,inputs=static_sources()
    primitives=load(CURRENT/"dual_autograd_v1/compose.py","int32_layout_control_functions")
    parser=load(CURRENT/"typed_owned_sgd_v1/compose.py","int32_layout_control_ssa")
    rejected=[]
    def reject(label,action):
        try:
            action()
        except (AssertionError,ValueError,KeyError):
            rejected.append(label)
        else:
            raise AssertionError("accepted changed complete32 layout source: "+label)
    reject("truncated-complete-function",lambda:primitives.functions(bodies["kernels"][:-4]))
    reject("duplicate-complete-function",lambda:primitives.functions(
        bodies["kernels"]+bodies["added"][ADDED[0]]))
    reject("unparsed-source-suffix",lambda:primitives.functions(bodies["kernels"]+b"# extra\n"))
    strict=bodies["added"][ADDED[0]]
    duplicate=edit(strict,[dict(before="  wr_data_width:u64 =",after="  wr_eight:u64 =",count=1)])
    reject("duplicate-SSA",lambda:parser.check_ssa(ADDED[0],duplicate))
    wrong_arity=edit(strict,[dict(before="shape_error(ca_s)",after="shape_error(ca_s,ca_rank)",count=1)])
    reject("wrong-block-arity",lambda:parser.check_ssa(ADDED[0],wrong_arity))
    def changed(label,name,before,after):
        raw=bodies["tensor"] if name==CHANGED[0] else bodies["added"][name]
        modified=edit(raw,[dict(before=before,after=after,count=1)])
        reject(label,lambda:need(identity(modified)==ledger["whole_original_derivations"][name]["derived"],
                                "entire exact private function identity"))
    changed("wrong-byte-start-width",ADDED[0],
        'byte_step:u64 = const() {"value":4}','byte_step:u64 = const() {"value":8}')
    changed("wrong-byte-quotient-width",ADDED[0],
        "int.div.checked(wr_bytes,wr_data_width)","int.div.checked(wr_bytes,wr_eight)")
    changed("wrong-geometry-word-width",ADDED[0],
        'wr_eight:u64 = const() {"value":8}','wr_eight:u64 = const() {"value":4}')
    changed("removed-positive-byte-capacity",ADDED[0],
        "compare.le(ca_bytes,maximum)","compare.le(ca_bytes,ca_bytes)")
    changed("old-unspecialized-layout-route",CHANGED[0],
        '"function":"rankn_int32_binary_layout"','"function":"rankn_f32_binary_layout"')
    changed("lost-permutation-hold-release",ADDED[1],
        '"function":"hold_release"','"function":"node_release"')
    changed("changed-original-input-admission",CHANGED[0],
        'call(s,left) {"function":"rankn_int32_unary_admit"}',
        'call(s,left) {"function":"rankn_i64_binary_admit"}')
    need(len(rejected)==12,"all twelve complete source/SSA/layout controls rejected")
    prior=bodies["binary"].check_sources()
    need(prior["status"]=="PASS_COMPLETE_INT32_BINARY_SOURCE_INVERSES"
         and prior["rejected_source_control_count"]==7 and prior["prior_unary_source_control_count"]==7,
         "all original binary and unary controls still required")
    for path,fact in inputs.items():
        need(identity(read(path))==fact,"every complete source remains unchanged after controls")
    return dict(schema="heptatorch.int32-binary-layout.static-source.v1",
        status="PASS_COMPLETE_INT32_BINARY_LAYOUT_SOURCE_INVERSES",
        whole_original_function_inverses=4,added_functions=list(ADDED),changed_functions=list(CHANGED),
        rejected_source_controls=rejected,rejected_source_control_count=12,
        complete_prior_binary_source=prior,original_current_I64_and_F32_bodies_unchanged=True,
        existing_C_byte_domain_gap_preserved=True,full_binary_contract="HOLD",
        complete_parent_reconstruction_required=True,parent_reconstructed_by_this_patch=False,
        source_only=True,native_executed=False,actual_Torch_executed=False,runtime_qualified=False,
        full_pytorch_rewrite_complete=False,inputs=inputs)


def apply(parent,parent_functions=2375):
    need(parent_functions in PARENTS and identity(parent)["sha256"]==PARENT_SHA,
         "the exact entire original2375 source")
    ledger,bodies,inputs=static_sources()
    primitives=load(CURRENT/"dual_autograd_v1/compose.py","int32_layout_receiving_functions")
    parser=load(CURRENT/"typed_owned_sgd_v1/compose.py","int32_layout_receiving_ssa")
    auditor=load(CURRENT/"rankn_roll_actual_v1/compose.py","int32_layout_receiving_call_audit")
    before=primitives.functions(parent)
    need(len(before)==parent_functions and HEADER+b"".join(before.values())==parent,
         "all2375 original ordered native function bodies")
    need(not set(ADDED)&set(before),"all three private layout names vacant")
    for name,body in bodies["frozen"].items():
        need(before[name]==body,"whole original current I64/F32 layout helper retained: "+name)
    prior=bodies["previous_bodies"]
    binary=bodies["binary"]
    for name,body in prior["added"].items():
        need(before[name]==body,"all four full original Int32 binary functions")
    need(before[binary.CHANGED[0]]==prior["command"],"entire original binary command unchanged")
    for name,body in prior["originals"].items():
        expected=prior["command"] if name==binary.CHANGED[0] else body
        need(before[name]==expected,"whole original I64 binary implementation: "+name)
    for name,fact in ledger["original_fixed_helpers"].items():
        need(identity(before[name])==fact,"complete original fixed receiving helper: "+name)
    unary,ub=prior["unary"],prior["unary_bodies"]
    for name,body in ub["added"].items():
        need(before[name]==body,"all complete unary bodies unchanged")
    need(before[unary.CHANGED[0]]==ub["command"]
         and before["rankn_triidx32_make_descriptor"]==ub["constructor"],
         "the entire original unary command and private constructor are retained")
    for name,body in ub["byte_helpers"].items():
        need(before[name]==body,"each original full four-byte storage helper")
    original_views=before["rankn_views_admit"]
    private_views=ub["fill"].edit(original_views,ub["fill_ledger"]["dynamic_current_views"]["edits"])
    view_name=bodies["previous"]["current_private_view_admission"]["name"]
    need(before[view_name]==private_views,"the full actual original scoped view admission inverse")
    candidate=primitives.once(parent,before[CHANGED[0]],bodies["tensor"])+bodies["kernels"]
    after=primitives.functions(candidate)
    need(len(after)==2378 and tuple(after)==(*before,*ADDED)
         and {name for name in before if before[name]!=after[name]}==set(CHANGED)
         and HEADER+b"".join(after.values())==candidate and candidate.endswith(bodies["kernels"]),
         "one tensor callee change and three whole appended private bodies")
    inverse=primitives.once(candidate[:-len(bodies["kernels"])],bodies["tensor"],before[CHANGED[0]])
    need(inverse==parent,"every candidate byte reverses to the exact original2375 source")
    for name,body in bodies["added"].items():
        need(after[name]==body,"every complete new native body emitted without change")
    need(primitives.external(after)==primitives.external(before),"no new external runtime dependency")
    for name,body in after.items():
        parser.check_ssa(name,body)
        need(len(primitives.abi(body)["parameters"])<=16,"all complete native signatures bounded")
    rng_path=CURRENT/"integrated_is_set_to1317_v1/rng03.hepta"
    rng=read(rng_path)
    need(identity(rng)["sha256"]==unary.RNG_SHA,"whole fixed native dependency source")
    inputs[str(rng_path.resolve(strict=True))]=identity(rng)
    audit=auditor.audit(after,auditor.functions(rng))
    closures={name:primitives.closure(after,name) for name in (*ADDED,*CHANGED)}
    dependencies={name for closure in closures.values() for name in closure["functions"]
                  if name in before and name not in CHANGED}
    preserved={name:dict(identity=identity(before[name]),abi=primitives.abi(before[name]),
                         complete_receiving_body_unchanged=before[name]==after[name])
               for name in sorted(dependencies)}
    for path,fact in inputs.items():
        need(identity(read(path))==fact,"all complete source inputs unchanged after composition")
    return candidate,dict(schema="heptatorch.int32-binary-layout.complete-source.v1",
        status="PASS_COMPLETE_INT32_BINARY_LAYOUT_PARENT_AND_FUNCTION_INVERSES",
        parent=identity(parent),source=identity(candidate),parent_functions=parent_functions,functions=2378,
        added_functions=list(ADDED),changed_functions=list(CHANGED),new_opcodes=[],opcode=150,
        complete_parent_inverse=True,unchanged_parent_functions=2374,
        whole_original_function_inverses=ledger["whole_original_derivations"],
        frozen_current_I64_and_F32_layout_helpers=ledger["frozen_current_layout_helpers"],
        complete_prior_binary_dependency=ledger["complete_prior_binary"],
        original_fixed_helper_identities=ledger["original_fixed_helpers"],
        complete_receiving_dependency_bodies=preserved,complete_call_closures=closures,
        complete_call_audit=audit,layout_policy=ledger["layout_policy"],
        entire_private_views_inverse=dict(original=identity(original_views),derived=identity(private_views),
            edits=ub["fill_ledger"]["dynamic_current_views"]["edits"],complete_original_function_inverse=True),
        dtype_id=7,dtype_width=4,geometry_width=8,
        original_current_I64_and_F32_bodies_unchanged=True,
        original_command_constructor_fill_input_and_output_ownership_unchanged=True,
        existing_C_byte_domain_gap_preserved=True,full_binary_contract="HOLD",
        parent_reconstructed_by_this_patch=False,complete_parent_reconstruction_required=True,
        source_only=True,native_executed=False,actual_Torch_executed=False,runtime_qualified=False,
        full_pytorch_rewrite_complete=False,inputs=inputs)


def main():
    need(__debug__,"all complete source assertions enabled")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent",type=Path)
    parser.add_argument("--parent-functions",type=int,choices=PARENTS)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    if args.parent is None:
        need(args.parent_functions is None,"static checking has no claimed complete native parent")
        report=check_sources()
        args.output.parent.mkdir(parents=True,exist_ok=True)
        with args.output.open("x") as stream:
            stream.write(json.dumps(report,indent=2,sort_keys=True)+"\n")
    else:
        need(args.parent_functions is not None,"the explicit complete original parent profile")
        source,report=apply(read(args.parent),args.parent_functions)
        args.output.mkdir(parents=True,exist_ok=False)
        (args.output/"aggregate.hepta").write_bytes(source)
        (args.output/"source-admission.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
        need(read(args.output/"aggregate.hepta")==source,"whole emitted native source readback")
    print(json.dumps({name:report[name] for name in ("status","native_executed","runtime_qualified")},
                     sort_keys=True))


if __name__=="__main__":
    main()
