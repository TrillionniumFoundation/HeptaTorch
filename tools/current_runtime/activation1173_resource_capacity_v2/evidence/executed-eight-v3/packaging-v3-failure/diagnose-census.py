#!/usr/bin/env python3
import hashlib,json,tarfile
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
OLD=B/"publication-activation1173-capacity-eight-executed-v3"
O=B/"capacity8-executed-package-census-diagnosis-v1"
assert not O.exists();O.mkdir()
with tarfile.open(OLD/"complete.cas.tar.xz","r:xz") as t:raw=t.extractfile("complete-members.json").read()
catalog=json.loads(raw);rows=[]
for root,old in catalog["complete_directory_censuses"].items():
 current=sorted(str(p.relative_to(root)) for p in Path(root).rglob("*") if p.is_file())
 rows.append(dict(root=root,old_count=len(old),current_count=len(current),original_order_equal=old==current,complete_sorted_names_equal=sorted(old)==current,old_has_duplicates=len(old)!=len(set(old)),added=sorted(set(current)-set(old)),removed=sorted(set(old)-set(current)),first_order_differences=[dict(index=i,original=a,current=b) for i,(a,b) in enumerate(zip(old,current)) if a!=b][:20]))
assert all(r["complete_sorted_names_equal"] and not r["old_has_duplicates"] and not r["added"] and not r["removed"] for r in rows)
report=dict(status="PASS_CENSUS_FAILURE_IS_ONLY_PATH_VS_STRING_SORT_ORDER",archive_sha256=hashlib.sha256((OLD/"complete.cas.tar.xz").read_bytes()).hexdigest(),catalog_sha256=hashlib.sha256(raw).hexdigest(),all_file_names_still_exact=True,rows=rows,no_native_or_Torch_execution=True)
(O/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True),flush=True)
