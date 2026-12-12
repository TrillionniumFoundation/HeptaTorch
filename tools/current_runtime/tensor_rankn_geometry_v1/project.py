#!/usr/bin/env python3
"""Exact rank-N Tensor geometry source over complete1317; source admission only."""
from pathlib import Path
import hashlib,json,re,stat,types
HERE=Path(__file__).resolve().parent
SOURCE="b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94"
PARENT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/is-set-to1317-draft-v1/source-v1/aggregate.hepta")
PARENT_SHA="f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79"
PARENT_PROJECT="1eb2a4ba3cf9bd12b00b0b62d81024a056dcf3d732981059b11d7a6f6e733a26"
PARENT_CONTRACT="69c21c550daea48992031e55479f1cb931b426a302b93ec226a253ea35e0503a"
ATOMS={'before/command.hepta': 'e41f80b041838edd26d80dfb78347ea863b202160b3945f19c3094d8f39c9b5f', 'after/command.hepta': 'f97643193491fd3a0540b7b895e05103e3a662673ddb688e96b56d1e94513619', 'before/public_node.hepta': '737b6d826ab99694590325d6908bdd0d50fa695a209e0980a937765a1284513b', 'after/public_node.hepta': '8f772f092b35d098919dc3c430fcd77f237f88c3521c1c0f76320fd2e732798e', 'before/scalar_peek_public.hepta': '491f72a2695475c02873187c7dad02af596618826136708d3ef7346ecf123ffa', 'after/scalar_peek_public.hepta': '7c67c68e667b862ef90762ebf6f2a3113352680db797e915df068a96662088f9', 'before/private_tensor.hepta': 'e0051951e333bfedf83de696bcfeba4a490aba7955a69b090d81ec1731ff86dd', 'after/private_tensor.hepta': 'f30c3633429158d6b3a5b2ea11a48621dae607ae50dc82cea06e46d6bf0edfee', 'before/valid.hepta': '7f6005273de26583ef62f23ea37b8801cc9b2bea02092d94f7901b923c455891', 'after/valid.hepta': 'c000e0c516eb395221d6421ce5acac12d1357c46bfa3822ec2fbaefbb9598f94', 'before/half_dtype_audit.hepta': '3e1e9874407af28920fce076660aa1159f0702fd66959d72e0fa717a3e0f070f', 'after/half_dtype_audit.hepta': 'd8f6e59df872176671d99e0135e8db508470848095ec5239dfea7d3ab827bc58', 'before/retained_row_release_original.hepta': '0bdd876dd2415f91f288664bdf0176cb455bd06f4e5acb0d627e6eb1c5e5658c', 'after/retained_row_release_original.hepta': '780075bc96896f43fb47fccaa8a0d2c51f916c3730f667c547eec3c46c136d06', 'before/so_audit.hepta': 'f3fcf902defb03a9484c9effdddc589de314a3c53ba8cc425b406510794d5eb3', 'after/so_audit.hepta': '5f646f41b5b4da17cf3f6c4c26e97206a04ac71511f6c59ea7863d14d128c834', 'before/so_audit_records.hepta': '7b8169a2338aa0ea8cf0d3767f843ab787c8ac124713b2feac1eb9ffcb78700c', 'after/so_audit_records.hepta': 'aeb9860337e6bcc0d2a282183d63a07a2650b8170212c1cdc1eb0a800681abfe', 'added/rankn_geometry_count.hepta': '578500ff427af9d3960903d4412f8e8edb3df7fe42169ce571794c7a63b8c8c8', 'added/rankn_wire_geometry_count.hepta': 'a6f499770bc8b9432bbcf0c0485570921809de4a0cb98928abe2e011e98f15e6', 'added/rankn_shape_base.hepta': 'e26016cf778bfc6e538b4476abf491f2710970c2f129e6abd3112367112ad33c', 'added/rankn_stride_base.hepta': 'b553080fa95f022d6ae68fb7b254b6510b0899494ff5614940f9c49b97848fb2', 'added/rankn_descriptor_valid.hepta': '84151f87ef21efbf7ad36a95b1efb239fd8bc0a2c7c9df8033a474b8ed4d3edb', 'added/rankn_lookup.hepta': '053776b6f84296d49f56a103bcc9a1e2aa91b71f0130e23563dc0e70d62e10d9', 'added/rankn_copy_wire_bytes.hepta': 'fc6b9e5c06983ae02962b24e0c8c183642115c6a63de6c741becebd812ff53db', 'added/rankn_copy_buffer_bytes.hepta': '914b7f93d8b2f256911485b7e40dfe7a8a23a57e3c5a785ba9946b32611fca8b', 'added/rankn_make_descriptor.hepta': 'd299c58d30e926f1a50de46bee5980c61b2de0b119ca77269aa421c17dfa9cc7', 'added/rankn_create_from_wire.hepta': 'b0bf636f3d78e955f62bf972b5c9c60e0a5e6525ec59130b7c8c8782ec46077a', 'added/rankn_copy_contiguous.hepta': 'c4a34dddd1986c7e2320f631cd8d138a2d7447ab63a9e1483cd846e3104754c4', 'added/rankn_drop_tensor.hepta': '0870aa512db141a766ece6977e2a332160881303e3a58423115fc8cb372f96b4', 'added/rankn_wire_range.hepta': '634f38e05ebe27b40ec4532e1f3ce47ed7d59e5f54e393f4e4caa184c918b60a', 'added/rankn_response_space.hepta': 'f62627b31ee6201b3bd104d9075d9a25af7cc4e14447502d025a3db43d93c8ed', 'added/rankn_emit_response.hepta': 'a09ab7f397adb130d76689fdf29f475827730ae1632130d81dd9887cbb9df1cb', 'added/rankn_created_result.hepta': '7c10ac8557e8b8922011b5757a9cd32a0ec4ef07f2244c75249bd3233326638e', 'added/rankn_write_query.hepta': 'c6b634cce1f050059983d579adec0f5a4b96ef954ad5100e3750683c07fbc598', 'added/rankn_read_values.hepta': 'd70fc177650ade62977c8fa6500d53866290ca66e3dd60dae17236da824b87ad', 'added/rankn_command.hepta': '267d31455f015e484d981d104ecac3b7c9240299312dac8de46fcf0a8da1d9be', 'added/rankn_register_geometry_hold.hepta': 'd153a8568ddb9f7fb8b7c02a31435ec9481283b3f4f2d580979a744bbb14ec58', 'added/rankn_geometry_hold_valid.hepta': 'ecc58adfd698c24b4ce08130dc85b3580ae21180168b0e9ce2659475446fed8d', 'added/rankn_checked_linear_offset.hepta': 'b51b53abef01c1f80aef472701e9ffa222b2eae40ca387a73cbaadca3bad5302', 'added/rankn_previous_command.hepta': '150ebf8bb13724d3a70870594d868986653b1a75bb059cb08531235bbbec866d', 'added/rankn_previous_public_node.hepta': '1933a367a5d16aaef2b82b126e1a368315a138b2fd21f7b82857b916797f1065', 'added/rankn_previous_scalar_peek_public.hepta': '94e0d272970b59498d0be1147a8fa1d1ae8ae830d5544221503e8602186e1156', 'added/rankn_previous_private_tensor.hepta': 'a6142fb9aebc353cdf5132db9456495978ccdd2bbd3980750c4ba49fd71d58cf', 'added/rankn_previous_valid.hepta': 'edf3332ebd46e5646fb7a68e77ae60632b54baf2d33a349106e2de73fa009051', 'added/rankn_previous_retained_row_release_original.hepta': '968192b3a330601a4938e4d56969d6e17e5d0cc8bbbd8557b130e36a7c09cdd7', 'added/rankn_previous_so_audit.hepta': '952e2b5b4097038037ac421f1820381bf8d0675116754ac29be6ab49ab8da0c3', 'added/rankn_copy_within_owner.hepta': '8524fd52ddaad5863a93943ea2d7fab39f814eef483bc67c96db318a0d5ea3e9'}
CHANGED=['command', 'public_node', 'scalar_peek_public', 'private_tensor', 'valid', 'half_dtype_audit', 'retained_row_release_original', 'so_audit', 'so_audit_records']
ADDED=['rankn_geometry_count', 'rankn_wire_geometry_count', 'rankn_shape_base', 'rankn_stride_base', 'rankn_descriptor_valid', 'rankn_lookup', 'rankn_copy_wire_bytes', 'rankn_copy_buffer_bytes', 'rankn_make_descriptor', 'rankn_create_from_wire', 'rankn_copy_contiguous', 'rankn_drop_tensor', 'rankn_wire_range', 'rankn_response_space', 'rankn_emit_response', 'rankn_created_result', 'rankn_write_query', 'rankn_read_values', 'rankn_command', 'rankn_register_geometry_hold', 'rankn_geometry_hold_valid', 'rankn_checked_linear_offset', 'rankn_previous_command', 'rankn_previous_public_node', 'rankn_previous_scalar_peek_public', 'rankn_previous_private_tensor', 'rankn_previous_valid', 'rankn_previous_retained_row_release_original', 'rankn_previous_so_audit', 'rankn_copy_within_owner']
LOCAL=set(ATOMS)|{"project.py","aggregate.hepta","PROTOCOL.md","source-derivation.json"}
def need(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def stable(path,pin=None):
 path=Path(path);need(path.is_absolute() and path.resolve(strict=True)==path,"canonical absolute input")
 for part in (path,*path.parents):need(not stat.S_ISLNK(part.lstat().st_mode),"no source symlink")
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"single regular source")
 raw=path.read_bytes();z=path.lstat();f=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(f(a)==f(z) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"whole stable pinned bytes "+str(path))
 return raw
def functions(raw):
 rows=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",raw,re.M));out={m[1].decode():m[0] for m in rows}
 need(len(rows)==len(out),"unique whole functions");return out
def structural(candidate,read):
 need(type(candidate)is bytes and sha(candidate)==SOURCE,"entire fixed candidate bytes")
 atom={name:read(HERE/name,pin) for name,pin in ATOMS.items()}
 tail=b"".join(atom["added/"+name+".hepta"] for name in ADDED)
 need(candidate.endswith(tail),"whole exact appended body sequence")
 parent=candidate[:-len(tail)]
 for name in CHANGED:
  old=atom["before/"+name+".hepta"];new=atom["after/"+name+".hepta"]
  need(parent.count(new)==1,"unique complete changed body "+name)
  parent=parent.replace(new,old,1)
 need(sha(parent)==PARENT_SHA and parent==read(PARENT,PARENT_SHA),"complete1317 byte inverse")
 old,new=functions(parent),functions(candidate)
 need(len(old)==1317 and len(new)==1347 and set(new)-set(old)==set(ADDED),"whole declaration populations")
 need(sorted(n for n in old if old[n]!=new[n])==sorted(CHANGED),"exact changed set; all1308 others unchanged")
 for name in ("command","public_node","scalar_peek_public","private_tensor","valid","retained_row_release_original","so_audit"):
  alias="rankn_previous_"+name
  need(atom["added/"+alias+".hepta"]==old[name].replace(("fn "+name+"(").encode(),("fn "+alias+"(").encode(),1),"whole original alias "+name)
 derived=json.loads(read(HERE/"source-derivation.json"))
 for name,key in (("half_dtype_audit","half_edit"),("so_audit_records","slot_edit")):
  edit=derived[key];a=edit["anchor"].encode();b=edit["replacement"].encode()
  need(old[name].count(a)==1 and old[name].replace(a,b,1)==new[name],"only declared old-body edit "+name)
 need(atom["added/rankn_checked_linear_offset.hepta"]==read(Path(derived["root_linear_helper"]["path"]),derived["root_linear_helper"]["sha256"]),"whole independently checked offset helper")
 return parent,atom,derived
def evidence(candidate=None,bind=None):
 inputs={}
 def capture(path,pin=None):
  path=Path(path);raw=stable(path,pin)
  need(path not in inputs or inputs[path]==raw,"one whole physical identity")
  if bind is not None:need(bind(path,sha(raw))==raw,"complete external bind")
  inputs[path]=raw;return raw
 cr=capture(HERE/"source-contract.json");contract=json.loads(cr)
 need(contract["schema"]=="heptatorch.rankn-geometry.source-contract.v1" and contract["source_sha256"]==SOURCE and contract["functions"]==1347,"exact candidate contract")
 need(contract["previous_source_sha256"]==PARENT_SHA and contract["previous_project_sha256"]==PARENT_PROJECT and contract["previous_contract_sha256"]==PARENT_CONTRACT and contract["previous_functions"]==1317,"exact full parent identity")
 need(contract["changed_previous_functions"]==CHANGED and contract["added_previous_functions"]==ADDED and set(contract["local_inputs"])==LOCAL,"complete source domain")
 need(contract["opcode"]==147 and contract["protocol_version"]==1 and contract["rank_max"]==64 and contract["public_dtypes"]==[0,1,2,4,5,6],"explicit geometry ABI")
 need(contract["native_executed"]is False and contract["native_qualification_transferred"]is False and contract["full_rewrite_complete"]is False,"source-only scope")
 for name,pin in contract["local_inputs"].items():
  need(str(Path(name))==name and not Path(name).is_absolute() and ".."not in Path(name).parts,"normalized local atom")
  capture(HERE/name,pin)
 actual=inputs[HERE/"aggregate.hepta"];need(candidate is None or candidate==actual,"entire supplied aggregate")
 parent,atom,derived=structural(actual,capture)
 pp=PARENT.parent/"project.py";pr=capture(pp,PARENT_PROJECT);capture(PARENT.parent/"source-contract.json",PARENT_CONTRACT)
 m=types.ModuleType("_rankn_complete_previous1317");m.__file__=str(pp)
 exec(compile(pr,str(pp),"exec",dont_inherit=True,optimize=0),m.__dict__)
 previous=m.verify_source(parent,capture)
 need(previous["source_sha256"]==PARENT_SHA and previous["functions"]==1317 and previous["native_qualification_transferred"]is False,"actual complete parent source admission")
 for path,raw in list(inputs.items()):need(stable(path,sha(raw))==raw,"all bound complete inputs unchanged")
 return actual,parent,inputs,previous,sha(cr)
def verify_inputs():
 return evidence()[2]
def verify_source(candidate,bind=None):
 actual,parent,inputs,previous,contract_sha=evidence(candidate,bind)
 return dict(previous,source_sha256=SOURCE,functions=1347,source_contract_sha256=contract_sha,
  previous_source_sha256=PARENT_SHA,previous_functions=1317,changed_previous_functions=CHANGED,
  added_previous_functions=ADDED,whole_previous_parent_byte_inverse=True,
  all1308_other_previous_functions_unchanged=True,all_new_complete_bodies_pinned=True,
  native_executed=False,native_qualification_transferred=False,full_rewrite_complete=False,
  rankn_autograd_qualified=False,complete_source_input_count=len(inputs))
def recover_previous(candidate):
 return structural(candidate,stable)[0]
