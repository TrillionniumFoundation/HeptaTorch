"""Exact original complete model with the observed logical-byte/capacity defect corrected."""
import hashlib,importlib.util,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/common2712_f64_seed_boundaries_v3/model.py"
ORIGINAL_SHA="7e56432225163f7b835a144a4a06b7ccaf8f9179357d15e5921e7d4d445e73d4"
def derive(binding):
    raw=ORIGINAL.read_bytes();binding.need(hashlib.sha256(raw).hexdigest()==ORIGINAL_SHA,"entire frozen v3 model wrapper")
    spec=importlib.util.spec_from_file_location("capacity_whole_frozen_v3_model",ORIGINAL)
    prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
    unused,old=prior.derive(binding)
    base=prior.ORIGINAL.read_bytes();source=base.decode()
    for edit in old["edits"]:
        binding.need(source.count(edit["before"])==edit["occurrences"],"original complete model derivation")
        source=source.replace(edit["before"],edit["after"])
    binding.need(hashlib.sha256(source.encode()).hexdigest()==old["effective_sha256"],"entire actual v3 effective model")
    edits=[
      ('product == count and storage[3] == storage[4]',
       'product == count and storage[4] == ((storage[3]+15)&~15)',1),
      ('storage[3] <= len(memory.raw)-start','storage[4] <= len(memory.raw)-start',1),
      ('snapshot["storage_bytes"],snapshot["storage_bytes"],1,1,0)',
       'snapshot["storage_bytes"],(snapshot["storage_bytes"]+15)&~15,1,1,0)',1),
    ]
    derived=source
    for before,after,count in edits:
        binding.need(derived.count(before)==count and after not in derived,"exact declared capacity correction site")
        derived=derived.replace(before,after)
    inverse=derived
    for before,after,count in reversed(edits):
        binding.need(inverse.count(after)==count,"complete capacity correction inverse")
        inverse=inverse.replace(after,before)
    binding.need(inverse==source and ORIGINAL.read_bytes()==raw and prior.ORIGINAL.read_bytes()==base,
                 "whole failing model and every original predicate retained as an inverse")
    proof=dict(old)
    proof.update(original_v3_wrapper_sha256=ORIGINAL_SHA,original_v3_effective_sha256=old["effective_sha256"],
        effective_sha256=hashlib.sha256(derived.encode()).hexdigest(),
        complete_original_v3_file_inverse=True,original_v3_inverse=old,
        capacity_corrections=[dict(before=a,after=b,occurrences=n) for a,b,n in edits],
        original_incorrect_logical_equals_capacity_predicate_preserved_as_historical_failure=True,
        logical_bytes_and_all_values_still_compared_exactly_to_actual_Torch=True,
        capacity_must_equal_exact_align16_logical_bytes=True,
        entire_allocation_capacity_checked_within_the_actual_pool=True,
        unused_padding_is_not_assumed_zero=True,
        no_descriptor_or_owner_field_projection=True)
    value=types.ModuleType("capacity_correct_complete_original_f64_model")
    value.__file__=str(prior.ORIGINAL);value.__dict__["_BOUNDARY_BINDING"]=binding
    exec(compile(derived,str(ORIGINAL)+":exact-storage-capacity","exec",dont_inherit=True,optimize=0),value.__dict__)
    return value,proof
