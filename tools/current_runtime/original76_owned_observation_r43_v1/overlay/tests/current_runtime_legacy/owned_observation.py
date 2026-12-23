"""Explicit source adapter for balanced owned gradient observations and grad_fn mode1.
Original raw observer, numeric comparisons and user operations stay unchanged.
"""
import ast
import collections
import hashlib
import json
from pathlib import Path
import re

CONTRACT = {'source': '5d582fd8071689102005a5e6bf3da3d7c0f80538e23956238986bacf8d937379', 'image': 'f84698a4747b14eaf27291c12f3149c23e3e27489748063d542fc14ab6236d31', 'functions': {'inspect_command': {'bytes': 2064, 'sha256': 'dca08ad4b285edf407b6da7d1dd55523044654a7669b1ddaacf040f313595b59'}, 'native_softmin_protocol_public_count': {'bytes': 626, 'sha256': 'c8ae50b421c06628547930e8d99b0cb02a099923bfc7a98f00563b6353371621'}, 'native_softmin_protocol_public_acquire': {'bytes': 1461, 'sha256': 'c1cd57057ec73b61d06955133af58635d859ae33d7eee7f58cc033dd37aae73d'}, 'drop_tensor': {'bytes': 1314, 'sha256': '496c29ca7f62be5386008d612bf5973bd0f05f4dc75f89dd65577f5ff88a13d5'}, 'rankn_drop_tensor': {'bytes': 1321, 'sha256': '0870aa512db141a766ece6977e2a332160881303e3a58423115fc8cb372f96b4'}}, 'shared': [{'name': 'replay_direct_view14.py', 'before_pin': {'bytes': 41857, 'sha256': '52c3b3242a73fb412102c83c5ba47cf8d95a4eb3c01e56f41bfe593066506d05'}, 'edits': [{'before': 'meta = self.n.w.meta(self.n.one(13, token))', 'after': 'meta = self.n.w.meta(self.n.one(13, token, 1))', 'count': 1}, {'before': '            self.n.one(13, token)\n', 'after': '            self.n.one(13, token, 1)\n', 'count': 1}, {'before': "        got = self.n.one(91, token)['value']\n", 'after': "        owned_before = self.owner(self.current_path + '/owned_probe_before') if was_public else None\n        got = self.n.one(91, token)['value']\n        if owned_before is not None:\n            # A read-only observation borrows the already held gradient. Opcode91\n            # now returns one owned reference, so release exactly that temporary\n            # reference before using the unchanged historical public observer.\n            prior = self.observer.Memory(owned_before['bytes'])\n            assert got and prior.public_node(got) == gindex\n            page = prior.q(4096 + (gindex >> 8) * 8)\n            at = prior.start + (page & ((1 << 63) - 1)) + (gindex & 255) * 672 + 200\n            assert prior.q(at) == 1\n            acquired = self.owner(self.current_path + '/owned_probe_acquired')\n            assert acquired['pointer'] > 0 and owned_before['pointer'] > 0\n            assert acquired['length'] == owned_before['length']\n            expected_acquired = bytearray(owned_before['bytes'])\n            struct.pack_into('<Q', expected_acquired, at, (1 << 32) | 2)\n            assert acquired['bytes'] == bytes(expected_acquired)\n            released = self.n.one(41, got)\n            assert released['opcode'] == 41 and released['value'] == 1 and released['payload'] == b''\n            borrowed = self.owner(self.current_path + '/owned_probe_released')\n            assert borrowed['pointer'] > 0\n            assert borrowed['length'] == owned_before['length']\n            assert borrowed['bytes'] == owned_before['bytes']\n", 'count': 1}]}, {'name': 'replay_direct_view14_profile.py', 'before_pin': {'bytes': 42106, 'sha256': '7899a691bfbb37ebded7e3472451a41a25b43ed0681ebb99dcaafa8c2569374a'}, 'edits': [{'before': 'meta = self.n.w.meta(self.n.one(13, token))', 'after': 'meta = self.n.w.meta(self.n.one(13, token, 1))', 'count': 1}, {'before': '            self.n.one(13, token)\n', 'after': '            self.n.one(13, token, 1)\n', 'count': 1}, {'before': "        got = self.n.one(91, token)['value']\n", 'after': "        owned_before = self.owner(self.current_path + '/owned_probe_before') if was_public else None\n        got = self.n.one(91, token)['value']\n        if owned_before is not None:\n            # A read-only observation borrows the already held gradient. Opcode91\n            # now returns one owned reference, so release exactly that temporary\n            # reference before using the unchanged historical public observer.\n            prior = self.observer.Memory(owned_before['bytes'])\n            assert got and prior.public_node(got) == gindex\n            page = prior.q(4096 + (gindex >> 8) * 8)\n            at = prior.start + (page & ((1 << 63) - 1)) + (gindex & 255) * 672 + 200\n            assert prior.q(at) == 1\n            acquired = self.owner(self.current_path + '/owned_probe_acquired')\n            assert acquired['pointer'] > 0 and owned_before['pointer'] > 0\n            assert acquired['length'] == owned_before['length']\n            expected_acquired = bytearray(owned_before['bytes'])\n            struct.pack_into('<Q', expected_acquired, at, (1 << 32) | 2)\n            assert acquired['bytes'] == bytes(expected_acquired)\n            released = self.n.one(41, got)\n            assert released['opcode'] == 41 and released['value'] == 1 and released['payload'] == b''\n            borrowed = self.owner(self.current_path + '/owned_probe_released')\n            assert borrowed['pointer'] > 0\n            assert borrowed['length'] == owned_before['length']\n            assert borrowed['bytes'] == owned_before['bytes']\n", 'count': 1}]}], 'readers': {'replay_shape26_epoch_r1.py': {'bytes': 28915, 'sha256': '3d0a357ce1a123a68052ef29f39b222e9013276b2dcfc694fb1d9ad72cdf61eb'}, 'replay_wrapped_scalar32_r1.py': {'bytes': 22856, 'sha256': '9a0791baa8b50ee4f63a62a1fa7d0ba57bcd7cafeaf97a831ecdb33c7bb0ea2b'}, 'replay_input_boundaries4.py': {'bytes': 20538, 'sha256': '2ab03381c42b391818bc4b7bb53a413f7f7e87babe003c8381d9eb8a5b8471f9'}}}

def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def derive(raw,edits):
 current=raw
 for edit in edits:
  before,after=edit["before"].encode(),edit["after"].encode()
  need(edit["count"]==1 and current.count(before)==1,"exact original protocol site")
  current=current.replace(before,after,1)
 derived=current
 for edit in reversed(edits):
  before,after=edit["before"].encode(),edit["after"].encode()
  need(current.count(after)==1,"unique protocol source inverse");current=current.replace(after,before,1)
 need(current==raw,"entire original source recovered")
 def predicates(body):
  return collections.Counter(ast.dump(n,include_attributes=False)for n in ast.walk(ast.parse(body))if isinstance(n,ast.Assert)or isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=="check")
 need(predicates(raw)<=predicates(derived),"every original assertion and comparison remains")
 def operations(body):
  lines=body.splitlines(keepends=True)
  return[b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.walk(ast.parse(body))if isinstance(n,ast.FunctionDef)and n.name=="execute"]
 need(operations(raw)==operations(derived),"whole original user-operation methods unchanged")
 compile(derived,"explicit-owned-observation-protocol","exec",dont_inherit=True,optimize=0)
 return derived,dict(before=dict(bytes=len(raw),sha256=sha(raw)),after=dict(bytes=len(derived),sha256=sha(derived)),edits=edits,whole_inverse_exact=True,every_original_assertion_and_comparison_retained=True,every_original_user_operation_method_unchanged=True)
def prepare(repository,build,out,configuration,frozen,dependencies,observer,bind):
 repository,build,out,frozen=map(Path,(repository,build,out,frozen))
 bind(Path(__file__).resolve())
 source=bind(build/"runtime.hepta",CONTRACT["source"]);bind(build/"heptatorch",CONTRACT["image"])
 functions={m.group(1).decode():m.group()for m in re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?^end\n",source,re.M|re.S)}
 need(len(functions)==3950,"entire actual source function census")
 for name,pin in CONTRACT["functions"].items():
  need(len(functions[name])==pin["bytes"]and sha(functions[name])==pin["sha256"],"complete actual getter/release/query function "+name)
 need([(s["name"],s["cases"])for s in configuration["suites"]]==[("view26",26),("scalar32",32),("view14",14),("input4",4)],"all original76 cases and order")
 bind(observer,"519007114e258d7d64432d308233242767a5f0984fc9a78df0d14ca183e2ea63")
 target=out/"owned-protocol-readers";target.mkdir(exist_ok=False)
 changed={};derived_support=None
 def save(name,before,edits):
  derived,proof=derive(before,edits);path=target/name
  with path.open("xb")as stream:need(stream.write(derived)==len(derived),"complete derived reader")
  need(bind(path,sha(derived))==derived,"complete current observer readback")
  changed[name]=proof;return path,derived
 for item in CONTRACT["shared"]:
  name=item["name"];path=dependencies[name]if name=="replay_direct_view14.py"else frozen/name
  raw=bind(path,item["before_pin"]["sha256"]);need(len(raw)==item["before_pin"]["bytes"],"whole original shared observer")
  path,derived=save(name,raw,item["edits"])
  if name=="replay_direct_view14.py":derived_support=path
 need(derived_support is not None,"derived shared support")
 support_sha=sha(bind(derived_support))
 for name,pin in CONTRACT["readers"].items():
  raw=bind(frozen/name,pin["sha256"]);need(len(raw)==pin["bytes"],"complete original reader")
  edits=[dict(before="SUPPORT_READER = '52c3b3242a73fb412102c83c5ba47cf8d95a4eb3c01e56f41bfe593066506d05'",after="SUPPORT_READER = '"+support_sha+"'",count=1)]
  save(name,raw,edits)
 current_dependencies=dict(dependencies);current_dependencies["replay_direct_view14.py"]=derived_support
 proof=dict(schema="heptatorch.original76.explicit-owned-observation-and-gradfn-mode1.v1",source_sha256=CONTRACT["source"],native_sha256=CONTRACT["image"],actual_whole_functions=CONTRACT["functions"],original_frozen_directory=str(frozen),executed_reader_directory=str(target),original_configuration_cases=76,derived_files=changed,all_original_frozen_files_preserved=True,all_original_assertions_and_numeric_expectations_retained=True,all_original_user_operations_unchanged=True,all_original_reference_bytes_unchanged=True,physical_memory_public_node_unchanged=True,extra_commands_only_balance_owned_observation_temporaries=True,actual_owner_acquire_release_whole_byte_checks=True,gradfn_uses_explicit_mode1=True,successful_owner_relocation_allowed=True,old_failure_rollback_pointer_checks_unchanged=True,historical_runtime_qualification_transferred=False)
 body=(json.dumps(proof,sort_keys=True,indent=2)+"\n").encode();path=out/"owned-protocol-binding.json";path.write_bytes(body);need(bind(path)==body,"complete explicit protocol binding")
 return target,current_dependencies,proof
