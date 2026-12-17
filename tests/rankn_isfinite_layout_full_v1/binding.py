"""Bind the entire fixed 2547 native image and its reversible layout correction."""
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
SOURCE='021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb'
PARENT='7d753bcc23893c884c6a1ffc38a533808037e7b8ec74ba2e854dcb502087f97e'
NATIVE='6cc7329d9da51866db95ff77b3b65b5490a71e71ac50907a8ea6230f5b767ee5'
ORIGINAL='tests/rankn_join_promotion_v1/binding.py'
ORIGINAL_SHA='945832037ba19637db0d78342f77c521c50b1b980a1f78892d95ecd20288a3ce'

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def source_paths():
    return [Path(__file__).resolve(),ROOT/ORIGINAL,
        ROOT/'tools/current_runtime/rankn_join_promotion_v1/compose.py',
        ROOT/'tools/current_runtime/rankn_join_promotion_v1/kernels.hepta',
        ROOT/'tools/current_runtime/rankn_join_promotion_v1/rankn_join_tensor.hepta',
        ROOT/'tools/current_runtime/rankn_join_v1/added/rankn_join_tensor.hepta',
        *[ROOT/'tools/current_runtime/rankn_isfinite_layout_v1'/n for n in ['compose.py','kernels.hepta','source-lock.json','build.py','derive_build.py','build-derivation.json']],
        ROOT/'tools/current_runtime/rankn_float_classify_v1/added/rankn_f32_classify_layout.hepta',
        ROOT/'tools/current_runtime/rankn_float_classify_v1/added/rankn_f64_classify_layout.hepta',
        ROOT/'tools/current_runtime/rankn_half_classify_v1/added/rankn_half_classify_layout.hepta']

def bind(binary,build_report,parent_source):
    assert hashlib.sha256((ROOT/ORIGINAL).read_bytes()).hexdigest()==ORIGINAL_SHA
    reader=load(ROOT/ORIGINAL,'finite_full_original_native_reader')
    proof=reader.bind(build_report,binary,SOURCE)
    reader.need(proof['native_sha256']==NATIVE and proof['objects']==46 and proof['functions']==2547,'exact whole cold-built native image')
    composer=load(ROOT/'tools/current_runtime/rankn_isfinite_layout_v1/compose.py','finite_full_original_composer')
    source,admission=composer.compose(parent_source,PARENT)
    actual=reader.read(Path(build_report).resolve().parent/'runtime.hepta')
    reader.need(actual==source and composer.sha(actual)==SOURCE and composer.inverse(actual,PARENT)==reader.read(parent_source),'entire source and parent inverse')
    reader.need(admission['unchanged_parent_functions']==2541 and admission['exact_transitive_layout_dependencies']==72 and admission['functions']==2547,'entire three-wrapper domain')
    return dict(native=proof,source_admission=admission,all_parent_bytes_restored=True)
