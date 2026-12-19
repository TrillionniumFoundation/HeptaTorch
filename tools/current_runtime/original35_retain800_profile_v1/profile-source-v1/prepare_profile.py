#!/usr/bin/env python3
"""Materialize exact target profile sources from complete original predecessors."""
import hashlib,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(path,b):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as f:f.write(b)
    path.chmod(0o644);need(path.read_bytes()==b,"whole source readback")
def derive(b,edits):
    old=b;rows=[]
    for label,a,c in edits:
        a=a.encode();c=c.encode();need(b.count(a)==1,"one complete source context "+label)
        rows.append(dict(label=label,before=a.decode(),after=c.decode(),count=1));b=b.replace(a,c)
    value=b
    for e in reversed(rows):
        a=e["before"].encode();c=e["after"].encode();need(value.count(c)==1,"one whole inverse context "+e["label"]);value=value.replace(c,a)
    need(value==old,"every original byte recovered")
    return b,dict(original=pin(old),derived=pin(b),edits=rows,complete_original_file_inverse=True,all_original_resource_limits_preserved=True,numerical_qualification_transferred=False)
def module(p,b,name):
    m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(b,str(p),"exec"),m.__dict__);return m
def main():
    output=ROOT/"profile-source-v1";output.mkdir(exist_ok=False)
    repo=output/"repository";ns=repo/"tools/current_runtime/original35_retain800_profile_v1";ns.mkdir(parents=True)
    for name in("basis-v1","current-receipt-reader"):
        for p in sorted((HERE/name).rglob("*")):
            if p.is_file():put(ns/name/p.relative_to(HERE/name),p.read_bytes())
    for name in("basis-v2-profile.py","basis-v2-capacity.py","basis-v2-inverses.json","basis-v3-profile.py","basis-v3-inverses.json","derive_profile.py"):
        put(ns/name,(HERE/name).read_bytes())
    readers=ROOT/"original-readers";config=json.loads((ROOT/"reader-preparation/configuration.json").read_bytes())
    for name in("basis-build.py","basis-qualification.py","builder_bridge.py"):
        put(ns/name,(readers/"tools/current_runtime"/config["namespace"]/name).read_bytes())
    for name,source in(("staged-build.py","tools/current_runtime/build.py"),("derived-qualification.py","tools/current_runtime/qualification.py"),("original-reader-inverses.json","whole-file-inverses.json")):
        put(ns/name,(readers/source).read_bytes())
    put(ns/"current-receipt-reader/current_pair.py",(HERE/"current_pair.py").read_bytes())
    current=dict(schema="heptatorch.original35.retained800.complete-current-pair-policy.v1",
        build_root=config["build_root"],source_root="/tmp/HeptaTorch-joint-scalar67-ad3836-source-H-v1/source",
        source_package="/tmp/HeptaTorch-joint-scalar67-ad3836-source-H-v1/package",
        basis="/tmp/HeptaTorch-primary-offline-recovery-v1/shared/build-basis",
        original_reader_root="/tmp/HeptaTorch-original35-retain800-original-readers-H-v1/source/package",
        original_reader_source_lock_sha256=pin((readers/"source-lock.json").read_bytes())["sha256"],
        full_source={k:config["full_source"][k]for k in("bytes","sha256")},source=config["projected"],native=config["native"],
        admission=pin((ns/"current-receipt-reader/complete-j/admission.py").read_bytes()))
    put(ns/"current-receipt-reader/current-policy.json",enc(current))
    rows=[dict(path=p.relative_to(ns/"current-receipt-reader").as_posix(),**pin(p.read_bytes()),mode=0o644)
          for p in sorted((ns/"current-receipt-reader").rglob("*"))if p.is_file()]
    put(ns/"current-receipt-reader/source-lock.json",enc(dict(schema="heptatorch.original35.retained800.current-read-source-lock.v1",files=rows)))
    cap_before=(HERE/"basis-v2-capacity.py").read_bytes()
    budget_block='''    budget_before = bind(Path(dense["capacity_before"]), "2e98c8ad87f5280a0a3baf21a3775e169d824f5be4c7adbdf36a8c64aa314267")
    budget_raw = bind(Path(dense["capacity_budget"]), "ebe9c246cec1c71616b56016bbcc073280b783e256b9a8462b000b9f761c21eb")
    need(len(budget_before) == 8991 and len(budget_raw) == 1325, "complete original conservative-budget inputs")
    budget = json.loads(budget_raw)
    need(budget["before"] == pin(budget_before) and budget["after"] == pin(wrapper_raw)
         and budget["full_inverse"] is True and budget["original_hard_limits_unchanged"] is True
         and len(budget["edits"]) == 2, "entire original conservative-budget derivation")
    value = budget_before
    for edit in budget["edits"]:
        old, new = edit["before"].encode(), edit["after"].encode()
        need(value.count(old) == 1, "whole budget forward context")
        value = value.replace(old, new)
    need(value == wrapper_raw, "entire actual9154 capacity source")
    for edit in reversed(budget["edits"]):
        old, new = edit["before"].encode(), edit["after"].encode()
        need(value.count(new) == 1, "whole budget inverse context")
        value = value.replace(new, old)
    need(value == budget_before, "every original8991 capacity producer byte recovered")
'''
    cap_edits=[
     ("exact currently executed conservative capacity wrapper",
      'WRAPPER = {"bytes": 8991, "sha256": "2e98c8ad87f5280a0a3baf21a3775e169d824f5be4c7adbdf36a8c64aa314267"}',
      'WRAPPER = {"bytes": 9154, "sha256": "a630e0770b048f593296d257bfe91cde8d15a758cfe3bcca0b2cf0f6051ab563"}'),
     ("complete original8991-to9154 conservative-budget inverse",
      '    wrapper = load_bytes(wrapper_path, "original35_actual_capacity_wrapper", wrapper_raw)\n',
      budget_block+'    wrapper = load_bytes(wrapper_path, "original35_actual_capacity_wrapper", wrapper_raw)\n'),
     ("actual3632 census and unchanged7000 planning bound",
      'report["source"] == pin(runtime) and report["functions"] == 3700 and',
      'report["source"] == pin(runtime) and report["functions"] == 3632 and\n         report["conservative_instruction_ceiling"] == 7000 and'),
     ("new complete capacity proof scope",
      'schema="heptatorch.original35.complete-actual3700-capacity-replay.v1"',
      'schema="heptatorch.original35.complete-retained800-capacity-replay.v1"')]
    cap,capinv=derive(cap_before,cap_edits);put(ns/"capacity_bridge.py",cap);put(ns/"capacity-inverse.json",enc(capinv))
    before=(HERE/"basis-v3-profile.py").read_bytes()
    profile_edits=[
     ("independent retained800 profile namespace",
      'HERE = Path(__file__).resolve().parent.parent / "original35_common3700_profile_v1"',
      'HERE = Path(__file__).resolve().parent.parent / "original35_retain800_profile_v1"'),
     ("exact whole-policy binding",
      '''policy_raw = inputs.bind(HERE / "policy.json", 'ac205001773377f7be924d4c3155c69522430e2a67707ce4c2a7e257c210d50a')''',
      '''policy_raw = inputs.bind(HERE / "policy.json", 'RETAIN800_EXACT_POLICY_SHA256')'''),
     ("actual complete retained source and product populations",
      '''policy["schema"] == "heptatorch.original35.actual3700.full-cold-policy.v1"
         and policy["functions"] == 3700 and policy["units"] == 32
         and policy["products_per_build"] == 103''',
      '''policy["schema"] == "heptatorch.original35.retained800.full-cold-policy.v1"
         and policy["functions"] == 3632 and policy["units"] == 31
         and policy["products_per_build"] == 100'''),
     ("current complete reader closure description",
      '"all twelve complete current source/resource reader files"',
      '"all complete current source/resource reader files with their exact fixed closure"'),
     ("complete original capacity replay with retained source binding",
      '''load(Path(__file__).resolve().parent.parent / "original35_common3700_profile_v2/capacity_bridge.py",
                    "full35_complete3700_capacity_canonical_json", inputs,
                    "a8bbce809202a52d7bacc9c675deb6844ac4add08b0a1e3c1cc8c152c184a4cd")''',
      'load(HERE / "capacity_bridge.py",\n                    "full35_complete_retained800_capacity_canonical_json", inputs,\n                    '+repr(pin(cap)["sha256"])+')'),
     ("exact current complete projected census",
      'functions == policy["functions"] == 3700 and units == policy["units"] == 32',
      'functions == policy["functions"] == 3632 and units == policy["units"] == 31')]
    template,profileinv=derive(before,profile_edits)
    put(ns/"profile-template.py",template);put(ns/"profile-template-inverse.json",enc(profileinv))
    policy=json.loads((ns/"basis-v1/policy.json").read_bytes())
    policy.update(schema="heptatorch.original35.retained800.full-cold-policy.v1",paired=config["build_root"],
        resource_root=str(Path(config["build_root"]).parent),source=config["projected"],native=config["native"],
        functions=3632,units=31,products_per_build=100,builds=config["builds"],
        prefix="retain800v1",manifest=config["manifest"])
    dense=policy["dense"];base="/tmp/HeptaTorch-primary-offline-recovery-v1/shared/build-basis/package/capacity"
    dense.update(builder=config["producer_root"],capacity_wrapper=base+"/partition.py",
        capacity_original=base+"/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
        capacity_inverse=base+"/partition-inverse.json",capacity_before=base+"/partition-capacity-before.py",
        capacity_budget=base+"/object-budget-derivation.json",
        actual_partition_report=config["build_root"]+"/partition/partition.json")
    policy["bridge_files"]={p.relative_to(ns).as_posix():pin(p.read_bytes())for p in sorted(ns.rglob("*"))
                            if p.is_file()and not p.is_relative_to(ns/"current-receipt-reader")}
    policy["current_reader_files"]={p.relative_to(ns/"current-receipt-reader").as_posix():pin(p.read_bytes())
                                   for p in sorted((ns/"current-receipt-reader").rglob("*"))if p.is_file()}
    policyraw=enc(policy);put(ns/"policy.json",policyraw)
    actual=template.replace(b"RETAIN800_EXACT_POLICY_SHA256",pin(policyraw)["sha256"].encode())
    put(repo/"tools/current_runtime/successor_admission/profile.py",actual)
    verifier=module(ns/"derive_profile.py",(ns/"derive_profile.py").read_bytes(),"retained800_complete_profile_source_checker")
    def bind(p,expected=None):
        b=Path(p).read_bytes();need(expected is None or pin(b)["sha256"]==expected,"whole fixed source "+str(p));return b
    proof=verifier.verify_all(ns,bind,policyraw)
    for p in repo.rglob("*.py"):compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0)
    put(output/"source-preparation.json",enc(dict(**proof,profile_inverse_edits=len(profile_edits),
        capacity_inverse_edits=len(cap_edits),actual_current_pair_admitted=False,
        original35_qualified=False,same_image_F64_qualified=False)))
    print(json.dumps(dict(status="PREPARED_COMPLETE_ORIGINAL35_RETAINED_PROFILE_SOURCES_ONLY",
        profile=pin(actual),policy=pin(policyraw),capacity=pin(cap),files=sum(p.is_file()for p in repo.rglob("*")),
        profile_inverse_edits=len(profile_edits),capacity_inverse_edits=len(cap_edits)),sort_keys=True))
if __name__=="__main__":main()
