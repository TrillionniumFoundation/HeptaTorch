"""Complete physical former-v3 source inverse; it grants no W3 transport success."""
import ast,hashlib,json
from pathlib import Path
PREVIOUS=Path("/tmp/HeptaTorch-common2778-desktop-pip-cache-source-v3")
PINS=json.loads("{\"cache_admission.py\":{\"bytes\":3673,\"sha256\":\"e0a4094dc3a718991685f51cd567ae94b134f3bf9b53d748a4cefb09737fe9d0\"},\"cache_provenance.py\":{\"bytes\":10223,\"sha256\":\"318be5aa94b38db9f30e477b48ae8ebfaac4df5ceb2e4d7a0a8888862f2ba7e0\"},\"check.py\":{\"bytes\":5768,\"sha256\":\"f7cf3bcd1cb521fd6ce17413ff499cf441bd6ff7675a5cbe5c32e8d684061308\"},\"original-pip-download.py\":{\"bytes\":6086,\"sha256\":\"8b44e7e79083e43ed7604158dd3c6261a09fd0e69a4d0e9249c3600ac49e575e\"},\"original/cache_admission.py\":{\"bytes\":6497,\"sha256\":\"d99f24cd180ac956e1e7073823e721a47c56a8687d4a8081d25841cd72edbddb\"},\"original/check.py\":{\"bytes\":5169,\"sha256\":\"f891be22386caa2ec56909a2bc1a24f9bfd879a9c86146cd3cbf489f85666811\"},\"original/pip_transport.py\":{\"bytes\":11777,\"sha256\":\"0ac5c961616e0e8e67fda9cacb8b1cb93babb30e6db168b4011a4a27017e0d78\"},\"original/prepare.py\":{\"bytes\":10889,\"sha256\":\"8d8dabce6b4442d10426528adda43b603c03572e8b5fe1874bd0c10dda558e0d\"},\"pip_transport.py\":{\"bytes\":12218,\"sha256\":\"939c7b87f663d499d63fb21f9aade3da670d0d9f3a1fd8439227713965b5d661\"},\"prepare.py\":{\"bytes\":11656,\"sha256\":\"59dd9f913fbf5b219998452a1a5767a5446bc3ec388474551d1cd67f74e5ef2c\"},\"provenance_check.py\":{\"bytes\":4255,\"sha256\":\"a6531ee07b9946a41de70d0538918a7d258cbd30f41790678b25f06a03edd8bd\"},\"source-edits.json\":{\"bytes\":4716,\"sha256\":\"e65236cbcab2804c377d74413f17e983a3aa3f0f62371717aa85967ed1c43f66\"},\"source_derivation.py\":{\"bytes\":4446,\"sha256\":\"a78c36504ea3886ff5677843e64c6a41c6d18127ebd113b2d2a6a16e4916d71b\"}}")
SOURCE_PROOF=(29410,"3b52af1c2537de46c6065ce51557f7f971422e3aeb8f9ecbe79ff7b16e86508d")
CHANGED={"cache_admission.py","cache_provenance.py","pip_transport.py","prepare.py","check.py","provenance_check.py","source_derivation.py","source-edits.json"}
def need(ok,message):
    if not ok:raise ValueError(message)
def source_paths():return [PREVIOUS/name for name in PINS]+[PREVIOUS/"source-check/report.json"]
def verify(root):
    report_raw=(PREVIOUS/"source-check/report.json").read_bytes()
    need((len(report_raw),hashlib.sha256(report_raw).hexdigest())==SOURCE_PROOF,"whole actual original H v3 offline proof retained")
    report=json.loads(report_raw)
    need(report["actual_range_cache_qualification"] is False and report["HTTP_requests"]==0
         and report["pip_installations"]==0,"original v3 fixture never admitted the failed W3 transport")
    changes=json.loads((root/"v3-changes.json").read_bytes())
    need(set(changes)==CHANGED,"entire exact v3 to v4 source change census")
    result={}
    for name,pin in PINS.items():
        raw=(PREVIOUS/name).read_bytes()
        need((len(raw),hashlib.sha256(raw).hexdigest())==(pin["bytes"],pin["sha256"]),"entire actual frozen v3 source "+name)
        current=(root/name).read_bytes()
        if name in CHANGED:
            text=raw.decode()
            for before,after in changes[name]:
                need(text.count(before)==1 and after not in text,"one complete previous-v3 forward delta")
                text=text.replace(before,after)
            need(text.encode()==current,"whole current source equals complete v3 derivation "+name)
            for before,after in reversed(changes[name]):
                need(text.count(after)==1,"one whole previous-v3 inverse");text=text.replace(after,before)
            need(text.encode()==raw,"entire original v3 byte sequence recovered "+name)
        else:need(current==raw,"every unchanged original v3 producer remains byte-identical")
        result[name]=dict(original=pin,current_bytes=len(current),current_sha256=hashlib.sha256(current).hexdigest(),
                          entire_previous_inverse=True,changed=name in CHANGED)
    delta=(root/"v3-changes.json").read_bytes()
    return dict(status="PASS_COMPLETE_ACTUAL_V3_CACHE_PIPELINE_BYTE_INVERSE",
        all_files=result,full_changes=dict(bytes=len(delta),sha256=hashlib.sha256(delta).hexdigest()),
        actual_original_source_fixture=SOURCE_PROOF,
        W3_complete_transport_pass_claimed=False,new_installation_claimed=False)
