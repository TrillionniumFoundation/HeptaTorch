import base64,gzip,hashlib,json,os,sys
from pathlib import Path
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
encoded=sys.stdin.read()
need(pin(encoded.encode())=={"bytes":718440,"sha256":"fc2a5a3bc6ac9d1c0cca1a8faa95aa3c854a6b4b715133a5f8e7d4f7e891d923"},"whole immutable encoded request")
compressed=base64.b64decode(encoded,validate=True)
need(pin(compressed)=={"bytes":538830,"sha256":"fc3fed44d1fb1d00859ff7bbc2a9f7be3faea63cfbd7b7b29fa606b9efc76da6"},"whole immutable gzip request")
raw=gzip.decompress(compressed)
need(pin(raw)=={"bytes":3153500,"sha256":"7d808b717f124f6b3a0c3a778c9c14b3bc419687f80bde7661dfcc7282155f6f"},"whole immutable decompressed request")
packet=json.loads(raw);expected={"whole-controller-inverse.json":{"bytes":2406149,"sha256":"c9192be0adf94117793b279bd981f9d59db7865e397f1d4dda036884aaf85977"},"verify-and-run.py":{"bytes":2191,"sha256":"712476a20e9789349f1b5a782bdefbfee18af9815904804e49aa1f2eb8d13c7b"}}
need(set(packet)=={"files"} and set(packet["files"])==set(expected),"complete exact request member census")
for name,text in packet["files"].items():
 need(Path(name).name==name and pin(text.encode())==expected[name],"every complete request member")
 if name.endswith(".py"):compile(text,name,"exec",dont_inherit=True,optimize=0)
root=Path("/data/heptatorch-combined3397-retained96-source-request-r148-v1");root.mkdir(parents=True,exist_ok=False)
for name,text in packet["files"].items():
 path=root/name
 with path.open("xb") as stream:stream.write(text.encode())
 os.chmod(path,0o644);need(pin(path.read_bytes())==expected[name],"complete staged request readback")
path=root/"verify-and-run.py";code=path.read_bytes()
exec(compile(code,str(path),"exec",dont_inherit=True,optimize=0),dict(__name__="__main__",__file__=str(path)))
