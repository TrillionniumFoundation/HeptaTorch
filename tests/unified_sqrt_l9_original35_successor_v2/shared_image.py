"""Fresh whole-pair admission and explicit four-body readonly successor proof."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile

HERE=Path(__file__).resolve().parent
ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
BUILD=ROOT/'paired-v1/report.json'
PACKAGE=ROOT/'source/tools/current_runtime/unified_sqrt_l9_build_v1'
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
OLD_CONTRACT_SHA='1ea5a01c8b3f4994b53d1a4db3a9c7a6aeb6915ee92d063421460a7c8b7aa063'
READER_SHA='8bdcc6348ce83f20a40f93b9e5232a20db3c692f07abbce29c13298d462456a8'
SAVED={
    'private_tensor':'ua2019_private_tensor',
    'rankn_adview_common_private_base':'strided60015_previous_rankn_adview_common_private_base',
    'rankn_views_base_private':'tmv_previous_views_base_private',
    'u1542_rankn_adview_base_valid':'ua2019_u1542_rankn_adview_base_valid',
}
def need(ok,rule):
    if not ok:raise AssertionError(rule)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def reviewed_successor(bodies,contract):
    old_raw=(HERE/'basis-source-contract.json').read_bytes()
    need(pin(old_raw)['sha256']==OLD_CONTRACT_SHA,'complete unchanged historical2019 source contract')
    old=json.loads(old_raw)
    need(old['functions']==2019 and old['units']==37 and contract['functions']==2662 and contract['units']==51,
        'explicit two distinct source domains')
    audit='native_softmin_protocol_public_audit';root='rankn_adview_common_private_base'
    need(contract['readonly_closures'][audit]==old['readonly_closures'][audit],
        'all sixteen original protocol-audit functions remain byte exact')
    before=old['readonly_closures'][root];after=contract['readonly_closures'][root]
    need(before['functions']==28 and after['functions']==104 and before['opcodes']==after['opcodes'],
        'complete104-function closure uses the same readonly opcode domain')
    need(set(before['records'])<=set(after['records']),'all historical28 names remain in the complete closure')
    changed={name for name,row in before['records'].items() if row!=after['records'][name]}
    need(changed==set(SAVED),'exactly four reviewed original closure changes')
    inverses={}
    for original,saved_name in SAVED.items():
        need(saved_name in bodies,'whole saved declaration exists')
        saved=bodies[saved_name];before_name=('fn '+saved_name+'(').encode();after_name=('fn '+original+'(').encode()
        need(saved.startswith(before_name) and saved.count(before_name)==1,'one complete saved declaration inverse')
        inverse=saved.replace(before_name,after_name,1)
        need(pin(inverse)['sha256']==before['records'][original]['sha256'],
            'complete historical function body recovered using only its declaration name')
        inverses[original]=dict(saved_declaration=saved_name,current=pin(bodies[original]),
            saved=pin(saved),inverse=pin(inverse),exact_complete_declaration_inverse=True)
    expected=dict(complete_historical_contract=pin(old_raw),historical_private_base_functions=28,
        current_private_base_functions=104,unchanged_historical_private_base_functions=24,
        changed_historical_functions=sorted(SAVED),whole_saved_function_inverses=inverses,
        source_contains_no_store_or_alloc_in_either_readonly_closure=True,
        readonly_opcode_domain_unchanged=True,historical2019_full_aggregate_reconstructed=False,
        historical_numeric_qualification_transferred=False)
    need(contract['private_base_successor']==expected,'complete explicit current source successor contract')
    need(contract['graph_reset_wrapper']==old['graph_reset_wrapper'] and
        contract['graph_reset_saved_declaration']==old['graph_reset_saved_declaration'] and
        contract['graph_reset_original_sha256']==old['graph_reset_original_sha256'],
        'whole original graph-reset wrapper and saved-original contract unchanged')
    return expected

def admit(directory,expected,inputs):
    directory=Path(directory).resolve(strict=True)
    need(directory==ROOT/'paired-v1/native-first','only frozen common2662 first cold image')
    verifier=load(HERE/'verify_migration.py','shared2662_original35_complete_source_inverse')
    source_proof=verifier.verify()
    for name,row in source_proof['current_inputs'].items():
        need(pin(inputs.bind(HERE/name,row['sha256']))==row,'complete current gate input')
    for path,row in source_proof['predecessor_inputs'].items():
        need(pin(inputs.bind(Path(path),row['sha256']))==row,'complete frozen original2019 gate input')
    inputs.bind(HERE/'complete_build_reader.py',READER_SHA)
    reader=load(HERE/'complete_build_reader.py','shared2662_original35_all_twenty_stage_build_reader')
    temp_root=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-original35-scratch-v1')
    temp_root.mkdir(parents=True,exist_ok=True)
    need(temp_root.resolve(strict=True)==temp_root and temp_root.stat().st_dev==Path('/data').stat().st_dev,
        'explicit same-data-device source replay scratch')
    previous=tempfile.tempdir
    with tempfile.TemporaryDirectory(prefix='complete-build-',dir=temp_root) as scratch:
        try:
            tempfile.tempdir=scratch
            proof=reader.recheck(BUILD,PACKAGE)
        finally:
            tempfile.tempdir=previous
    need(proof['status']=='PASS_COMPLETE_UNIFIED_SQRT_L9_BUILD_RECORD_RECHECK' and
        proof['source_sha256']==SOURCE and proof['native_sha256']==IMAGE and
        proof['complete_files_rechecked']==1891 and proof['complete_reports_rechecked']==9 and
        proof['counts']==dict(native_products=320,native_processes=104,coordinator_processes=4) and
        proof['source_inverse_regenerated'] is True and proof['native_executed'] is False,
        'fresh complete selected paired build and all twenty source inverses')
    for path,row in proof['inputs'].items():
        need(pin(inputs.bind(Path(path),row['sha256']))==row,'every actual complete build input rebound')
    need(set(proof['reports'])<=set(proof['inputs']),'all complete build reports included')
    for path,row in proof['reports'].items():need(row==proof['inputs'][path],'complete report/input join')
    top=json.loads(inputs.bind(BUILD))
    need(top['status']=='PASS_UNIFIED_SQRT_L9_PAIRED_COLD_BUILD_ONLY' and top['functions']==2662 and
        top['source']['sha256']==SOURCE and top['native_sha256']==IMAGE and
        top['complete_products_identical'] is True and top['paired_artifacts']==160 and
        top['all_inputs_unchanged'] is True,'both complete cold160-product images')
    need(top['builds']['native-first']['artifacts']==top['builds']['native-second']['artifacts'],
        'every product remains byte identical across the independent cold pair')
    raw=inputs.bind(directory/'build.json',expected);built=json.loads(raw)
    need(built['status']=='PASS_NATIVE_BUILD_ONLY' and built['functions']==2662 and
        built['source_sha256']==SOURCE and built['native_sha256']==IMAGE and
        len(built['units'])==51 and len(built['processes'])==52 and
        built['objects_reused'] is False and built['all_inputs_unchanged'] is True and built['link_exit']==0,
        'complete selected native build, 51 units and all52 original native processes')
    inputs.bind(directory/'runtime.hepta',SOURCE);inputs.bind(directory/'heptatorch',IMAGE)
    need(not inputs.recheck(),'complete original35 source and build inputs unchanged')
    return dict(built,units_planned=51,complete_build_custody_rechecked=True,
        complete_selected_twenty_stage_source_inverses_rechecked=True,
        complete_child_source_inverses_rechecked=True,complete_build_proof=proof,
        whole_original_gate_inverse=source_proof,actual_build_sha256=pin(raw)['sha256'],
        historical2019_full_aggregate_reconstructed=False,original35_runtime_qualified_by_build_admission=False)
