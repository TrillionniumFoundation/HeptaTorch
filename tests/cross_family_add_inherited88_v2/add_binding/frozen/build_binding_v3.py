#!/usr/bin/env python3
"""Full frozen2230 custody reader with only explicit depth-successor identity."""
import hashlib,json,types
from pathlib import Path
import support
HERE=Path(__file__).resolve().parent
ORIGINAL_SHA="93e01e1abec4173aefa28d2d70b0b516d124ff234337a741712093ff976e39fe"
BUILDER_SHA="700724231b3f8379ac50ccdf6230a0302c9594bb12b24f8b41d0da6901c7824f"
SOURCE_SHA="ce9484a5681043f98e570c5f9aa08dbcd9e47c31da1a7eaa14a41f3f8ef0d4fd"
NATIVE_SHA="528f61f9257ead7ee460830d3176485453d6fd1e7fe51947cad20ff9db62eb76"
DEPTH_PROOF={"all_original_parent527_source_tool_compiler_object_stack_process_custody_predicates_preserved":True,"complete_original_gradient_role_builder_inverse":True,"declared_changes":5,"derived_sha256":"d7f45691ed4d15deaadf7fe5f5c6fae6d0ebb601687e5f49a9c9757cc5d9e71b","functions":2230,"original_gradient_role_builder_sha256":"d6fa5f4fdab8186ab8ef776ee1922715ee3309f18164d2f40a2dc5c48eb58c61","schema":"heptatorch.cross-family-depth-boundary.build-adapter.v3","source_sha256":"ce9484a5681043f98e570c5f9aa08dbcd9e47c31da1a7eaa14a41f3f8ef0d4fd"}
def derive():
    path=HERE/"frozen/build_binding_v2.py";original=path.read_bytes()
    sha=lambda raw:hashlib.sha256(raw).hexdigest()
    support.need(sha(original)==ORIGINAL_SHA,"complete frozen full126/parent527 build reader")
    changes=[
      ('SOURCE_SHA="16a403eb229abe0663c7f04af34319eb0cf736fb00fdaf9702860498208a0a9c"','SOURCE_SHA="ce9484a5681043f98e570c5f9aa08dbcd9e47c31da1a7eaa14a41f3f8ef0d4fd"'),
      ('NATIVE_SHA="440b1cbb10b07503a9975d3bcf76681c84ca2159b3fdef428fa270501b0b36b5"','NATIVE_SHA="528f61f9257ead7ee460830d3176485453d6fd1e7fe51947cad20ff9db62eb76"'),
      ('COMPOSER_SHA="aebbdc5d5a79764127e999f8c44522d8f4a190ff050ea74fbfe10ff1e2c8c418"','COMPOSER_SHA="9228a0596bb93f2e75cbf9f1987cbddc39768b50194d8116899073e33adb5fbf"'),
      ('and full["gradient_role_adapter"]["complete_original_image16_builder_inverse"]','and full["depth_boundary_adapter"]==_DEPTH_PROOF\n             and full["gradient_role_adapter"]["complete_original_image16_builder_inverse"]'),
      ('        source_paths=[Path(n)for n in full["inputs"]if n.endswith("/cross_family_views_v2/compose.py")]',
       '        depth_builders=[Path(n)for n in full["inputs"]if n.endswith("/cross_family_views_v3/build.py")]\n        need(len(depth_builders)==1 and custody.identity(depth_builders[0])["sha256"]==_DEPTH_BUILDER_SHA,"whole fixed depth successor builder")\n        source_paths=[Path(n)for n in full["inputs"]if n.endswith("/cross_family_views_v3/compose.py")]'),
      ('"whole actual2230 source and complete2228 plus2191 inverses reexecuted"','"whole depth2230 source and complete prior2230 plus2228 plus2191 inverses reexecuted"'),
      ('schema="heptatorch.cross-family2230.complete-build-binding.v1"','schema="heptatorch.cross-family2230.complete-build-binding.v3"')]
    derived=original
    for before,after in changes:
        support.need(derived.count(before.encode())==1,"one exact depth-reader replacement")
        derived=derived.replace(before.encode(),after.encode(),1)
    inverse=derived
    for before,after in reversed(changes):
        support.need(inverse.count(after.encode())==1,"one exact depth-reader inverse")
        inverse=inverse.replace(after.encode(),before.encode(),1)
    support.need(inverse==original and path.read_bytes()==original,"whole frozen complete build-reader inverse")
    proof=dict(schema="heptatorch.cross-family-depth2230.build-reader-adapter.v3",original_sha256=sha(original),
        derived_sha256=sha(derived),complete_original_build_reader_inverse=True,declared_changes=len(changes),
        unchanged_complete126_double_artifact_and_parent527_predicates=True,
        unchanged_original_complete_source_tool_compiler_object_stack_process_predicates=True,
        additional_fixed_depth_builder_and_derivation=True,runtime_qualified=False)
    return path,derived,proof
def bind_current(report_path,binary):
    path,derived,proof=derive()
    module=types.ModuleType("cross2230_complete_depth_build_reader");module.__file__=str(path)
    module.__dict__.update(_DEPTH_PROOF=DEPTH_PROOF,_DEPTH_BUILDER_SHA=BUILDER_SHA)
    exec(compile(derived,str(path)+":depth-successor-v3","exec",dont_inherit=True,optimize=0),module.__dict__)
    result=module.bind_current(report_path,binary)
    result["depth_build_reader_derivation"]=proof
    return result
