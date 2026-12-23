import pathlib,json,sys,hashlib,stat,os
A=json.load(sys.stdin);P=pathlib.Path(A["package"]);T=pathlib.Path(A["target"]);assert P.is_absolute()and T.is_absolute()and not P.exists()and not T.exists()
P.mkdir(parents=True);T.mkdir()
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def phy(p):return {k:str(getattr(p.lstat(),k))for k in F}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def put(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert p.read_bytes()==b
bindings={}
for name,c in A["controllers"].items():
 old=c["before"];new=old
 for x,y in c["changes"]:assert new.count(x)==1;new=new.replace(x,y,1)
 assert new==c["after"]
 inverse=new
 for x,y in reversed(c["changes"]):assert inverse.count(y)==1;inverse=inverse.replace(y,x,1)
 assert inverse==old
 put(P/"basis"/name,old.encode());put(P/name,new.encode())
 bindings[name]={"before":pin(old.encode()),"after":pin(new.encode()),"changes":c["changes"],"complete_source_inverse":True,"only_product_pin_literals_changed":True}
products=[]
for item in A["products"]:
 p=pathlib.Path(item["source"]);before=phy(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 b=p.read_bytes();assert pin(b)=={"bytes":item["bytes"],"sha256":item["sha256"]}and stat.S_IMODE(s.st_mode)==item["mode"]and phy(p)==before
 q=T/item["target_relative"];put(q,b,item["mode"]);assert phy(p)==before
 products.append({**item,"source_physical9":before,"target":str(q),"target_physical9":phy(q)})
put(P/"prepare.py",A["prepare_source"].encode())
report={"schema":"heptatorch.v6.original1175-protocol19.product-only-binding.v1","basis_commit":A["basis_commit"],"source_commit":A["source_commit"],"controllers":bindings,"products":products,"original_test_and_reference_bodies_unchanged":True,"default_promoted":False}
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();put(P/"BINDINGS.json",raw)
print(json.dumps({"status":"PASS_PRODUCT_ONLY_BINDINGS","package":str(P),"target":str(T),"controllers":bindings,"binding":pin(raw)},sort_keys=True))
