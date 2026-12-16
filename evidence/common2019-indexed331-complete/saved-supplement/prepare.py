import ast,hashlib,json,os,stat,sys
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-saved-domain-supplements-v2");root.mkdir(exist_ok=False);os.umask(0o077)
p=json.load(sys.stdin);old=Path("/home/qian-qi/heptatorch-1b03-saved-domain-supplements-v1/reader.py").read_bytes()
assert hashlib.sha256(old).hexdigest()==p["derivation"]["original_reader_sha256"]
new=p["reader"].encode();inverse=new
for edit in reversed(p["derivation"]["edits"]):
 a,b=edit["before"].encode(),edit["after"].encode();assert inverse.count(b)==1;inverse=inverse.replace(b,a,1)
assert inverse==old
a=ast.parse(old);b=ast.parse(new)
def calls(tree):
 return [ast.dump(n,include_attributes=False)for n in ast.walk(tree)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="need"]
assert calls(a)==calls(b)
compile(new,str(root/"reader.py"),"exec",dont_inherit=True,optimize=0)
helper=Path("/home/qian-qi/heptatorch-1b03-saved-domain-supplements-v1/offsets.py").read_bytes()
assert hashlib.sha256(helper).hexdigest()==p["derivation"]["original_helper_sha256"]
(root/"reader.py").write_bytes(new);(root/"offsets.py").write_bytes(helper)
(root/"derivation.json").write_text(json.dumps(p["derivation"],sort_keys=True,indent=2)+"\n")
(root/"prepare.py").write_text(sys.argv[1])
report=dict(status="PASS_SOURCE_ONLY_COMPLETE_ORIGINAL_SAVED_READER_GROUP_ADAPTER",
 reader=dict(bytes=len(new),sha256=hashlib.sha256(new).hexdigest()),
 helper=dict(bytes=len(helper),sha256=hashlib.sha256(helper).hexdigest()),
 whole_original_reader_inverse_exact=True,all_need_AST_unchanged=True,native_executed=False,Torch_executed=False,runtime_qualified=False)
(root/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps(report,sort_keys=True))
