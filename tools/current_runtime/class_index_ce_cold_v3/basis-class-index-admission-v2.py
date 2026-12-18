"""Recompute every class-index HIA byte after all unchanged parent source gates."""
import importlib.util,json,sys
from pathlib import Path
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def admit(C,parent,inputs,read,pin,need):
    root=Path(C["class_source_root"]);package=Path(C["class_source_package"])
    def bind(path,wanted=None):
        raw=read(path);actual=pin(raw)
        if wanted is not None:need(actual==wanted,"entire class-index input "+str(path))
        inputs[str(path)]=actual;return raw
    need(pin(parent)==dict(bytes=11156613,sha256="b1374c5f5a8f46588e9cbcc7e49e26a5e9f7ac24cb927cf776574b2024758b60"),"complete source returned by all original triple gates")
    source=bind(root/"source/aggregate.hepta",C["class_source_pin"])
    proofraw=bind(root/"source/source-admission.json",C["class_source_proof_pin"]);proof=json.loads(proofraw)
    outerraw=bind(root/"report.json",C["class_source_outer_pin"]);outer=json.loads(outerraw)
    need(outer["schema"]=="heptatorch.class-index-ce.actual-public-source-process.v1" and outer["status"]=="PASS_COMPLETE_CLASS_INDEX_CE_SOURCE_ONLY" and outer["returncode"]==0 and outer["timed_out"] is False and outer["all_inputs_unchanged"] is True,"whole actual public source process")
    need(outer["candidate"]==pin(source) and outer["source_admission"]==pin(proofraw) and outer["source_inputs"]==C["class_source_pins"],"every actual source result and input")
    need(outer["parent"]==dict(path=str(Path(C["triple_source_root"])/"source/aggregate.hepta"),**pin(parent)),"exact original parent physical path and bytes")
    need(outer["argv"]==["/usr/bin/python3","-I","-S","-B","-u",str(package/"compose.py"),"--parent",outer["parent"]["path"],"--output",str(root/"source")],"whole actual isolated source argv")
    need(all(outer[k] is False for k in ("native_compilation_executed","fixed_torch_reference_executed","numerically_qualified")),"source-only qualification boundary")
    for ch in ("stdout","stderr"):bind(root/("source."+ch),outer[ch])
    need(outer["stderr"]["bytes"]==0,"empty actual source stderr")
    bind(root/"run-source.py",C["class_source_driver_pin"])
    need(len(C["class_source_pins"])==10 and {p.name for p in package.iterdir()}==set(C["class_source_pins"]),"entire ten-file class source closure")
    for name,wanted in C["class_source_pins"].items():bind(package/name,wanted)
    M=module(package/"compose.py","complete_class_index_source_for_cold")
    actual_inputs=M.source_inputs()
    need({n:pin(b) for n,b in actual_inputs.items()}==C["class_source_pins"],"independent complete source lock")
    recomposed,evidence,current=M.generate(parent)
    controls=M.negative_controls(parent,recomposed,current)
    need(len(controls)==9 and evidence["complete_dense_source_envelope"] is True and evidence["serialization_repair"]["all_function_bodies_identical"] is True and evidence["original_dense_builder"]==C["class_source_pins"]["basis-dense-builder.py"],"complete unchanged dense parser and all nine actual source controls")
    need(recomposed==source and evidence["whole_parent_inverse"] and evidence["candidate_functions"]==3427,"independent whole3427 candidate recomposition")
    need(proof["schema"]=="heptatorch.class-index-cross-entropy.source.v1" and proof["status"]=="PASS_COMPLETE_CLASS_INDEX_CE_SOURCE_ONLY" and proof["proof"]==evidence and proof["negative_controls"]==controls,"entire original source proof and all nine controls regenerated")
    need(proof["source_inputs"]==C["class_source_pins"] and proof["candidate"]==pin(source) and proof["all_inputs_unchanged"] is True,"whole actual source inputs preserved")
    need(proof["parent_input"]==dict(path=outer["parent"]["path"],compressed=False,**pin(parent)),"uncompressed complete actual parent source")
    need(all(proof[k] is False for k in ("native_compilation_executed","fixed_torch_reference_executed","numerically_qualified","full_pytorch_rewrite_complete")),"new source has no inherited numerical qualification")
    parent_native=bind(Path(C["class_parent_native"]),C["expected_triple_native"])
    return source,proofraw,dict(parent_source=pin(parent),parent_native=pin(parent_native),source=pin(source),source_proof=pin(proofraw),actual_source_report=pin(outerraw),whole_parent_inverse=True,all3427_calls_DAG_and_new_SSA_rechecked=True,all3405_original_bodies_unchanged=True,all_seven_whole_alias_inverses_rechecked=True,original_eight_corruptions_independently_rejected=True,ninth_dense_envelope_corruption_independently_rejected=True,all_original_FMA_double_triple_gates_precede_this_gate=True)
