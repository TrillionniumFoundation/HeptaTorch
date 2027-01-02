import ast,hashlib,json
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175/source")
old=(B/"disp8-ci53235896912-original-v1/VERIFY_COMPLETE_ARTIFACT.py").read_bytes()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
assert pin(old)=={"bytes":4005,"sha256":"0dd85b47f3a03b6858c46564ef00bc102f34e207faefcbf7c4825ef10fa804e34","git_blob_sha":"eb90a5e9a2f2ee5aef74f16aba993eb50b8f8b02"}
edits=[]
for a,z in [("53235896912","53240657605"),("18441150107","18442765899"),("127738468","127775549"),("c7e42776790ce8b244fb133eb073ab37c25b18bd13dee50e18bbfc17456ce7a6","783914a00919c71404840b74f7923218b52a50a8c2d4b1811d33f0fd961379f1"),("987","988"),("421591922","421874663"),("77df86e873204fe73f5d34f0abe52e79dae63c5f","7f73f94e8989ed081ece885e02e396116608bbe8"),('actual_workflow_status="FAILURE"','actual_workflow_status="SUCCESS"')]:
 if not edits:new=old.decode()
 assert new.count(a)>0 and z not in new
 n=new.count(a);new=new.replace(a,z);edits.append({"before":a,"after":z,"count":n})
inv=new
for r in reversed(edits):
 assert inv.count(r["after"])==r["count"];inv=inv.replace(r["after"],r["before"])
assert inv==old.decode();ast.parse(new);compile(new,"new-reader","exec")
out=B/"disp8-ci53240657605-original-v1"
def save(n,b):
 with(out/n).open("xb")as f:assert f.write(b)==len(b)
 assert(out/n).read_bytes()==b
save("VERIFY_COMPLETE_ARTIFACT.py",new.encode())
save("COMPLETE_ZIP_READER_RELATION.json",(json.dumps({"schema":"heptatorch.original-ci53240657605.zip-reader-whole-inverse.v1","before":{"text":old.decode(),**pin(old)},"after":{"text":new,**pin(new.encode())},"edits":edits,"entire_inverse_equal":True,"all_original_zip_crc_sha_git_deflate_eof_mode_algorithms_preserved":True,"original60CPU90wall512MiB_unchanged":True},sort_keys=True,indent=2)+"\n").encode())
print(json.dumps({"after":pin(new.encode()),"edits":edits},sort_keys=True))
