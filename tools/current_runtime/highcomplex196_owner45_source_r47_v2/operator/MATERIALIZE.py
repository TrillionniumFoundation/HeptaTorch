import ast,hashlib,json,os,pathlib,sys,time
P=pathlib.Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
raw=P(sys.argv[1]).read_bytes()
need(pin(raw)=={"bytes":73956,"sha256":"f1e3fef139f161cd1c09c79541dcf58301333b37e8135e3a845736f147bc5e7b"},"complete frozen operator transport")
q=json.loads(raw);root=P(q["output_root"]);root.mkdir(parents=True,exist_ok=False)
rows={}
for name,row in q["files"].items():
 p=P(name);need(not p.is_absolute()and ".."not in p.parts and str(p)==name,"ordinary relative member")
 b=row["whole_utf8"].encode();need(pin(b)=={k:row[k]for k in("bytes","sha256")},"whole original operator bytes")
 path=root/p;path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==b,"whole readback")
 if name.endswith(".py"):ast.parse(b,name);compile(b,name,"exec")
 rows[name]=pin(b)
R=dict(schema="r47.owner45.operator-control-materialization.v1",status="PASS_EXACT_OPERATOR_CONTROLS_AST_ONLY",host="desktop",root=str(root),files=rows,transport=pin(raw),SOURCE_executed=False,model_executed=False,native_executed=False)
out=P(sys.argv[2])
with out.open("xb")as f:f.write((json.dumps(R,sort_keys=True,indent=2)+"\n").encode());f.flush();os.fsync(f.fileno())
print(json.dumps(dict(status=R["status"],report=dict(path=str(out),**pin(out.read_bytes()))),sort_keys=True),flush=True)
