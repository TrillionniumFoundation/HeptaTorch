#!/usr/bin/env python3
"""Full independent2280 pair, fixed2230 parent and complete2191 custody reader."""
import json,sys,types
from pathlib import Path
import custody,support
HERE=Path(__file__).resolve().parent
SOURCE_SHA="784fbc8e557298783b9a75fa573fbcc689388a56da650ba465527e44cea25fd9"
NATIVE_SHA="eaf0dbc76105e8b92471b04dcbcf3588ad2a3f9f61d27740573953d12509becd"
COMPOSER_SHA="f1fd58d5edbdebf420142d4a777e981afa51f503120a07dec936e74edb47ccaf"
BUILDER_SHA="7a33a3731a3951afe0cb74874752fed8a7309f9f83b09d1a18cc330a5b5a1ead"
FIRST_NATIVE=Path("/home/qian-qi/heptatorch-1b03-cross-add2280-build-v2/cold-a/native")
SECOND_NATIVE=Path("/home/qian-qi/heptatorch-1b03-cross-add2280-build-v3/cold-a/native")
PARENT_BINARY=Path("/home/qian-qi/heptatorch-1b03-cross217220-depth2230-v3/cold-a/native/heptatorch")
ADD_PROOF=json.loads("{\"all_original_parent527_source_tool_compiler_object_stack_process_custody_predicates_preserved\":true,\"complete_original2230_builder_inverse\":true,\"declared_changes\":7,\"derived_sha256\":\"2a39978a9d5d0618cc4fad18edd03420c3a48a0ae1f19b99bac6f211d940fdf8\",\"functions\":2280,\"native_runtime_qualified\":false,\"original2230_builder_sha256\":\"d7f45691ed4d15deaadf7fe5f5c6fae6d0ebb601687e5f49a9c9757cc5d9e71b\",\"schema\":\"heptatorch.cross-family-terminal-add.build-adapter.v1\",\"source_sha256\":\"784fbc8e557298783b9a75fa573fbcc689388a56da650ba465527e44cea25fd9\"}")
need=support.need
def prior_reader():
    path=HERE/"frozen/build_binding_v3.py";raw=path.read_bytes()
    need(support.sha(raw)=="2846ac8d32a14faff68eb42baf83a67bd32199e2863f2ef403709d92b9121c12","whole frozen2230 full pair/527 reader")
    module=types.ModuleType("Add2280_frozen_depth2230_reader");module.__file__=str(HERE/"prior_build_binding_v3.py")
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module
def derive():
    prior=prior_reader();path,original,previous_proof=prior.derive()
    changes=[
      ('SOURCE_SHA="ce9484a5681043f98e570c5f9aa08dbcd9e47c31da1a7eaa14a41f3f8ef0d4fd"','SOURCE_SHA="'+SOURCE_SHA+'"'),
      ('NATIVE_SHA="528f61f9257ead7ee460830d3176485453d6fd1e7fe51947cad20ff9db62eb76"','NATIVE_SHA="'+NATIVE_SHA+'"'),
      ('COMPOSER_SHA="9228a0596bb93f2e75cbf9f1987cbddc39768b50194d8116899073e33adb5fbf"','COMPOSER_SHA="'+COMPOSER_SHA+'"'),
      ('need(current==root/"cold-a/native","explicit independently built first image")','need(current==_FIRST_NATIVE.resolve(strict=True),"explicit independently built first Add image")'),
      ('other=root/"cold-b/native";reader,derivation=artifact_adapter.module()','other=_SECOND_NATIVE.resolve(strict=True);reader,derivation=artifact_adapter.module()'),
      ('pair=reader.check(current,other,2230,"hiacrossview")','pair=reader.check(current,other,2280,"hiacrossview")'),
      ('pair["compared_files"]==126','pair["compared_files"]==129'),
      ('"all126 independently compiled current artifacts and exact image"','"all129 independently compiled current artifacts and exact image"'),
      ('full["functions"]==2230 and full["units"]==40','full["functions"]==2280 and full["units"]==41'),
      ('and full["depth_boundary_adapter"]==_DEPTH_PROOF','and full["terminal_add_adapter"]==_ADD_PROOF\n             and full["depth_boundary_adapter"]==_DEPTH_PROOF'),
      ('        source_paths=[Path(n)for n in full["inputs"]if n.endswith("/cross_family_views_v3/compose.py")]',
       '        add_builders=[Path(n)for n in full["inputs"]if n.endswith("/cross_family_add_v1/build.py")]\n'
       '        need(len(add_builders)==1 and custody.identity(add_builders[0])["sha256"]==_ADD_BUILDER_SHA,"whole fixed Add builder")\n'
       '        source_paths=[Path(n)for n in full["inputs"]if n.endswith("/cross_family_add_v1/compose.py")]'),
      ('"whole actual2230 composer"','"whole actual2280 composer"'),
      ('        source_admission=current.parents[1]/"composed/source-admission.json"',
       '        source_admissions=[Path(n)for n in full["inputs"]if n.endswith("/source-admission.json")]\n'
       '        need(len(source_admissions)==1,"one exact producer-bound complete Add source admission")\n'
       '        source_admission=source_admissions[0]'),
      ('        parent_source=Path(admission["original2191_source_admission"]["parent"]["path"])',
       '        prior_path=Path(admission["complete2230_source_admission"]["path"])\n'
       '        prior_fact=custody.identity(prior_path)\n'
       '        need(prior_fact=={k:admission["complete2230_source_admission"][k]for k in("bytes","sha256")},"whole frozen2230 source admission")\n'
       '        all_inputs[str(prior_path)]=prior_fact\n'
       '        prior_admission=json.loads(prior_path.read_bytes())\n'
       '        parent_source=Path(prior_admission["original2191_source_admission"]["parent"]["path"])'),
      ('"whole depth2230 source and complete prior2230 plus2228 plus2191 inverses reexecuted"',
       '"whole Add2280 source and every complete2230/2228/2191 inverse reexecuted"'),
      ('schema="heptatorch.cross-family2230.complete-build-binding.v3",functions=2230,units=40',
       'schema="heptatorch.cross-family-terminal-add.complete-build-binding.v1",functions=2280,units=41')]
    derived=original
    for before,after in changes:
        need(derived.count(before.encode())==1,"one entire Add build-reader context")
        derived=derived.replace(before.encode(),after.encode(),1)
    inverse=derived
    for before,after in reversed(changes):
        need(inverse.count(after.encode())==1,"one exact build-reader inverse")
        inverse=inverse.replace(after.encode(),before.encode(),1)
    need(inverse==original,"entire frozen2230 custody reader byte inverse")
    proof=dict(schema="heptatorch.cross-family-terminal-add.build-reader-adapter.v1",
        original_sha256=support.sha(original),derived_sha256=support.sha(derived),declared_changes=len(changes),
        complete_original2230_build_reader_inverse=True,prior_derivation=previous_proof,
        complete129_current_and527_parent_custody=True,all_original_process_source_tool_stack_and_inode_predicates_preserved=True,
        separate_original2230_pair_binding_required=True,runtime_qualified=False)
    return prior,path,derived,proof
def bind_frozen_parent(prior):
    path=HERE/"frozen/artifact_adapter2230.py";raw=path.read_bytes()
    need(support.sha(raw)=="8fbec66b45e9b436e17722055566227cecb32db52036af3361592ee912520859","entire frozen40-unit artifact adapter")
    module=types.ModuleType("Add2280_original2230_artifacts");module.__file__=str(HERE/"prior_artifact_adapter2230.py")
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    saved=sys.modules.get("artifact_adapter")
    try:
        sys.modules["artifact_adapter"]=module
        result=prior.bind_current(PARENT_BINARY.parent/"build.json",PARENT_BINARY)
    finally:
        if saved is None:sys.modules.pop("artifact_adapter",None)
        else:sys.modules["artifact_adapter"]=saved
    need(result["functions"]==2230 and result["source_sha256"]=="ce9484a5681043f98e570c5f9aa08dbcd9e47c31da1a7eaa14a41f3f8ef0d4fd"
         and result["native_sha256"]=="528f61f9257ead7ee460830d3176485453d6fd1e7fe51947cad20ff9db62eb76"
         and result["complete_build_custody_rechecked"]and result["all_external_build_inputs_rechecked"],"complete actual frozen parent pair, not transferred numerical PASS")
    return result
def bind_current(report_path,binary):
    prior,path,derived,proof=derive()
    parent=bind_frozen_parent(prior)
    module=types.ModuleType("terminal_Add2280_full_build_reader");module.__file__=str(path)
    module.__dict__.update(_DEPTH_PROOF=prior.DEPTH_PROOF,_DEPTH_BUILDER_SHA=prior.BUILDER_SHA,
        _ADD_PROOF=ADD_PROOF,_ADD_BUILDER_SHA=BUILDER_SHA,_FIRST_NATIVE=FIRST_NATIVE,_SECOND_NATIVE=SECOND_NATIVE)
    exec(compile(derived,str(path)+":terminal-Add2280","exec",dont_inherit=True,optimize=0),module.__dict__)
    result=module.bind_current(report_path,binary)
    result["Add_build_reader_derivation"]=proof
    result["complete_original2230_parent_binding"]=parent
    return result
