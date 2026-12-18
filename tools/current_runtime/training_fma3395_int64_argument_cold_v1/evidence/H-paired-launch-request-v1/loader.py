import hashlib,io,json,sys,urllib.request
rows=json.loads("[{\"name\":\"outer-bootstrap.py\",\"path\":\"tools/current_runtime/training_fma3395_int64_argument_cold_v1/outer-bootstrap.py\",\"bytes\":4083,\"sha256\":\"7930a03d96a4afdb4cddc77d8814b85cc2a9ec37bcb13b50de29df86ea1213bb\",\"url\":\"https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/39f8033a78a631fada467ee79a9be75e014352d7/tools/current_runtime/training_fma3395_int64_argument_cold_v1/outer-bootstrap.py\"},{\"name\":\"source-payload.json\",\"path\":\"tools/current_runtime/training_fma3395_int64_argument_cold_v1/evidence/H-paired-request-v1/source-payload.json\",\"bytes\":86505,\"sha256\":\"4e0cb5c3a567749dc22a05d88e7cc26e0775d6fe357a544326a222744ccc4666\",\"url\":\"https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/39f8033a78a631fada467ee79a9be75e014352d7/tools/current_runtime/training_fma3395_int64_argument_cold_v1/evidence/H-paired-request-v1/source-payload.json\"}]")
data={}
for row in rows:
 with urllib.request.urlopen(urllib.request.Request(row["url"],headers={"User-Agent":"HeptaTorch-complete-I64-cold"}),timeout=120) as response:
  assert response.status==200
  raw=response.read(row["bytes"]+1);assert response.read(1)==b""
 assert len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"]
 data[row["name"]]=raw
sys.stdin=io.StringIO(data["source-payload.json"].decode("utf-8"))
exec(compile(data["outer-bootstrap.py"],rows[0]["url"],"exec",dont_inherit=True,optimize=0),{"__name__":"__main__","__file__":rows[0]["url"]})
