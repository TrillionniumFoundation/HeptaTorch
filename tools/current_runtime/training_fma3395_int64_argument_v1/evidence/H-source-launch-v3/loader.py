import hashlib,io,json,sys,urllib.request
rows=json.loads("[{\"name\":\"bootstrap.py\",\"url\":\"https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/81e09c0b0c5b953e76f24a32c26688a63c3bb04e/tools/current_runtime/training_fma3395_int64_argument_v1/evidence/H-source-request-v3/bootstrap.py\",\"bytes\":4106,\"sha256\":\"7b015bc6cba9dee17c37e4bd7a16349d2a6cef456b5ab0e703af1bf30454d70b\"},{\"name\":\"source-payload.json\",\"url\":\"https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/81e09c0b0c5b953e76f24a32c26688a63c3bb04e/tools/current_runtime/training_fma3395_int64_argument_v1/evidence/H-source-request-v3/source-payload.json\",\"bytes\":186315,\"sha256\":\"b4693049e483ffa64fa9e6c2c2d35b9c59fecac9b0d3b630024cb67bfc1e0e63\"}]")
blobs={}
for row in rows:
 with urllib.request.urlopen(row["url"],timeout=90) as response:raw=response.read(row["bytes"]+1)
 assert len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"],"whole immutable source transfer"
 blobs[row["name"]]=raw
sys.stdin=io.StringIO(blobs["source-payload.json"].decode("utf-8"))
exec(compile(blobs["bootstrap.py"],"<complete-frozen-source-v3-bootstrap>","exec",dont_inherit=True,optimize=0),globals())
