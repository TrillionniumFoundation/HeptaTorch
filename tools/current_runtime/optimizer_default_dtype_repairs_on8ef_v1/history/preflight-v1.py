import ast,hashlib,json,re,resource,signal
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
R=Path('/home/qq/HeptaTorch-work/owner-defaultdtype-repair-on8ef-r71-v1/controls')
b=(R/'PREPARE_SHARED_RMS_COMPLETE113.v1.py').read_bytes();assert hashlib.sha256(b).hexdigest()=='ee0532f2a140d0c5a5580cd8ed8180c9bc8271fe20a1b2221e0ff6b20f6e46df';ast.parse(b)
p=Path('/home/qq/HeptaTorch-work/precision-dd860-seed4068-composition-r71-v1/result-v3/package/source82/tools/current_runtime/source/runtime.hepta');raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='8ef6dabda54eb9d48acfa3386b32f98efb6f37e7aa6ed632c11e4b6e9368ee50'
names=set(re.findall(rb'^fn ([A-Za-z0-9_]+)\\(',raw,re.M))
wanted=['owned_rankn_adam_publish','ranknmmad3128_publish','ranknmmad3128_dtype','private_tensor','rankn_previous_private_tensor','shape_pointer','rankn_shape_base','rankn_stride_base','rankn_to_copy_offset','typed_descriptor','valid','tget','gradient_binding','version_can_bump','optimizer_audit_reference','private_retain','private_release','node_release','public_node','rankn_previous_public_node','ranknmmad3128_grad_clear']
missing=[n for n in wanted if n.encode() not in names];assert not missing,missing
print(json.dumps({'status':'PASS_COMPOSER_AST_AND_COMPLETE_PARENT_PROVIDER_NAMES','source_definitions':len(names),'required_existing_providers':len(wanted),'source_or_native_executed':False}),flush=True)
