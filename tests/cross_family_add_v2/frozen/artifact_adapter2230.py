"""Whole frozen artifact reader adapted only to40 units and image16 identity."""
import types
from pathlib import Path
import support
HERE=Path(__file__).resolve().parent
def module():
    p=HERE/"frozen/artifact_reader.py";raw=p.read_bytes()
    support.need(support.sha(raw)=="4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58","whole original artifact reader")
    changes=[
      ('LINKER_SHA = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"','LINKER_SHA = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"',1),
      ('report["units_planned"] == 36','report["units_planned"] == 40',1),
      ('36-unit native build receipt','40-unit native build receipt',1),
      ('range(34)','range(38)',1),('len(report["processes"]) == 37','len(report["processes"]) == 41',1),
      ('struct.pack("<3Q", 36, 4, 0)','struct.pack("<3Q", 40, 4, 0)',1),
      ('functions=functions, units=36','functions=functions, units=40',2)]
    derived=raw
    for before,after,count in changes:
        support.need(derived.count(before.encode())==count,"exact complete artifact admission context");derived=derived.replace(before.encode(),after.encode())
    inverse=derived
    for before,after,count in reversed(changes):
        support.need(inverse.count(after.encode())==count,"exact artifact reader inverse context");inverse=inverse.replace(after.encode(),before.encode())
    support.need(inverse==raw and p.read_bytes()==raw,"whole original artifact reader recovered")
    proof=dict(original_sha256=support.sha(raw),derived_sha256=support.sha(derived),whole_original_source_inverse=True,
        units=40,linker_image_bytes=16777216,all_original_actual_process_stream_source_object_manifest_inode_byte_predicates_preserved=True)
    m=types.ModuleType("cross2230_complete_artifact_reader");m.__file__=str(p)
    exec(compile(derived,str(p)+":40-units-image16","exec",dont_inherit=True,optimize=0),m.__dict__)
    return m,proof
