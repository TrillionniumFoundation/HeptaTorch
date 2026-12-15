"""Complete original-wrapper/readback inverses with ten declared control scope changes."""
import ast,hashlib,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE_SHA="9e8b4a6313ff31569ca3e5b5e318da7cb17ae1bd4b17c539e1944b1fdc7f2e2a"
path=ROOT/"tests/common2019_half_fixture_v4/derive.py";original=path.read_bytes()
if hashlib.sha256(original).hexdigest()!=BASE_SHA:raise ValueError("complete prior Half47 deriver")
spec=importlib.util.spec_from_file_location("half47_exact_prior_identity_deriver",path)
base=importlib.util.module_from_spec(spec);exec(compile(original,str(path),"exec",dont_inherit=True,optimize=0),base.__dict__)
need=base.need
def derive_wrapper(raw):
    parent,parent_proof=base.derive_wrapper(raw)
    before=b"    adapted.Adapter = cohort.adapter_type(adapted.Adapter, repository)\n"
    after=before+(b"    ten_path = repository / 'tests/common2019_half47_successors_v2/adapter.py'\n"
        b"    ten = helper.load_module(ten_path.read_bytes(), ten_path, 'half47_current_ten_adapter')\n"
        b"    adapted.Adapter = ten.adapter_type(adapted.Adapter, repository)\n")
    current,proof=base.apply(parent,[(before,after,1)],"ten explicit current control adapter")
    need(base.definitions(current)["main"]==base.definitions(raw)["main"],"whole original47 main AST unchanged")
    return current,dict(parent=parent_proof,additional=proof,
        old239_requests_and_original47_main_unchanged=True,
        original_refusal_scope_changed_only_at_ten_named_requests=True)
def derive_readback(raw):
    parent,parent_proof=base.derive_readback(raw)
    changes=[
        (b"tests/common2019_half_fixture_v4/run.py",b"tests/common2019_half47_successors_v2/run.py",2),
        (b"details['actual_refusals']==151",b"details['actual_refusals']==141",1),
        (b"and details['original_entry_requests']==len(driver.operations)==239,",
         b"and details['actual_successful_sqrt']==2 and details['actual_successful_views']==4\n"
         b"                    and details['actual_successful_FE_views']==2\n"
         b"                    and details['actual_successful_detach']==2 and details['actual_successful_data_alias']==2\n"
         b"                    and details['actual_alias_version_probes']==4\n"
         b"                    and details['current_ten_successor']==adapter.current_ten.proof\n"
         b"                    and details['original_entry_requests']==len(driver.operations)==239,",1),
        (b"all original239 requests:151 refusals and22/2/40/2/22 exact arithmetic successors",
         b"all original239 requests:141 refusals,22/2/40/2/22 prior arithmetic and2sqrt/4view/4alias successors",1),
        (b"retained_refusals=151,accepted_multiplication_successors=22,",
         b"retained_refusals=141,accepted_sqrt_successors=2,accepted_view_successors=4,accepted_FE_view_successors=2,accepted_detach_successors=2,accepted_data_alias_successors=2,actual_alias_version_probes=4,accepted_multiplication_successors=22,",1)]
    current,proof=base.apply(parent,changes,"ten exact current control readback")
    a,b=base.definitions(parent),base.definitions(current)
    changed={name for name in a if a[name]!=b[name]}
    need(changed<={"outer_execution","admission","qualify_half47"},"only exact wrapper paths and ten entry-control counts")
    return current,dict(parent=parent_proof,additional=proof,
        original47_case_count_and_all_input_values_unchanged=True,
        original_numeric_boundary_resource_and_full_raw_consumption_methods_unchanged=True,
        changed_entry_predicate_explicit_ten_successors=True,
        no_claim_that_original_151_refusal_predicate_is_unchanged=True)
