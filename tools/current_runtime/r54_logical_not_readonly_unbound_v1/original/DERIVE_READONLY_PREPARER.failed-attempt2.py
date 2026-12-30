"""Derive a new explicit readonly preparation; preserve every original gate."""
from pathlib import Path
import ast,hashlib,json,types
R=Path(__file__).resolve().parent
M=R.parent/'logical-not-machine-next-v2'
helper=(M/'original/MACHINE_BINDING_FACTORY.py').read_bytes()
F=types.ModuleType('whole_inverse');F.__file__='whole_inverse';exec(compile(helper,F.__file__,'exec'),F.__dict__)
old=(R/'original/PREPARE_UNIFIED_READONLY.py').read_bytes();cur=old;edits=[]
def change(a,b,label):
 global cur
 if isinstance(a,str):a=a.encode()
 if isinstance(b,str):b=b.encode()
 cur,e=F.replacement(cur,a,b,label);edits.append(e)
def every(a,b,label):
 if isinstance(a,str):a=a.encode()
 if isinstance(b,str):b=b.encode()
 lines=[line for line in cur.splitlines(keepends=True)if a in line];assert lines,a
 for i,line in enumerate(lines):change(line,line.replace(a,b),label+' complete line '+str(i+1))
change('unified readonly machine route','logical_not readonly machine route','new isolated source generation')
change('MACHINE = BASE / "unified-machine-next-v1"','MACHINE = BASE / "logical-not-machine-next-v2"','explicit complete bound current machine package')
change('helper_path = BASE / "machine-original/prepared/prepared-final/MACHINE_BINDING_FACTORY.py"','helper_path = MACHINE / "original/MACHINE_BINDING_FACTORY.py"','same original19499 helper bytes at restored local input')
change('original/UNIFIED_SOURCE_INDEX.actual.json','original/SOURCE_INDEX.actual.json','actual f7ec source index filename')
every('r54-unified-page-stack','r54-logical-not','new actual H output roots and key')
every('r54.unified-page-stack','r54.logical-not','new explicit schema')
every('== 102','== 129','entire original129 controller inverse steps')
every('all102','all129','entire current machine proof adaptation population')
every('entire102','entire129','full original machine inverse count')
every('== 26477','== 26479','current parsed external-call census')
every('unified_fresh65_byte_relation','logical_not_fresh65_product_relation','complete new actual product and HIA startup relation')
a=cur.index(b"factory_edit(b'    need(len(proof[\"units\"]) == 64")
b=cur.index(b'\nfor line in list(factory.splitlines',a)
oldblock=cur[a:b]
original=b'    need(len(proof["units"]) == 64, "all64 complete archived machine units")\n'
new=b'''    need(proof["page_stack_authority"] == report["original_cold_authority"]["page_stack_authority"]
         and proof["logical_not_fresh65_product_relation"] == report["logical_not_fresh65_product_relation"],
         "complete current linker and new product relations retained")
    relation = proof["logical_not_fresh65_product_relation"]
    authority = proof["page_stack_authority"]
    need(relation["schema"] == "r54.logical-not.machine-complete-current-products-and-startup.v1"
         and relation["current_source_index"] == Q["source_index"] and relation["current_native"] == Q["native"]
         and relation["whole_current64_decoder_completed"] is True
         and relation["all64_current_products_checked"] is True and relation["whole_current_link_checked"] is True
         and relation["old_object_equality_required"] is False and relation["old_native_equality_required"] is False
         and relation["native_executed"] is False and relation["previous_qualification_inherited"] is False
         and all(relation[key] is None for key in ("full_SOURCE_admission", "original32_qualification", "full3043_qualification"))
         and relation["actual_relation"] == authority["whole_image_relation"]
         and relation["complete_relation"] == authority["whole_image"]
         and relation["complete_relation"]["current_native"] == ident(Q["native"])
         and relation["complete_relation"]["whole_actual_HIA_header_executed"] is True
         and relation["complete_relation"]["complete64_machine_replay_required"] is True
         and authority["old_object_equality_required"] is False and authority["old_native_equality_required"] is False
         and authority["all_original_builder_algorithms_unchanged"] is True
         and authority["original24MiB_resource_test_qualification"] is None,
         "complete newly compiled current products and exact HIA startup without an old equality assumption")
'''+original
newblock=('factory_edit('+repr(original)+',\n             '+repr(new)+',\n             "complete current original65 products and whole startup proof, no inherited bytes or qualification")\n').encode()
change(oldblock,newblock,'replace prior same-HIA byte relationship with complete actual changed-HIA product/startup relationship')
ast.parse(cur);compile(cur,'PREPARE_LOGICAL_NOT_READONLY.py','exec')
inverse=F.source_inverse(old,cur,edits,'r54.logical-not.readonly-preparer.whole-inverse.v1')
for name,raw in [('PREPARE_LOGICAL_NOT_READONLY.py',cur),('PREPARER_WHOLE_INVERSE.json',F.encode(inverse))]:
 with (R/name).open('xb')as f:f.write(raw)
print(json.dumps(dict(preparer=F.pin(cur),edits=len(edits)),sort_keys=True))
