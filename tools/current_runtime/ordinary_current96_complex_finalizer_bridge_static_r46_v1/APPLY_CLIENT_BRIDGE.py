"""Pure exact14 finalizer bridge; no execution, child, source or cold gate."""
import hashlib,json,pathlib,types
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
    if not v:raise ValueError(m)
def apply_client14(client,root):
    root=pathlib.Path(root)
    iv=json.loads((root/"static/COMPLETE14_FORWARD_INVERSE.json").read_bytes())
    need(set(client)==set(iv["before"]) and len(client)==14,"exact original14 members")
    def module(name,rel):
        m=types.ModuleType(name);m.__file__=str(root/rel)
        exec(compile((root/rel).read_bytes(),m.__file__,"exec"),m.__dict__);return m
    T=module("current96_finalizer_T","code/TRANSFORM.py")
    V=module("current96_finalizer_V","code/INDEPENDENT_VERIFIER.py")
    after=dict(client)
    for name,b in client.items():
        need(pin(b)=={k:iv["before"][name][k] for k in ("bytes","sha256")},"original client pin "+name)
        if name=="heptatorch/_tensor.py":
            a=T.transform(b);need(T.inverse(a)==b,"whole-client inverse");facts=V.verify(b,a);after[name]=a
        need(pin(after[name])=={k:iv["after"][name][k] for k in ("bytes","sha256")},"new client pin "+name)
    need([n for n in client if client[n]!=after[n]]==["heptatorch/_tensor.py"],"only original Tensor client changes")
    return after,dict(status="PASS_EXACT14_FINALIZER_CLIENT_BRIDGE_STATIC",before={n:pin(b) for n,b in client.items()},after={n:pin(b)for n,b in after.items()},facts=facts,source82_changed=False,compiler_executed=False,native_executed=False,Torch_executed=False)
