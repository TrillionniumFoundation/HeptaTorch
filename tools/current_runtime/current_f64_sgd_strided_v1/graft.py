"""Only extend the validated F64 SGD parameter layout boundary on exact3150."""
import hashlib,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
PARENT=dict(bytes=10302012,sha256="c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3")
CHANGED=("f64sgd2971_step",)
ADDED=("f64sgd3150_layout_admitted",)
OLD_STEP=dict(bytes=4780,sha256="711dfb5b452babcb2f8546ce6474506f64473492e4f4e164b3599cde803cfa59")
HELPER="fn f64sgd3150_layout_admitted(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(start_s:mutbuf,start_node:u64)\n  contiguous_value:u64 = call(start_s,start_node) {\"function\":\"is_contiguous\"}\n  one:u64 = const() {\"value\":1}\n  contiguous:bool = compare.eq(contiguous_value,one)\n  branch contiguous yes() strided(start_s,start_node)\nblock strided(strided_s:mutbuf,strided_node:u64)\n  nonoverlap:u64 = call(strided_s,strided_node) {\"function\":\"leaflayout2849_nonoverlap\"}\n  ret(nonoverlap)\nblock yes()\n  yes_one:u64 = const() {\"value\":1}\n  ret(yes_one)\nend\n".encode()
LAYOUT_DEPENDENCIES={"is_contiguous":{"bytes":1704,"sha256":"daa81c79e2f6395b0168491d4b073a658119215f9b95a7891735aed552353a44"},"getw":{"bytes":809,"sha256":"ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a"},"object_address":{"bytes":607,"sha256":"84dcf6bf58740d7859664891ed463c1024a46c75d13c1364d372eef319afd549"},"so_data_base":{"bytes":227,"sha256":"e01481f439eb4446995d12b0948145b7832d7ecaf870333bd5b50565761e57d5"},"so_uget":{"bytes":827,"sha256":"41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf"},"dptr":{"bytes":475,"sha256":"627f829d54a0c64dd485990989efbcb37d34f56b23d6e6e819dd110f9c12f038"},"leaflayout2849_nonoverlap":{"bytes":4201,"sha256":"3bcc829aabd2d65520ce534c4e4c1bb4b020cf461b2a5a68cc32690120869cb9"},"rankn_stride_base":{"bytes":1005,"sha256":"b553080fa95f022d6ae68fb7b254b6510b0899494ff5614940f9c49b97848fb2"},"private_hold":{"bytes":1603,"sha256":"3f0c4adaf775e3b51ddcfc31612d47f3915b61e5ca7f103834f006fa5d63ed04"},"so_storage_live":{"bytes":1257,"sha256":"7db4e501d11f7bde8e2ba2b5960bb0c47365b48eaf35bb3781ab80feaac978d7"},"so_slot_lookup":{"bytes":2260,"sha256":"c46c6cfc8d96d5bf5a33f3504d8a60e4318b2150cc0ea55f11c8fa1e84930ab4"},"so_slot_at":{"bytes":499,"sha256":"87f3950735aec7163a2ea8f81ccba005ca67a2250989f46a6c32851d021d6bec"},"rankn_shape_base":{"bytes":893,"sha256":"e26016cf778bfc6e538b4476abf491f2710970c2f129e6abd3112367112ad33c"}}
PROTECTED=["f64ad_node_valid","f64ad_geometry","f64ad_binding_valid","gradient_binding","tget","taddr","typed_store","is_contiguous","leaflayout2849_nonoverlap","version_can_bump","bump_version","sgd","f64ad_step","command_argument","f64opt3147_parameter_valid","f64opt3147_retained_enabled"]
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def bodies(raw,count):
 cursor=len(HEADER);need(raw[:cursor]==HEADER,"complete current production envelope");result={}
 for match in FUNCTION.finditer(raw):
  name=match[1].decode();need(match.start()==cursor and name not in result,"complete ordered unique functions")
  result[name]=match[0];cursor=match.end()
 need(cursor==len(raw) and len(result)==count,"every complete source byte and function")
 return result
def generate(parent):
 need(pin(parent)==PARENT,"whole actual3150 parent")
 original=bodies(parent,3150);need(not set(ADDED)&set(original),"new layout helper absent")
 old=original[CHANGED[0]]
 need(pin(old)==OLD_STEP and (HERE/"previous-step.hepta").read_bytes()==old,"entire actual3150 step retained")
 for name,want in LAYOUT_DEPENDENCIES.items():need(pin(original[name])==want,"complete inherited layout dependency "+name)
 before=b'"function":"is_contiguous"';after=b'"function":"f64sgd3150_layout_admitted"'
 need(old.count(before)==1 and after not in old,"one post-validator pre-write layout boundary")
 changed=old.replace(before,after)
 need(changed.count(after)==1 and changed.replace(after,before)==old,"entire original step restored")
 need(parent.count(old)==1,"one complete parent step")
 candidate=parent.replace(old,changed,1)+HELPER
 current=bodies(candidate,3151)
 need((HERE/"layout-step.hepta").read_bytes()==changed+HELPER,"complete literal production HIA")
 inverse=candidate[:-len(HELPER)].replace(changed,old,1)
 need(inverse==parent,"complete current3150 source inverse")
 need(all(current[n]==b for n,b in original.items() if n not in CHANGED),"all3149 other original functions unchanged")
 need(all(current[n]==original[n] for n in PROTECTED),"complete node binding address arithmetic Version graph and dispatcher bodies protected")
 return candidate,dict(schema="heptatorch.current-f64-sgd-strided.graft.v1",parent=PARENT,source=pin(candidate),functions=3151,
  changed=list(CHANGED),added=list(ADDED),whole_parent_inverse=True,complete_step_inverse=dict(original=pin(old),derived=pin(changed),before=before.decode(),after=after.decode(),count=1),
  all3149_other_functions_unchanged=True,protected_current_bodies={n:pin(original[n]) for n in PROTECTED},whole_layout_dependencies=LAYOUT_DEPENDENCIES,
  scope=dict(old_contiguous_path_unchanged=True,old_empty_and_singleton_path_unchanged=True,parameter_node_valid_before_layout=True,
   additional_layout="nonzero active strides strictly exceeding all smaller-stride axis extents, using the entire unchanged inherited nonoverlap predicate",
   overlapping_nonempty_parameters_still_rejected=True,gradient_binding_and_version_preflight_unchanged=True,
   logical_addressing_and_scalar_update_body_unchanged=True,shape_strides_storage_offset_gradient_and_graph_fields_not_written=True,
   parameter_storage_and_one_Version_update_only=True,runtime_qualified=False))
