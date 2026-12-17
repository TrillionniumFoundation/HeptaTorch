"""Whole original reference-stage specialized only by the explicit complete text inverse."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/f64_inplace_ad_saved_v1/reference_stage.py"
raw=ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest()!="e259ea4e78e6a6e934945d38c43d35e2fb0c9198b505f35cfa614d651fc694e7":raise ValueError("whole original reference-stage")
edits=json.loads("[[\"\\\"heptatorch.f64-saved-reference-resource.v1\\\"\",\"\\\"heptatorch.current3151-sgd-strided-reference-resource.v1\\\"\",1],[\"\\\"heptatorch.f64-saved-reference-capture.v1\\\"\",\"\\\"heptatorch.current3151-sgd-strided-reference-capture.v1\\\"\",1],[\"==[105,438,414,24]\",\"==[56,392,360,32]\",1],[\"status=\\\"PASS_FRESH105_REFERENCE_AND_COMPLETE_ORACLE_CUSTODY\\\",actual_reference=identity(group/\\\"reference/report.json\\\"),actual_cases=105,actual_events=438,actual_backwards=321,actual_errors=24,\",\"status=\\\"PASS_FRESH56_STRIDED_SGD_REFERENCE_AND_COMPLETE_ORACLE_CUSTODY\\\",actual_reference=identity(group/\\\"reference/report.json\\\"),actual_cases=56,actual_events=392,actual_backwards=168,actual_errors=32,\",1],[\" group=a.output.absolute();group.mkdir(parents=True,exist_ok=False);started=time.monotonic()\\n\",\" group=a.output.absolute();group.mkdir(parents=True,exist_ok=False);started=time.monotonic()\\n shared=Path(\\\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/build/strict-oracle.lock\\\")\\n current=ROOT/\\\"build/strict-oracle.lock\\\"\\n left=shared.lstat();right=current.lstat()\\n need(stat.S_ISREG(left.st_mode) and stat.S_ISREG(right.st_mode) and not shared.is_symlink() and not current.is_symlink() and (left.st_dev,left.st_ino)==(right.st_dev,right.st_ino),\\\"original collector must use the same existing mandatory shared D Oracle lock; never create a private substitute\\\")\\n\",1]]")
source=raw.decode()
for before,after,count in edits:
 if source.count(before)!=count or after in source:raise ValueError("reference-stage forward cardinality")
 source=source.replace(before,after)
inverse=source
for before,after,count in reversed(edits):
 if inverse.count(after)!=count:raise ValueError("reference-stage inverse cardinality")
 inverse=inverse.replace(after,before)
if inverse.encode()!=raw or ORIGINAL.read_bytes()!=raw:raise ValueError("entire original reference-stage inverse")
DERIVATION=dict(original_sha256=hashlib.sha256(raw).hexdigest(),effective_sha256=hashlib.sha256(source.encode()).hexdigest(),whole_original_source_inverse=True)
scope=dict(__name__="current3151_strided_reference_stage",__file__=str(Path(__file__).resolve()))
exec(compile(source,str(HERE/"effective-reference-stage.py"),"exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":main()
