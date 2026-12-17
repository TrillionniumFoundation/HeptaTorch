"""Retain the entire failed v4 reader and prove its exact representation correction."""
import hashlib,json
from pathlib import Path
PREVIOUS=Path("/tmp/HeptaTorch-common2778-desktop-pip-cache-source-v4")
PINS=json.loads("{\"cache_admission.py\":{\"bytes\":3769,\"sha256\":\"c8b51b4ced9fc006cf0067b605b44c904e9bf5ea130d7e5d70a75a851ee6ffda\"},\"cache_provenance.py\":{\"bytes\":10563,\"sha256\":\"491312d4ecfa13bd4a66a100ac808286aeef1cf25b5263c31a17203d27400730\"},\"check.py\":{\"bytes\":5768,\"sha256\":\"ac6cc910ff197e4a1bc78c95c24c788e2525a8005696beaf29ee58800826f36f\"},\"original-pip-download.py\":{\"bytes\":6086,\"sha256\":\"8b44e7e79083e43ed7604158dd3c6261a09fd0e69a4d0e9249c3600ac49e575e\"},\"original/cache_admission.py\":{\"bytes\":6497,\"sha256\":\"d99f24cd180ac956e1e7073823e721a47c56a8687d4a8081d25841cd72edbddb\"},\"original/check.py\":{\"bytes\":5169,\"sha256\":\"f891be22386caa2ec56909a2bc1a24f9bfd879a9c86146cd3cbf489f85666811\"},\"original/pip_transport.py\":{\"bytes\":11777,\"sha256\":\"0ac5c961616e0e8e67fda9cacb8b1cb93babb30e6db168b4011a4a27017e0d78\"},\"original/prepare.py\":{\"bytes\":10889,\"sha256\":\"8d8dabce6b4442d10426528adda43b603c03572e8b5fe1874bd0c10dda558e0d\"},\"pip_transport.py\":{\"bytes\":12235,\"sha256\":\"a511568e7cd7311d80e2333cc88dc8a438e6a20c788650e90b28e681a460f32b\"},\"prepare.py\":{\"bytes\":11734,\"sha256\":\"91877d6a3fe1bc435f6b1ba0356ce057c863270aa6c14d285799f061034a3145\"},\"provenance_check.py\":{\"bytes\":4263,\"sha256\":\"680578adb03ae32af10c14601273102290597e228475830c8cf301b4ae13a9cf\"},\"source-edits.json\":{\"bytes\":42561,\"sha256\":\"bd2f631ef30d9a0044162c30e8581632d02ab83df1a64b798187546d8c791f34\"},\"source_derivation.py\":{\"bytes\":4640,\"sha256\":\"2ff65b9248e98ca7e117d87b6d0b0c414ab0c5117a22b2d2bb8897e150078428\"},\"v3-changes.json\":{\"bytes\":119412,\"sha256\":\"0a3c3dab5d0ac86062bd01a6b7d7f8f6e6bf49103f4f94cb1811127f5746db92\"},\"v3_inverse.py\":{\"bytes\":4316,\"sha256\":\"1b01974ae85a2179a0e5d72e8181ec12acc790a947719c6003096d075abaeb96\"}}")
CHANGES=json.loads("{\"cache_provenance.py\":[{\"before\":\"need(captured==inverse and report[\\\"profile\\\"]==startup[\\\"profile\\\"]==final[\\\"profile\\\"]==b.PROFILE,\",\"after\":\"need((output/\\\"complete-v3-source-inverse.json\\\").read_bytes()==(json.dumps(inverse,sort_keys=True,indent=2)+\\\"\\\\n\\\").encode()\\n         and report[\\\"profile\\\"]==startup[\\\"profile\\\"]==final[\\\"profile\\\"]==b.PROFILE,\",\"count\":1}],\"prepare.py\":[{\"before\":\"NEW=Path(\\\"/tmp/HeptaTorch-common2778-desktop-oracle-v4\\\")\",\"after\":\"NEW=Path(\\\"/tmp/HeptaTorch-common2778-desktop-oracle-v5\\\")\",\"count\":1},{\"before\":\"\\\"v3_inverse.py\\\",\\\"v3-changes.json\\\",\\\"original/cache_admission.py\\\"\",\"after\":\"\\\"v3_inverse.py\\\",\\\"v3-changes.json\\\",\\\"v4_inverse.py\\\",\\\"original/cache_admission.py\\\"\",\"count\":2},{\"before\":\"heptatorch.reference2778.desktop-cache-source-restoration.v4\",\"after\":\"heptatorch.reference2778.desktop-cache-source-restoration.v5\",\"count\":1},{\"before\":\"complete-cache-v4-source-derivation.json\",\"after\":\"complete-cache-v5-source-derivation.json\",\"count\":1},{\"before\":\"complete_cache_v4_source_derivation=all_sources\",\"after\":\"complete_cache_v5_source_derivation=all_sources\",\"count\":1}],\"source_derivation.py\":[{\"before\":\"\\\"original/cache_admission.py\\\",\\\"original/pip_transport.py\\\",\\\"original/prepare.py\\\",\\\"original/check.py\\\",\\\"v3_inverse.py\\\",\\\"v3-changes.json\\\")\",\"after\":\"\\\"original/cache_admission.py\\\",\\\"original/pip_transport.py\\\",\\\"original/prepare.py\\\",\\\"original/check.py\\\",\\\"v3_inverse.py\\\",\\\"v3-changes.json\\\",\\\"v4_inverse.py\\\")\",\"count\":1},{\"before\":\"def source_paths(root):return [root/name for name in FILES]\",\"after\":\"def source_paths(root):\\n    former=load(root/\\\"v4_inverse.py\\\",\\\"complete_v4_source_paths\\\")\\n    return [root/name for name in FILES]+former.source_paths()\",\"count\":1},{\"before\":\"    previous_proof=previous.verify(root)\\n\",\"after\":\"    previous_proof=previous.verify(root)\\n    previous_v4=load(root/\\\"v4_inverse.py\\\",\\\"whole_previous_cache_v4_representation_inverse\\\")\\n    previous_v4_proof=previous_v4.verify(root)\\n\",\"count\":1},{\"before\":\"whole_previous_v3_inverse=previous_proof,complete_source_derivations=proof\",\"after\":\"whole_previous_v3_inverse=previous_proof,whole_previous_v4_inverse=previous_v4_proof,complete_source_derivations=proof\",\"count\":1}]}")
SOURCE_PROOF=(80730,"361c19d5a16ad99be7a9ff59a21f615f30043a25c3d20024c0dfabbb574e02ea")
V3_CHANGED={"cache_admission.py","cache_provenance.py","pip_transport.py","prepare.py","check.py","provenance_check.py","source_derivation.py","source-edits.json"}
METADATA={"source-edits.json","v3-changes.json"}
def need(ok,message):
    if not ok:raise ValueError(message)
def source_paths():return [PREVIOUS/name for name in PINS]+[PREVIOUS/"source-check/report.json"]
def pin(path):
    raw=path.read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def verify(root):
    before={str(p):pin(p) for p in source_paths()}
    for name,expected in PINS.items():need(before[str(PREVIOUS/name)]==expected,"complete actual former v4 producer "+name)
    need(tuple(before[str(PREVIOUS/"source-check/report.json")][k] for k in ("bytes","sha256"))==SOURCE_PROOF,
         "complete actual v4 source fixture, not an installation PASS")
    result={}
    for name in PINS:
        old=(PREVIOUS/name).read_bytes();current=(root/name).read_bytes()
        if name in CHANGES:
            text=old.decode()
            for row in CHANGES[name]:
                need(text.count(row["before"])==row["count"] and row["after"] not in text,"exact declared v4 successor change")
                text=text.replace(row["before"],row["after"])
            need(text.encode()==current,"whole source matches exact former v4 derivation "+name)
            for row in reversed(CHANGES[name]):
                need(text.count(row["after"])==row["count"],"exact full v4 inverse count")
                text=text.replace(row["after"],row["before"])
            need(text.encode()==old,"entire previous v4 bytes recovered "+name)
        elif name not in METADATA:need(current==old,"all remaining v4 executable sources unchanged "+name)
        result[name]=dict(original=PINS[name],current=pin(root/name),changed=name in CHANGES or name in METADATA,
                          whole_previous_inverse=name not in METADATA)
    expected2={name:[[(root/"original"/name).read_text(),(root/name).read_text()]]
               for name in ("pip_transport.py","check.py","prepare.py")}
    expected3={name:[[(Path("/tmp/HeptaTorch-common2778-desktop-pip-cache-source-v3")/name).read_text(),(root/name).read_text()]]
               for name in V3_CHANGED}
    for name,expected in (("source-edits.json",expected2),("v3-changes.json",expected3)):
        need((root/name).read_bytes()==(json.dumps(expected,sort_keys=True,indent=2)+"\n").encode(),
             "complete regenerated whole-original inverse metadata "+name)
    need({str(p):pin(p) for p in source_paths()}==before,"all original failed v4 producer bytes unchanged")
    return dict(status="PASS_WHOLE_V4_SOURCE_INVERSE_WITH_EXACT_ORIGINAL_JSON_BYTE_COMPARISON",
        changes=CHANGES,all_original_producer_files=result,original_source_fixture=SOURCE_PROOF,
        same_original_W4_transport=True,new_installation_prefix="/tmp/HeptaTorch-common2778-desktop-oracle-v5",
        cache_provenance_only_change="Python object tuple/list equality replaced by complete original serialization byte equality",
        original_HTTP_whole_SHA_CRC_pip_and_eleven_provenance_predicates_unchanged=True,
        original_installation_deadlines_and_resource_thresholds_unchanged=True,
        original_preparation_v4_failure_preserved=True,installation_or_numerical_qualification=False)
