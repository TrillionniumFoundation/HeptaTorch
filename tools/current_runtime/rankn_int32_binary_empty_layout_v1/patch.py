#!/usr/bin/env python3
"""Extend only the complete2378 private Int32 empty-stride path with original HIA semantics."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = HERE.parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
LEDGER_SHA = "24ee5b9b69037b85c722bffd97d42a71cea1f091a6dd1a312c256bd0e1c5df0c"
PREVIOUS_PATCH_SHA = "c3f7943b8d35c6388825feb87bea4d9a32beb2422e7fee4b3856a183f3786301"
ORIGINAL2375_SHA = "6ef9da0805e89ec8ee556fddaeb8c985121dcd12861ea22b064d6a5fd0928ddd"
PARENTS = (2378,)
ADDED = ("rankn_int32_binary_empty_permuted_strides",)
CHANGED = ("rankn_int32_binary_permuted_strides",)


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    need(not path.is_symlink() and stat.S_ISREG(path.stat().st_mode),"ordinary complete source file")
    return path.read_bytes()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def static_sources():
    inputs = {}
    def capture(path,expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key]==value for key,value in expected.items()),
             "complete fixed source: "+str(path))
        need(inputs.setdefault(str(path),fact)==fact,"each entire source remains stable")
        return raw
    ledger = json.loads(capture(HERE/"source-edits.json",dict(sha256=LEDGER_SHA)))
    need(ledger["schema"]=="heptatorch.int32-binary-empty-layout.complete-source-derivations.v1"
         and ledger["parent_functions"]==[2378] and ledger["result_functions"]==2379
         and ledger["original_2375_source_sha256"]==ORIGINAL2375_SHA
         and ledger["added_functions"]==list(ADDED) and ledger["changed_functions"]==list(CHANGED)
         and ledger["new_opcodes"]==[] and ledger["opcode"]==150 and ledger["version"]==1
         and ledger["actions"]=={"1":"add","2":"sub","3":"mul"}
         and ledger["dtype_id"]==7 and ledger["dtype_width"]==4 and ledger["geometry_width"]==8,
         "one exact receiving source family and a private32 empty-layout extension")
    need(ledger["layout_policy"]==dict(empty_only_signed_byte_wrap=True,byte_step=4,
         signed_byte_quotient=4,metadata_word_bytes=8,empty_normalizer_whole_body_unchanged=True,
         nonempty_positive_signed64_byte_bound_unchanged=True,
         all_existing_I64_and_F32_bodies_unchanged=True,
         full_binary_contract="HOLD_PENDING_COMPLETE_ACTUAL_BOUNDARY_AND_PARENT_POPULATIONS",
         universal_default_layout_compatibility=False),
         "empty-only signed-byte semantics and complete retained nonempty guards")
    prior = ledger["complete_previous_patch"]
    need(prior["path"]=="tools/current_runtime/rankn_int32_binary_layout_v1/patch.py"
         and prior["sha256"]==PREVIOUS_PATCH_SHA,"entire exact fixed2378 predecessor constructor")
    capture(ROOT/prior["path"],{key:prior[key] for key in ("bytes","sha256")})
    previous = load(ROOT/prior["path"],"int32_empty_complete2378_constructor")
    previous_ledger,previous_bodies,previous_inputs = previous.static_sources()
    for path,fact in previous_inputs.items():
        capture(path,fact)
    need(ledger["complete_source_tools"]==previous_ledger["complete_source_tools"],
         "whole inherited SSA, function and call-auditor implementations")
    primitives = load(CURRENT/"dual_autograd_v1/compose.py","int32_empty_function_parser")
    parser = load(CURRENT/"typed_owned_sgd_v1/compose.py","int32_empty_ssa_parser")
    records = ledger["whole_original_derivations"]
    need(tuple(records)==("empty","gateway_current_I64","gateway_previous_Int32"),
         "complete original3273 empty helper, current4524 gateway and previous3994 Int32 inverse")
    originals,derived = {},{}
    for key,row in records.items():
        raw = capture(ROOT/row["original_path"],row["original_source"])
        functions = primitives.functions(raw)
        need(b"".join(functions.values())==raw and row["original_name"] in functions,
             "every byte of the complete original HIA source container")
        body = functions[row["original_name"]]
        need(identity(body)==row["original"],"whole selected original native body")
        target = previous.edit(body,row["edits"])
        need(identity(target)==row["derived"]
             and tuple(primitives.functions(target))==(row["derived_name"],)
             and primitives.abi(target)==primitives.abi(body),"entire native derivation, ABI and reverse")
        originals[key],derived[key] = body,target
    need(originals["empty"]==previous_bodies["frozen"]["rankn_i64_empty_permuted_strides"]
         and originals["gateway_current_I64"]==previous_bodies["frozen"]["rankn_i64_default_permuted_strides"]
         and originals["gateway_previous_Int32"]==previous_bodies["added"][CHANGED[0]]
         and derived["gateway_current_I64"]==derived["gateway_previous_Int32"],
         "the actual inherited whole I64 and private32 sources give exactly the same new gateway")
    normalizer_row = ledger["unchanged_normalizer"]
    need(normalizer_row["path"]=="tools/current_runtime/rankn_i64_empty_layout_v1/added/rankn_i64_empty_normalize_strides.hepta",
         "the full existing dtype-independent signed-stride normalizer")
    normalizer = capture(ROOT/normalizer_row["path"],{key:normalizer_row[key] for key in ("bytes","sha256")})
    need(normalizer==previous_bodies["frozen"]["rankn_i64_empty_normalize_strides"],
         "every byte of the actual shared normalizer remains unchanged")
    kernels = capture(HERE/"kernels.hepta",ledger["kernels"])
    gateway = capture(HERE/"gateway.hepta",ledger["gateway"])
    need(kernels==derived["empty"] and gateway==derived["gateway_previous_Int32"],
         "every emitted native byte equals its complete admitted derivation")
    for name,body in ((ADDED[0],kernels),(CHANGED[0],gateway)):
        parser.check_ssa(name,body)
        need(tuple(primitives.functions(body))==(name,) and len(primitives.abi(body)["parameters"])==5,
             "the original five-argument complete native ABI")
        need(not re.search(rb"\b(?:float|f32|f64)\.",body),"integer geometry only")
        need(body.count(b'byte_step:u64 = const() {"value":4}')==1
             and body.count(b'wr_data_width:u64 = const() {"value":4}')==1
             and body.count(b'wr_eight:u64 = const() {"value":8}')==1
             and body.count(b'width:u64 = const() {"value":8}')==1,
             "only data bytes use4; all permutation and geometry words remain8")
    need(set(primitives.direct(kernels))=={"getw","putw","rankn_i64_binary_strides","rankn_i64_empty_normalize_strides"}
         and b"int.div.checked(magnitude,wr_data_width)" in kernels
         and b"int.mul.wrap(wr_bytes,extent)" in kernels
         and b"select(negative,negated_quotient,quotient)" in kernels,
         "complete original signed magnitude, modular byte product and physical-stride normalization")
    need(set(primitives.direct(gateway))=={"getw","putw","rankn_i64_binary_count","rankn_i64_binary_strides",ADDED[0],"terror"}
         and gateway.count(b'compare.eq(encoded_count,count_one)')==1
         and gateway.split(b"block reversed_scan(",1)[1]==originals["gateway_previous_Int32"].split(b"block reversed_scan(",1)[1],
         "only the exact empty input dispatch is added; the whole previous nonempty suffix is identical")
    capture(Path(__file__).resolve())
    capture(HERE/"README.md")
    for path,fact in inputs.items():
        need(identity(read(path))==fact,"every complete source remains byte-identical")
    return ledger,dict(previous=previous,previous_ledger=previous_ledger,prior_bodies=previous_bodies,
        originals=originals,kernels=kernels,gateway=gateway,normalizer=normalizer),inputs


def check_sources():
    ledger,data,inputs = static_sources()
    previous = data["previous"]
    rows = ledger["whole_original_derivations"]
    rejected = []
    def changed(label,which,before,after):
        original = data[which]
        need(original.count(before)==1 and before!=after,"one independent source-control mutation")
        mutated = original.replace(before,after,1)
        row_key = "empty" if which=="kernels" else "gateway_previous_Int32"
        row = rows[row_key]
        try:
            need(identity(mutated)==row["derived"],"whole source control preserves the fixed target")
            need(previous.edit(data["originals"][row_key],row["edits"])==mutated,
                 "the complete original source inverse admits only its exact derivation")
        except AssertionError:
            rejected.append(label)
        else:
            raise AssertionError("changed complete native body admitted: "+label)
    changed("empty-byte-step-eight","kernels",b'byte_step:u64 = const() {"value":4}',b'byte_step:u64 = const() {"value":8}')
    changed("empty-byte-quotient-eight","kernels",b'wr_data_width:u64 = const() {"value":4}',b'wr_data_width:u64 = const() {"value":8}')
    changed("geometry-word-width-four","kernels",b'wr_eight:u64 = const() {"value":8}',b'wr_eight:u64 = const() {"value":4}')
    changed("permutation-word-width-four","kernels",b'width:u64 = const() {"value":8}',b'width:u64 = const() {"value":4}')
    changed("wrong-signed-magnitude-divisor","kernels",b'int.div.checked(magnitude,wr_data_width)',b'int.div.checked(magnitude,wr_eight)')
    changed("lost-signed-quotient","kernels",b'select(negative,negated_quotient,quotient)',b'select(negative,quotient,negated_quotient)')
    changed("lost-modular-empty-byte-product","kernels",b'int.mul.wrap(wr_bytes,extent)',b'int.mul.checked(wr_bytes,extent)')
    changed("lost-original-negative-stride-normalizer","kernels",b'"function":"rankn_i64_empty_normalize_strides"',b'"function":"rankn_i64_binary_strides"')
    changed("wrong-empty-dispatch","gateway",b'compare.eq(encoded_count,count_one)',b'compare.ne(encoded_count,count_one)')
    changed("old-eight-byte-empty-route","gateway",b'"function":"rankn_int32_binary_empty_permuted_strides"',b'"function":"rankn_i64_empty_permuted_strides"')
    changed("lost-nonempty-positive-bound","gateway",b'compare.le(ca_bytes,maximum)',b'compare.le(ca_bytes,ca_bytes)')
    changed("changed-nonempty-quotient","gateway",b'int.div.checked(wr_bytes,wr_data_width)',b'int.div.checked(wr_bytes,wr_eight)')
    need(len(rejected)==len(set(rejected))==12,"all twelve original-source boundary controls rejected")
    inherited = previous.check_sources()
    need(inherited["status"]=="PASS_COMPLETE_INT32_BINARY_LAYOUT_SOURCE_INVERSES"
         and inherited["whole_original_function_inverses"]==4
         and inherited["rejected_source_control_count"]==12
         and inherited["complete_prior_binary_source"]["rejected_source_control_count"]==7
         and inherited["complete_prior_binary_source"]["prior_unary_source_control_count"]==7,
         "the full preceding private layout, binary and unary source controls remain mandatory")
    for path,fact in inputs.items():
        need(identity(read(path))==fact,"complete source bytes stable after every check")
    return dict(schema="heptatorch.int32-binary-empty-layout.static-source.v1",
        status="PASS_COMPLETE_INT32_BINARY_EMPTY_LAYOUT_SOURCE_INVERSES",
        whole_original_function_inverses=3,added_functions=list(ADDED),changed_functions=list(CHANGED),
        rejected_source_controls=rejected,rejected_source_control_count=12,
        complete_previous_source_check=inherited,nonempty_whole_original_suffix_preserved=True,
        whole_original_I64_and_F32_bodies_unchanged=True,empty_C_extension_source_present=True,
        full_binary_contract="HOLD_PENDING_COMPLETE_ACTUAL_BOUNDARY_AND_PARENT_POPULATIONS",
        source_only=True,complete_parent_reconstruction_required=True,parent_reconstructed_here=False,
        native_executed=False,actual_Torch_executed=False,runtime_qualified=False,
        full_pytorch_rewrite_complete=False,inputs=inputs)


def apply(parent,parent_functions=2378):
    need(parent_functions in PARENTS,"only the complete frozen2378 constructor family")
    ledger,data,inputs = static_sources()
    previous = data["previous"]
    primitives = load(CURRENT/"dual_autograd_v1/compose.py","int32_empty_parent_functions")
    parser = load(CURRENT/"typed_owned_sgd_v1/compose.py","int32_empty_parent_ssa")
    auditor = load(CURRENT/"rankn_roll_actual_v1/compose.py","int32_empty_parent_call_audit")
    before = primitives.functions(parent)
    prior = data["prior_bodies"]
    need(len(before)==2378 and HEADER+b"".join(before.values())==parent
         and tuple(before)[-3:]==previous.ADDED and parent.endswith(prior["kernels"]),
         "the complete exact2378 ordered source and all three original private appended functions")
    for name,body in prior["added"].items():
        need(before[name]==body,"the whole existing private32 layout chain: "+name)
    need(before[previous.CHANGED[0]]==prior["tensor"],"the full actual2378 private caller")
    ancestor = primitives.once(parent[:-len(prior["kernels"])],prior["tensor"],
                               prior["previous_bodies"]["added"][previous.CHANGED[0]])
    need(identity(ancestor)["sha256"]==ORIGINAL2375_SHA,
         "every prior2378 byte restores the exact complete original2375 source")
    reconstructed,prior_proof = previous.apply(ancestor,2375)
    need(reconstructed==parent and prior_proof["source"]==identity(parent)
         and prior_proof["parent"]==identity(ancestor) and prior_proof["functions"]==2378,
         "rerun the entire frozen2378 constructor and every original source predicate")
    need(not set(ADDED)&set(before),"the one scoped empty-layout native name is vacant")
    need(before["rankn_i64_empty_normalize_strides"]==data["normalizer"]
         and before["rankn_i64_default_permuted_strides"]==data["originals"]["gateway_current_I64"]
         and before["rankn_i64_empty_permuted_strides"]==data["originals"]["empty"]
         and before[CHANGED[0]]==data["originals"]["gateway_previous_Int32"],
         "complete actual receiving helpers equal all full original declarations")
    candidate = primitives.once(parent,before[CHANGED[0]],data["gateway"])+data["kernels"]
    after = primitives.functions(candidate)
    need(len(after)==2379 and tuple(after)==(*before,*ADDED)
         and HEADER+b"".join(after.values())==candidate and candidate.endswith(data["kernels"])
         and {name for name in before if before[name]!=after[name]}==set(CHANGED),
         "exactly one private empty dispatch and one complete appended native helper")
    restored = primitives.once(candidate[:-len(data["kernels"])],data["gateway"],before[CHANGED[0]])
    need(restored==parent,"whole successor reverses to every complete2378 byte")
    need(after[ADDED[0]]==data["kernels"]
         and primitives.external(after)==primitives.external(before),
         "no emitted native change beyond its complete source and no new external dependency")
    for name,body in after.items():
        parser.check_ssa(name,body)
        need(len(primitives.abi(body)["parameters"])<=16,"every whole native ABI remains bounded")
    unary = prior["previous_bodies"]["unary"]
    rng_path = CURRENT/"integrated_is_set_to1317_v1/rng03.hepta"
    rng = read(rng_path)
    need(identity(rng)["sha256"]==unary.RNG_SHA,"complete fixed native dependency implementation")
    inputs[str(rng_path.resolve(strict=True))] = identity(rng)
    audit = auditor.audit(after,auditor.functions(rng))
    closures = {name:primitives.closure(after,name) for name in (*ADDED,*CHANGED)}
    dependencies = {name for closure in closures.values() for name in closure["functions"]
                    if name in before and name not in CHANGED}
    preserved = {name:dict(identity=identity(before[name]),abi=primitives.abi(before[name]),
                          entire_receiving_body_unchanged=before[name]==after[name])
                 for name in sorted(dependencies)}
    for path,fact in {**prior_proof["inputs"],**inputs}.items():
        need(identity(read(path))==fact,"every complete original and successor source remains unchanged")
        inputs[path] = fact
    return candidate,dict(schema="heptatorch.int32-binary-empty-layout.complete-source.v1",
        status="PASS_COMPLETE_INT32_BINARY_EMPTY_LAYOUT_PARENT_AND_FUNCTION_INVERSES",
        parent=identity(parent),source=identity(candidate),parent_functions=2378,functions=2379,
        exact_2375_ancestor=identity(ancestor),complete_previous2378_source_proof=prior_proof,
        complete_parent_inverse=True,complete_original2375_inverse=True,unchanged_parent_functions=2377,
        added_functions=list(ADDED),changed_functions=list(CHANGED),new_opcodes=[],opcode=150,
        whole_original_function_inverses=ledger["whole_original_derivations"],
        complete_call_closures=closures,complete_call_audit=audit,
        complete_unchanged_dependency_bodies=preserved,layout_policy=ledger["layout_policy"],
        nonempty_whole_original_suffix_preserved=True,whole_original_I64_and_F32_bodies_unchanged=True,
        dtype_id=7,dtype_width=4,geometry_width=8,empty_C_extension_source_present=True,
        all_original_input_command_storage_arithmetic_and_owner_bodies_unchanged=True,
        full_binary_contract="HOLD_PENDING_COMPLETE_ACTUAL_BOUNDARY_AND_PARENT_POPULATIONS",
        source_only=True,native_executed=False,actual_Torch_executed=False,runtime_qualified=False,
        parent_reconstructed_here=True,full_pytorch_rewrite_complete=False,inputs=inputs)


def main():
    need(__debug__,"all original complete-source predicates are enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent",type=Path)
    parser.add_argument("--parent-functions",type=int,choices=PARENTS)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    if args.parent is None:
        need(args.parent_functions is None,"static inspection has no claimed complete parent execution")
        result = check_sources()
        args.output.parent.mkdir(parents=True,exist_ok=True)
        with args.output.open("x") as stream:
            stream.write(json.dumps(result,indent=2,sort_keys=True)+"\n")
    else:
        need(args.parent_functions is not None,"the explicit complete2378 predecessor")
        source,result = apply(read(args.parent),args.parent_functions)
        args.output.mkdir(parents=True,exist_ok=False)
        (args.output/"aggregate.hepta").write_bytes(source)
        (args.output/"source-admission.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
        need(read(args.output/"aggregate.hepta")==source,"complete emitted native source readback")
    print(json.dumps({key:result[key] for key in
        ("status","native_executed","actual_Torch_executed","runtime_qualified")},sort_keys=True))


if __name__=="__main__":
    main()
