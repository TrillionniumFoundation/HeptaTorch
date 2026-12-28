import json,os,resource,signal
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
p=Path("/home/qian-qi/HeptaTorch-work/r47-f32-view-owned-graph-precision-v1/source-c6d8-transport-v1")
assert p.is_absolute() and not any(x.is_symlink() for x in (p,*p.parents))
p.mkdir(parents=False,exist_ok=False)
print(json.dumps({'created':str(p),'uid':os.getuid(),'scope':'create_only_source_transport_directory'}),flush=True)
