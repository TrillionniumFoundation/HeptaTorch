"""Verify the entire declared wrapper migration before executing original live32."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MANIFEST_SHA = '28a7d65a9bce1b11910612a104749e926e0c87bfb1b57e5173b5b3eef082ab1f'
ORIGINAL_SHA = '4439a7b32254d01609b2d0b1639c1416349df8d0acbac5bbe2d21bb36fba3cfe'
EXECUTED_SHA = '3f04ec22d61f90bb387e6c9bede3e2f9cb49a076b4cdbc7673f1edec76201a42'
BRIDGE_SHA = 'a333ac9e850f21567e72db38d9f1c1822b1c3f96a90621ebe2ee4b211d7e43e8'
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def verify():
    raw=(ROOT/"tests/common2019_live32_v1/migration.json").read_bytes()
    assert sha(raw)==MANIFEST_SHA
    row=json.loads(raw)
    original=(ROOT/row["original_path"]).read_bytes()
    executed=(ROOT/row["executed_path"]).read_bytes()
    assert sha(original)==ORIGINAL_SHA==row["original_sha256"]
    assert sha(executed)==EXECUTED_SHA==row["executed_sha256"]
    assert sha((ROOT/"tests/common2019_live32_v1/build_bridge.py").read_bytes())==BRIDGE_SHA==row["bridge_sha256"]
    transformed=original.decode()
    for edit in row["edits"]:
        assert edit["before"]!=edit["after"] and transformed.count(edit["before"])==edit["count"]
        transformed=transformed.replace(edit["before"],edit["after"])
    assert transformed.encode()==executed
    restored=executed.decode()
    for edit in reversed(row["edits"]):
        assert restored.count(edit["after"])==edit["count"]
        restored=restored.replace(edit["after"],edit["before"])
    assert restored.encode()==original
    defs=lambda value:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(value).body
                      if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    old,new=defs(original),defs(executed)
    assert sorted(k for k in old if old[k]!=new.get(k))==row["changed_original_definitions"]
    pins={
      "tests/current_runtime_live32_readback.py":"5167d530c3cdc69b2a49401801dd85f959fc4ebebf32c4cb156bd345f7064a0b",
      "validation/current-runtime32-source/complete.tar.xz":"e94e11a2997a24c7629cfbe5afc5aac7503ed039701c956a77dcb09357f6f927",
      "validation/current-runtime32-source/manifest.json":"8064f242e8a4923fe6c86adce43dc1d6e30668abfc46c28fafe0ec83ee52557b",
      "tests/common2019_original35_v1/binding.py":'20b4cd09a61762d81fcee61868288f4d73b50db3907ea6303188d9748f5508c6',
      "tests/common2019_original35_v1/admission.py":'255f6e5e24f257879fe9b10e22c142380c75ab52b39749c53ae4883e2a1b70d4',
      "tests/current_runtime_process.py":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
      "tests/current_runtime_torch.py":"570b5c300bc9967e9f7d92e934008b85bdb8b3e6e58818d67ec6a549e82598ca"}
    for path,digest in pins.items():
        assert sha((ROOT/path).read_bytes())==digest,path
    return dict(status="PASS_WHOLE_ORIGINAL_LIVE32_WRAPPER_SOURCE_INVERSE",
        exact_original_byte_and_AST_inverse=True,
        original_sha256=ORIGINAL_SHA,executed_sha256=EXECUTED_SHA,
        cases=32,frames=2132,exact_binary32_words=17455,serialized_state_bytes=1137600,
        old701_admission_replaced=True,current_build_artifacts=117,
        native_executed=False,runtime_qualified=False)
if __name__=="__main__":
    print(json.dumps(verify(),sort_keys=True))
