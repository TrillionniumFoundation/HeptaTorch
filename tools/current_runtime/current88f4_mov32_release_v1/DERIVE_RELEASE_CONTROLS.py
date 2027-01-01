import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/"integration88f4-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(n,b):
 p=HERE/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
before=(OLD/"BUILD_RELEASE.py").read_text()
assert pin(before.encode())==dict(bytes=10820,sha256="38ce490ee320b85e85567589b2741786fbec07db6ad5a8c4d9e86e3c6eeeefeb")
entry=(OLD/"release-v1/ENTRY.py").read_bytes()
assert pin(entry)==dict(bytes=11422,sha256="8bef7f7916edaa071053c085538937af6f4004ea9dfbb4c7c4c8466026fd9121")
old_profile="378cee32b8536f1b519912b9fa0982aa7958dee7a55e96fa2507cfcebc7c97c0"
new_profile="49cf760a608045baf84f4b1550619c9d537a9b3145dda75cd063a55b9bde0da9"
assert entry.count(old_profile.encode())==1
expected_entry=pin(entry.replace(old_profile.encode(),new_profile.encode()))
pairs=[
(old_profile,new_profile),
('IMAGE = {"bytes": 16769024, "sha256": "f221ad192bc40b4372f731dad5306c2da67ff8ae4a36e8b14a7226d83dc87665"}','IMAGE = {"bytes": 16441344, "sha256": "dce1bb7a93bbba885c22e0c4ec91c3a58c7496e74884ee5678399dd05c83e760"}'),
("HeptaTorch_current88f4_release_v1.zip","HeptaTorch_current88f4_mov32_release_v1.zip"),
('"current88f4-materialized-layout"','"current88f4-materialized-layout-mov32"'),
('"native_and_machine_commit": "37a9b11734c588b71591f707b58a8b4c2971ac21"','"native_build_commit": "bf1b434502e1d581aa1c0a008dad7ae3a75fd8df"'),
('"source_package_unchanged": True, "client_from_complete_native60_capture": CAPTURE_INDEX,','"source_package_unchanged": True, "client_from_complete_native60_capture": CAPTURE_INDEX,\n                "compiler_bootstrap_commit": "4310ce67f0f5d4b2e80e3161e37452e92800f6fe",\n                "source_compiler_binding_commit": "bf1b434502e1d581aa1c0a008dad7ae3a75fd8df",\n                "new_compiler_machine_equivalence_and_application_acceptance_are_separate": True,'),
("8bef7f7916edaa071053c085538937af6f4004ea9dfbb4c7c4c8466026fd9121",expected_entry["sha256"]),
("exact entry already used by independent machine64","exact separately bound new-compiler source entry")]
after=before
for a,b in pairs:
 assert after.count(a)==1 and b not in after,(a,after.count(a))
 after=after.replace(a,b)
reverse=after
for a,b in reversed(pairs):
 assert reverse.count(b)==1
 reverse=reverse.replace(b,a)
assert reverse==before
ast.parse(after)
template=(OLD/"INSTALL_TEMPLATE.py").read_bytes()
assert pin(template)==dict(bytes=7946,sha256="728b86fe8ecda286dab5441ae4752a70313d931e1578570240383a7d28156c98")
basis=(OLD/"basis/ENTRY.py").read_bytes()
assert pin(basis)==dict(bytes=11421,sha256="a18fd45520cd432482180d9236bff82214a6dd0e1058d89ceeed8338ad681a20")
rows=[put("BUILD_RELEASE.py",after.encode()),put("INSTALL_TEMPLATE.py",template),put("basis/ENTRY.py",basis)]
rel=dict(schema="heptatorch.compact-release.whole-binding-inverse.v1",before=pin(before.encode()),after=pin(after.encode()),before_utf8=before,after_utf8=after,edits=pairs,whole_forward_reverse_inverse=True,original_archive_source_installer_and_resource_algorithms_unchanged=True,expected_new_entry=expected_entry,new_native_executed=False)
rows.append(put("COMPLETE_BUILDER_RELATION.json",(json.dumps(rel,indent=2,sort_keys=True)+"\n").encode()))
print(json.dumps(dict(status="PASS_BINDINGS_ONLY",rows=rows,expected_new_entry=expected_entry),sort_keys=True),flush=True)
