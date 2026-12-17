"""Execute all original numeric/Owner assertions at the maximum 18 reduction stages."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ORIGINAL=HERE/"maximum-stage4.py"
BASIS=Path("/tmp/heptatorch-multi-zero2831-c10d-v1/double-zero-probe.py")
BUILD=Path("/tmp/heptatorch-multizero2831-c10d-v1/cold-v1")
REFERENCE=Path("/tmp/heptatorch-multizero2841-maxstage4-c10d-v1/reference-v1/report.json")
SOURCE_SHA="b54dc0e1108548da14c061b3e8a037d6a7e7ec9cdfb1a9232a91a5d8a9e2e73e"


def need(v,m):
    if not v:raise AssertionError(m)


def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated actual maximum-stage observer")
    raw=ORIGINAL.read_bytes();basis_raw=BASIS.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==SOURCE_SHA
         and hashlib.sha256(basis_raw).hexdigest()=="79dcc040efa478719ff9ba01b684abf00ee994d746b8d660d200cb708707e31c",
         "both complete fixed source identities")
    source_inverse=json.loads((HERE/"source-inverse.json").read_bytes())
    inverse=raw.decode()
    for change in reversed(source_inverse["changes"]):
        need(inverse.count(change["after"])==change["occurrences"],"complete original population source inverse site")
        inverse=inverse.replace(change["after"],change["before"])
    need(inverse.encode()==basis_raw and source_inverse["complete_original_source_inverse"] is True,
         "every original minimum12 producer byte independently reconstructed")
    parent=load(BASIS,"maximum_stage4_parent_complete_binding")
    module=load(ORIGINAL,"maximum_stage4_actual_original_observer")
    binding=load(HERE/"binding.py","maximum_stage4_exact_candidate_complete_binding")
    self_before={str(p):parent.file_pin(p) for p in
                 [Path(__file__),HERE/"binding.py",ORIGINAL,BASIS,REFERENCE,HERE/"source-inverse.json", HERE/"extended-observer.py", HERE/"basis-multizero96.py",
                  HERE/"original-rankN-tensor-body.py", HERE/"rankN-reader-source-proof.json"]}
    module.BUILD=BUILD;module.SOURCE=binding.SOURCE;module.NATIVE=binding.NATIVE
    def complete():
        return dict(candidate=binding.bind(BUILD/"build.json",BUILD/"native/heptatorch"),
                    exact2831_parent_and_both_complete_parent_inverses=parent.bind_build())
    module.bind_build=complete
    original_load=module.load
    complete_geometry=load(HERE/"extended-observer.py","maximum_stage4_complete_rankN_reader_extension")
    decoder=original_load(HERE/"support/owner_memory.py","maximum_stage4_same_original_owner_decoder")
    def load_with_complete_geometry(path,name):
        imported=original_load(path,name)
        if Path(path).resolve()==(HERE/"original-capacity-observer.py").resolve():
            return complete_geometry.extend(imported,decoder)
        return imported
    module.load=load_with_complete_geometry
    output=HERE/"native-v1";output.mkdir(exist_ok=False)
    module.native(REFERENCE,output)
    actual=json.loads((output/"report.json").read_bytes())
    need(actual["status"]=="COMPLETE_ACTUAL_MULTIPLE_ZERO_MAXIMUM_STAGE4_DIAGNOSTIC"
         and actual["cases"]==4 and not actual["observer_failures"],
         "all four original whole-observer cases completed")
    need(all(x["status"]=="OBSERVED_MATCHING_NATIVE_TWO_ZERO_GRADIENT"
             and x["backward_status"]==0 and x["all_gradient_bits_and_versions_match"] is True
             for x in actual["rows"]),"every actual maximum-stage leaf/retained-clone bit and Version")
    need({(x["case"]["dtype"],len(x["case"]["view_shape"])) for x in actual["rows"]}
         =={(5,18),(5,64),(6,18),(6,64)},"both original dtype domains and both ranks")
    need(all(len(x["case"]["seed_words"])==262144
             and sum(a>1 and b==0 for a,b in zip(x["case"]["view_shape"],x["case"]["view_strides"]))==18
             for x in actual["rows"]),"exact maximum element count and eighteen expanded axes")
    need(ORIGINAL.read_bytes()==raw and BASIS.read_bytes()==basis_raw
         and self_before=={p:parent.file_pin(p) for p in self_before},
         "all whole source/reference/binding inputs unchanged")
    summary=dict(status="PASS_ACTUAL_MULTIPLE_ZERO2841_MAXIMUM_STAGE4",cases=4,backward_calls=4,
        reduction_stages_per_backward=18,input_elements_per_case=262144,dtypes=[5,6],ranks=[18,64],
        native=actual["native"],source=actual["source"],producer=parent.file_pin(ORIGINAL),
        source_inverse=parent.file_pin(HERE/"source-inverse.json"),
        original_numeric_version_owner_and_release_assertions_unchanged=True,
        original_inline_tensor_reader_unchanged=True,
        original_rankN_tensor_reader_executed_byte_for_byte=True,
        complete_rankN_geometry_hold_and_storage_assertions_added=True,
        rankN_reader_source_proof=parent.file_pin(HERE/"rankN-reader-source-proof.json"),
        complete_source_inverse_independently_reconstructed=True,
        actual_adapter_sources=self_before,
        owner_snapshots=actual["owner_snapshots"],owner_logical_bytes=actual["owner_logical_bytes"],
        exact_fresh_reference_report=parent.file_pin(REFERENCE),actual_native_report=parent.file_pin(output/"report.json"),
        complete_current_and_parent_artifact_binding_before_after=True,
        original_whole_Owner_and_eight_table_release_assertions=True,
        full_pytorch_rewrite_complete=False)
    (HERE/"summary.json").write_text(json.dumps(summary,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:summary[k] for k in ["status","cases","backward_calls","owner_snapshots","owner_logical_bytes"]}),flush=True)


if __name__=="__main__":main()

