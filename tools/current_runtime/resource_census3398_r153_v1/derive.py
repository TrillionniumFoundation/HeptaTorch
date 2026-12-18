"""Refresh the complete resource source census from two frozen whole HIA sources.

This only changes source identity data. It grants no resource or numerical
qualification and does not execute a runtime, observer or reference.
"""
import argparse,base64,gzip,hashlib,json,re,sys,zlib
from pathlib import Path
SOURCE={"bytes":11133315,"sha256":"8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d"}
PARENT={"bytes":11127081,"sha256":"a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569"}
CANONICAL={"bytes":2664217,"sha256":"aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"}
ARCHIVE={"bytes":210208,"sha256":"79bca748e3d9f51b59bea23331d64bda6ae5c30d16efc8d37d66332672b3b990"}
ORIGINAL={"bytes":606483,"sha256":"c0f55643e372453e4952137a3e1e5ca724505295162c2714b5a709a6c4ae1645"}
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
CHANGED={"binary","f64binaryad_node_valid","f64binaryad_saved_check","f64binaryad_backward"}
ADDED={"f64subad_negate_seed"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def functions(raw,count):
 rows=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S));d={x[1].decode():x[0] for x in rows}
 need(len(d)==len(rows)==count and raw==HEADER+b"".join(d.values()),"every unique complete source byte")
 return d
def unpack(b,size):
 z=zlib.decompressobj(16+zlib.MAX_WBITS);raw=z.decompress(b,size+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail,"complete original single gzip EOF")
 return raw+z.flush()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--self-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked pure data derivation")
 inputs={}
 def read(path,want):
  raw=path.read_bytes();need(pin(raw)==want,"whole original input "+str(path));inputs[str(path)]=want;return raw
 own=Path(__file__).resolve();need(pin(own.read_bytes())["sha256"]==a.self_sha256,"whole frozen driver")
 root=Path("/dev/shm/heptatorch-audit-resource37-3398-r153-v1")
 oldgz=read(root/"repository/tools/current_runtime/original35_a38_dispatch_r151_v1/resource-audit-pins.json.gz",ARCHIVE)
 oldraw=unpack(oldgz,ORIGINAL["bytes"]);need(pin(oldraw)==ORIGINAL,"complete original census")
 original=json.loads(oldraw);need(encoded(original)==oldraw and set(original)=={"actual_functions","canonical_functions"},"original complete JSON encoding and schema")
 parent=read(root/"actual3397.hepta",PARENT);current=read(root/"actual3398.hepta",SOURCE)
 canonical=read(Path("/dev/shm/heptatorch-audit-dispatch3398-r153-v2/canonical800.hepta"),CANONICAL)
 old,new,base=functions(parent,3397),functions(current,3398),functions(canonical,800)
 need(original["actual_functions"]=={n:pin(b) for n,b in old.items()},"all3397 original actual-function pins")
 need(original["canonical_functions"]=={n:pin(b) for n,b in base.items()},"all800 exact canonical-function pins")
 changed={n for n in old if old[n]!=new.get(n)};added=set(new)-set(old)
 need(changed==CHANGED and added==ADDED and not set(old)-set(new),"only four changed bodies and one addition")
 shared=set(old)-changed;need(len(shared)==3393 and all(old[n]==new[n] for n in shared),"all3393 other complete bodies unchanged")
 effective={"actual_functions":{n:pin(b) for n,b in new.items()},"canonical_functions":original["canonical_functions"]}
 raw=encoded(effective);packed=gzip.compress(raw,compresslevel=9,mtime=0);need(unpack(packed,len(raw))==raw,"complete new archive round trip")
 edits={n:{"before":original["actual_functions"][n],"after":effective["actual_functions"][n]} for n in sorted(changed)}
 additions={n:effective["actual_functions"][n] for n in sorted(added)}
 restored=json.loads(raw)
 for name,row in edits.items():need(restored["actual_functions"][name]==row["after"],"entire inverse row");restored["actual_functions"][name]=row["before"]
 for name,row in additions.items():need(restored["actual_functions"].pop(name)==row,"entire inverse addition")
 need(encoded(restored)==oldraw,"every original census byte restored")
 forward=json.loads(oldraw)
 for name,row in edits.items():need(forward["actual_functions"][name]==row["before"],"whole forward row");forward["actual_functions"][name]=row["after"]
 forward["actual_functions"].update(additions);need(encoded(forward)==raw,"every new census byte reconstructed")
 marker=b'  "canonical_functions": '
 need(raw[raw.index(marker):]==oldraw[oldraw.index(marker):],"complete serialized canonical block unchanged")
 inverse=dict(schema="heptatorch.resource3398.complete-census-inverse.r153.v1",original=ORIGINAL,effective=pin(raw),
  original_archive=ARCHIVE,effective_archive=pin(packed),changed=edits,added=additions,unchanged_actual_functions=3393,
  unchanged_canonical_functions=800,whole_inverse_exact=True,whole_forward_exact=True,
  original_archive_retained_complete=True,original_archive_restores_exact_original_census=True,
  new_semantic_or_resource_qualification=False)
 for path,wanted in inputs.items():need(pin(Path(path).read_bytes())==wanted,"all original inputs reread unchanged")
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 files={}
 def save(name,b):
  q=out/name;q.write_bytes(b);need(q.read_bytes()==b,"complete output reread");files[name]=pin(b)
 save("resource-audit-pins.json",raw);save("resource-audit-pins.json.gz",packed);save("resource-audit-pins.json.gz.b64",base64.b64encode(packed)+b"\n")
 save("original-resource-audit-pins.json.gz.b64",base64.b64encode(oldgz)+b"\n")
 save("whole-census-inverse.json",encoded(inverse))
 report=dict(status="PASS_COMPLETE3398_SOURCE_CENSUS_AND_WHOLE_DATA_INVERSE",source=SOURCE,parent=PARENT,canonical=CANONICAL,
  actual_functions=3398,canonical_functions=800,changed_functions=sorted(changed),added_functions=sorted(added),
  unchanged_complete_actual_bodies=3393,complete_canonical_block_unchanged=True,whole_inverse_exact=True,whole_forward_exact=True,
  all_complete_source_inputs=inputs,all_inputs_reread_unchanged=True,driver=pin(own.read_bytes()),outputs=files,
  native_or_reference_or_observer_executed=False,new_resource_or_numeric_qualification=False)
 save("report.json",encoded(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()

