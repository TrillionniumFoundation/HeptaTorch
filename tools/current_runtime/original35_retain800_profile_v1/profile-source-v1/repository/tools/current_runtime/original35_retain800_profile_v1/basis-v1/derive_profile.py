#!/usr/bin/env python3
"""Explicit whole-file successor of the complete old3395 original35 cold profile.

Generates a source-only profile. It never writes a build receipt or an old
execution profile, and it never grants numerical or Owner qualification.
"""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD_PROFILE = {"bytes":19279,"sha256":"8762d78a7988cc36e8061fea45035db3db3de182bb4511e3882d326a7c25c256"}
OLD_BRIDGE = {"bytes":11035,"sha256":"3c2442dd89e0989e2363e1e3330b2df08fe471d6b37f14f7376452e1e9f6711c"}
OLD_POLICY = {"bytes":8217,"sha256":"57a73a0b6e3bd9ed1cc043adaafad5307501e00f3fd5c1bfa074276ee52f7448"}
SOURCE = {"bytes":11900763,"sha256":"e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03"}
NATIVE = {"bytes":13471744,"sha256":"020fe49aa06cf8374357cb3d828c7577bcdafe72866171805f3ac4c45a857ba6"}
CURRENT = Path("/tmp/HeptaTorch-combined-core3700-native-H-v1/native-sampled-v1")
CAPACITY_ROOT = Path("/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/package/source-package/basis-core3692/basis-core3675/basis-core3670")

def need(v, message):
    if not v:
        raise ValueError("complete original35 profile derivation: " + message)
def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def inverse(raw, proof):
    for row in reversed(proof["edits"]):
        at=row["offset"];before=row["before"].encode();after=row["after"].encode()
        need(raw[at:at+len(after)]==after,"exact entire inverse context")
        raw=raw[:at]+before+raw[at+len(after):]
    need(pin(raw)==proof["original"],"whole predecessor recovered")
    return raw
def edits(raw, changes, expected):
    need(pin(raw)==expected,"complete predecessor source")
    original=raw;rows=[]
    for label,before,after in changes:
        before,after=before.encode(),after.encode()
        need(raw.count(before)==1,"one complete context "+label)
        at=raw.index(before)
        rows.append(dict(label=label,offset=at,before=before.decode(),after=after.decode()))
        raw=raw[:at]+after+raw[at+len(before):]
    proof=dict(schema="heptatorch.original35.common3700.whole-source-inverse.v1",
               original=pin(original),derived=pin(raw),edits=rows,
               complete_original_file_inverse=True,
               original_source_product_process_and_numerical_boundaries_preserved=True,
               numerical_qualification_transferred=False)
    need(inverse(raw,proof)==original,"all original file bytes recovered")
    return raw,proof

def bridge_source(original):
    changes=[
      ("actual complete producer root",
       "PRODUCER_ROOT = Path('/tmp/HeptaTorch-fma3395-int64-argument-paired-v1/build/builder')",
       "PRODUCER_ROOT = Path('/tmp/HeptaTorch-combined-core3700-native-H-v1/native-sampled-v1/build/builder')"),
      ("explicit target bridge schema",
       "schema='heptatorch.full35.actual3395fma.complete-builder-bridge.v1'",
       "schema='heptatorch.full35.actual3700.complete-builder-bridge.v1'"),
      ("same-image qualification source, object population and executable",
       "    need(profile['functions'] == 3395 and profile['units'] == len(profile['object_sha256']) == 29\n"
       "         and profile['source_sha256'] == '0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad'\n"
       "         and profile['native_sha256'] == 'cab1b88a6d058718d791e46c4b5ceabfc1f008b3323ffd091eeb5cb3322618f5',\n"
       "         'only the admitted complete actual3395fma profile')",
       "    need(profile['functions'] == 3700 and profile['units'] == len(profile['object_sha256']) == 32\n"
       "         and profile['source_sha256'] == 'e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03'\n"
       "         and profile['native_sha256'] == '020fe49aa06cf8374357cb3d828c7577bcdafe72866171805f3ac4c45a857ba6',\n"
       "         'only the independently admitted complete actual3700 profile')"),
      ("explicit new qualification bridge namespace",
       '    after = (\'    bridge_path = ROOT / "tools/current_runtime/training_fma3395_int64_full35_v1/builder_bridge.py"\\n\'',
       '    after = (\'    bridge_path = ROOT / "tools/current_runtime/original35_common3700_profile_v1/builder_bridge.py"\\n\''),
      ("explicit new physical source namespace",
       "    paths += [repository / 'tools/current_runtime/training_fma3395_int64_full35_v1' / name",
       "    paths += [repository / 'tools/current_runtime/original35_common3700_profile_v1' / name"),
      ("actual complete original physical reader path population",
       "    need(len(manifest['units']) == 29 and len(paths) == len(set(paths)) == 4 * 29 + 18,\n"
       "         'original129 paths and all five exact additional whole-producer paths')",
       "    need(len(manifest['units']) == 32 and len(paths) == len(set(paths)) == 4 * 32 + 18,\n"
       "         'all 141 original generic paths and five whole-producer paths for actual32 units')")]
    return edits(original,changes,OLD_BRIDGE)

def profile_source(original, policy_raw):
    need(pin(original)==OLD_PROFILE,"entire old3395 profile")
    start=original.index(b"    shared_root = ROOT / policy[\"shared_directory\"]\n")
    stop=original.index(b"    for path, expected in current_pair[\"inputs\"].items():\n",start)
    old_shared=original[start:stop].decode()
    new_shared='''    shared_root = HERE / "current-receipt-reader"
    for name, expected in policy["current_reader_files"].items():
        raw = inputs.bind(shared_root / name, expected["sha256"])
        need(len(raw) == expected["bytes"], "all twelve complete current source/resource reader files")
    shared = load(shared_root / "current_pair.py", "full35_complete_actual3700_pair", inputs,
                  policy["current_reader_files"]["current_pair.py"]["sha256"])
    current_pair = shared.admit(Path(policy["resource_root"]),
        expected_policy_sha256=policy["current_reader_files"]["current-policy.json"]["sha256"],
        expected_source_lock_sha256=policy["current_reader_files"]["source-lock.json"]["sha256"],
        bind=inputs.bind)
    need(current_pair["source"] == policy["source"] and current_pair["native"] == policy["native"]
         and current_pair["units_per_build"] == policy["units"]
         and current_pair["products_per_build"] == policy["products_per_build"],
         "the entire real current pair is independently reread")
'''
    changes=[
      ("complete actual target policy",
       '"57a73a0b6e3bd9ed1cc043adaafad5307501e00f3fd5c1bfa074276ee52f7448"',
       repr(pin(policy_raw)["sha256"])),
      ("new policy schema and observed denominators",
       '    need(policy["schema"] == "heptatorch.original35.actual3395fma-I64.full-cold-policy.v1"\n'
       '         and policy["functions"] == 3395 and policy["units"] == 29\n'
       '         and policy["products_per_build"] == 94, "exact current full cold policy")',
       '    need(policy["schema"] == "heptatorch.original35.actual3700.full-cold-policy.v1"\n'
       '         and policy["functions"] == 3700 and policy["units"] == 32\n'
       '         and policy["products_per_build"] == 103, "exact current full cold policy")'),
      ("whole profile and bridge derivations rechecked on every admission",
       '    bridge = load(HERE / "builder_bridge.py", "full35_actual3395fma_builder_bridge", inputs,\n',
       '    derivation = load(HERE / "derive_profile.py", "full35_complete3700_derivation", inputs,\n'
       '                      policy["bridge_files"]["derive_profile.py"]["sha256"])\n'
       '    derivation.verify_all(HERE, inputs.bind, policy_raw)\n'
       '    bridge = load(HERE / "builder_bridge.py", "full35_actual3700_builder_bridge", inputs,\n'),
      ("complete real source pair resource admission without a fabricated old observation profile",
       old_shared,new_shared),
      ("full original partition retained before actual capacity replay",
       "    planned = partitioner.partition(source, rng, owners, prefix)\n",
       '    original_planned = partitioner.partition(source, rng, owners, prefix)\n'
       '    capacity = load(HERE / "capacity_bridge.py", "full35_complete3700_capacity", inputs,\n'
       '                    policy["bridge_files"]["capacity_bridge.py"]["sha256"])\n'
       '    planned, capacity_replay = capacity.replay(source, rng, owners, prefix, dense, inputs.bind)\n'
       '    need(capacity_replay["complete_actual_capacity_report"]["original_source_units"] ==\n'
       '         [dict(name=name,bytes=len(raw),sha256=sha(raw),\n'
       '               functions=partitioner.build.parse_source(raw,unit=True)["functions"],\n'
       '               signatures=len(partitioner.build.parse_source(raw,unit=True)["signatures"]),\n'
       '               blocks=partitioner.build.parse_source(raw,unit=True)["blocks"],\n'
       '               instructions=partitioner.build.parse_source(raw,unit=True)["instructions"],\n'
       '               external_calls=sum(t.decode() in partitioner.build.parse_source(raw,unit=True)["imports"]\n'
       '                                  for t in partitioner.build.CALL.findall(raw)))\n'
       '          for name,raw in original_planned], "all original greedy units independently reproduced")\n'),
      ("exact current independently replayed source and partition census",
       '    need(functions == policy["functions"] == 3395 and units == policy["units"] == 29\n',
       '    need(functions == policy["functions"] == 3700 and units == policy["units"] == 32\n'),
      ("bind the genuine producer partition files as the qualification source",
       '    for built, manifest, directory in zip(builds, manifests, (first, second), strict=True):\n',
       '    partition_manifest = inputs.bind(paired / "partition/manifest.json", policy["manifest"]["sha256"])\n'
       '    need(len(partition_manifest) == policy["manifest"]["bytes"]\n'
       '         and json.loads(partition_manifest) == manifests[0] == manifests[1],\n'
       '         "the original physical source partition manifest agrees with both original copies")\n'
       '    need(inputs.bind(paired / "partition/runtime.hepta", sha(source)) == source,\n'
       '         "the original partition aggregate is read in full")\n'
       '    for name, raw in planned:\n'
       '        need(inputs.bind(paired / "partition" / (name + ".hepta"), sha(raw)) == raw,\n'
       '             "all original physical partition unit files are reconstructed byte exact")\n'
       '    for built, manifest, directory in zip(builds, manifests, (first, second), strict=True):\n'),
      ("qualification uses the genuine separate source partition, not duplicate native copies",
       '        second_build_sha256=expected_build_sha256[1], source_manifest=str(first / "manifest.json"),\n',
       '        second_build_sha256=expected_build_sha256[1], source_manifest=str(paired / "partition/manifest.json"),\n'),
      ("current capacity proof appended with complete old dense inverse retained",
       '        dense_partitioner_inverse=partition_inverse, complete_current_cold_admission=current_pair,\n',
       '        dense_partitioner_inverse=partition_inverse, complete_current_capacity_partition=capacity_replay,\n'
       '        complete_current_cold_admission=current_pair,\n')]
    return edits(original,changes,OLD_PROFILE)

def policy_inverse(old, current):
    need(pin(old)==OLD_POLICY,"complete previous policy preserved")
    return edits(old,[("entire explicitly new current3700 policy",old.decode(),current.decode())],OLD_POLICY)[1]

def verify_all(here, bind, policy_raw):
    here=Path(here)
    for name,want,generate,target,proofname in [
      ("basis-I64-3395-builder_bridge.py",OLD_BRIDGE,bridge_source,"builder_bridge.py","builder-bridge-inverse.json"),
      ("basis-I64-3395-profile.py",OLD_PROFILE,
       lambda raw:profile_source(raw,policy_raw),"profile.py","profile-inverse.json")]:
        before=bind(here/name,want["sha256"]);need(pin(before)==want,"whole source predecessor")
        actual,proof=generate(before)
        need(bind(here/target)==actual,"entire derived current source "+target)
        need(json.loads(bind(here/proofname))==proof and inverse(actual,proof)==before,
             "complete unchanged predecessor inverse "+target)
    old=bind(here/"basis-I64-3395-policy.json",OLD_POLICY["sha256"])
    need(json.loads(bind(here/"policy-inverse.json"))==policy_inverse(old,policy_raw),
         "entire original policy inverse")

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--basis-directory",type=Path,required=True)
    parser.add_argument("--frozen-repository",type=Path,required=True)
    parser.add_argument("--cold-records",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    a=parser.parse_args();out=a.output
    need(out.is_dir(),"precreated new namespace with frozen current reader and helpers")
    def put(name,raw):
        path=out/name
        if path.exists():
            need(path.read_bytes()==raw,"existing immutable prepared source "+name)
        else:
            with path.open("xb") as stream:stream.write(raw)
        return pin(raw)
    originals={}
    for name,want in [("profile",OLD_PROFILE),("builder_bridge",OLD_BRIDGE),("policy",OLD_POLICY)]:
        ext="json" if name=="policy" else "py"
        raw=(a.basis_directory/("I64-3395-"+name+"."+ext)).read_bytes()
        need(pin(raw)==want,"whole frozen old3395 source "+name)
        originals[name]=raw;put("basis-I64-3395-"+name+"."+ext,raw)
    build=(a.frozen_repository/"tools/current_runtime/build.py").read_bytes()
    need(pin(build)=={"bytes":18770,"sha256":"9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"},"whole original generic build checker")
    put("basis-build.py",build)
    bridge,bridge_inverse=bridge_source(originals["builder_bridge"])
    put("builder_bridge.py",bridge);put("builder-bridge-inverse.json",encode(bridge_inverse))
    policy=json.loads(originals["policy"])
    for key in ("execution_profile","execution_profile_pin","shared_directory","shared_files"):
        del policy[key]
    cold=[(a.cold_records/"build"/name/"build.json").read_bytes()
          for name in ("native-first","native-second")]
    builds=[json.loads(raw) for raw in cold]
    need(all(b["functions"]==3700 and b["units_planned"]==32 and
             b["source_sha256"]==SOURCE["sha256"] and b["native_sha256"]==NATIVE["sha256"]
             for b in builds),"recorded exact current build populations")
    policy.update(schema="heptatorch.original35.actual3700.full-cold-policy.v1",
        paired=str(CURRENT/"build"),resource_root=str(CURRENT),source=SOURCE,native=NATIVE,
        functions=3700,units=32,products_per_build=103,builds=[pin(raw) for raw in cold],
        prefix="combinedcore3700rank",historical_native_qualification_transferred=False)
    products=json.loads((a.cold_records/"build/native-first-products.json").read_bytes())
    need(len(products)==103,"recorded complete current products")
    policy["manifest"]={k:products["manifest.json"][k] for k in ("bytes","sha256")}
    policy["bridge_files"]={name:pin((out/name).read_bytes()) for name in (
        "builder_bridge.py","basis-build.py","basis-qualification.py","capacity_bridge.py",
        "derive_profile.py","basis-I64-3395-builder_bridge.py","basis-I64-3395-profile.py",
        "basis-I64-3395-policy.json")}
    reader=out/"current-receipt-reader"
    policy["current_reader_files"]={p.name:pin(p.read_bytes()) for p in sorted(reader.iterdir()) if p.is_file()}
    need(len(policy["current_reader_files"])==12,"whole original prepared current reader population")
    dense=policy["dense"];dense["builder"]=str(CURRENT/"build/builder")
    dense.update(capacity_wrapper=str(CAPACITY_ROOT/"partition.py"),
      capacity_inverse=str(CAPACITY_ROOT/"partition-inverse.json"),
      capacity_original=str(CAPACITY_ROOT/"frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"),
      actual_partition_report=str(CURRENT/"build/partition/partition.json"))
    policy_raw=encode(policy);put("policy.json",policy_raw)
    put("policy-inverse.json",encode(policy_inverse(originals["policy"],policy_raw)))
    profile,profile_inverse=profile_source(originals["profile"],policy_raw)
    put("profile.py",profile);put("profile-inverse.json",encode(profile_inverse))
    verify_all(out,lambda path,expected=None:checked(path,expected),policy_raw)
    print(json.dumps(dict(status="PASS_WHOLE_SOURCE_ADAPTER_PREPARATION_ONLY",
        profile=pin(profile),bridge=pin(bridge),policy=pin(policy_raw),
        profile_whole_edits=len(profile_inverse["edits"]),
        bridge_whole_edits=len(bridge_inverse["edits"]),
        current_physical_reader_executed=False,
        complete_actual_to_original800_callback_still_required=True,
        same_image_F64_1124_1175_188_11_still_required=True,
        original35_numerically_qualified=False,original_fourteen_field_qualification=False),
        sort_keys=True))

def checked(path,expected=None):
    raw=Path(path).read_bytes()
    need(expected is None or pin(raw)["sha256"]==expected,"prepared full source input")
    return raw

if __name__=="__main__":
    main()
