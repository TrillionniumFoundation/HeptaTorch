#!/usr/bin/env python3
"""Restore complete original Int64 reports with unchanged lossless reader primitives; no numerical execution."""
import argparse,ast,base64,decimal,hashlib,json,stat,sys,textwrap,zlib
from pathlib import Path
BOUND={}
EMPTY=hashlib.sha256(b"").hexdigest()
def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def stable(path):
    path = Path(path)
    a = path.lstat()
    need(path.is_absolute() and path.resolve() == path and not path.is_symlink()
         and stat.S_ISREG(a.st_mode) and a.st_nlink == 1, "ordinary complete input " + str(path))
    raw = path.read_bytes()
    b = path.lstat()
    need(len(raw) == a.st_size and all(getattr(a, k) == getattr(b, k) for k in
         ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable whole read " + str(path))
    return raw

def bind(path, wanted=None):
    path = Path(path).absolute()
    raw = stable(path)
    got = pin(raw)
    need(wanted is None or got == wanted, "complete fixed bytes " + str(path))
    need(str(path) not in BOUND or BOUND[str(path)] == got, "input identity changed " + str(path))
    BOUND[str(path)] = got
    return raw

def reject_constant(value):
    raise ValueError("non-finite JSON token " + value)

def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON object member " + key)
        result[key] = value
    return result

def parse(raw, exact_numbers=False):
    return json.loads(raw, parse_int=int,
                      parse_float=decimal.Decimal if exact_numbers else float,
                      parse_constant=reject_constant, object_pairs_hook=unique_pairs)

def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as output:
        output.write(raw)
    need(stable(path) == raw, "complete output readback " + str(path))

def save_json(path, value):
    save(path, (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())

def process_ok(receipt, label):
    need(receipt.get("started") is True and receipt.get("exit_code") == 0
         and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True
         and receipt.get("stderr_bytes") == 0 and receipt.get("stderr_sha256") == EMPTY,
         "complete original successful process " + label)
    need(not any(receipt.get(k) for k in ("timed_out", "forced_cleanup", "execution_error",
         "resource_violation", "cleanup_errors", "terminated_process_groups",
         "running_descendants_after_cleanup")), "original process limits and cleanup " + label)

def stream_ok(raw, receipt, stream, label):
    need(pin(raw) == dict(bytes=receipt[stream + "_bytes"], sha256=receipt[stream + "_sha256"]),
         "entire original process " + stream + " " + label)

def unwrap_response(raw):
    response = parse(raw)
    need(not response.get("isError"), "successful original tool response")
    if isinstance(response.get("structuredContent"), dict):
        return response["structuredContent"]
    values = [x["text"] for x in response["content"] if x["type"] == "text"]
    need(len(values) == 1, "one complete original response payload")
    return parse(values[0])

def function(raw, name):
    source = raw.decode()
    nodes = [node for node in ast.parse(source).body
             if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(nodes) == 1, "one complete original function " + name)
    return ast.get_source_segment(source, nodes[0]).encode()

def big_integer_count(value):
    count = 0
    pending = [value]
    while pending:
        current = pending.pop()
        if type(current) is int:
            count += abs(current) > (1 << 53)
        elif isinstance(current, dict):
            pending.extend(current.values())
        elif isinstance(current, list):
            pending.extend(current)
    return count


def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated lossless restoration")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--config",type=Path,required=True);p.add_argument("--config-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 raw=bind(a.config);need(pin(raw)["sha256"]==a.config_sha256,"whole frozen configuration");C=parse(raw);bind(Path(__file__).resolve(),C["reader"])
 root=Path(C["input_root"]);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);original={}
 for name,row in C["files"].items():
  envelope=bind(root/(name+".json"),row["envelope"]);value=parse(envelope)
  need(set(value)=={"text"} and isinstance(value["text"],str),"one whole UTF8 transport")
  data=value["text"].encode();need(pin(data)==row["raw"],"every original input byte")
  original[name]=data;save(out/"inputs"/name,data)
 basis=original["basis-binary96-reader.py"]
 for name in ("need","pin","stable","bind","reject_constant","unique_pairs","parse","save","save_json","process_ok","stream_ok","unwrap_response","function","big_integer_count"):
  need(function(bind(Path(__file__).resolve()),name)==function(basis,name),"entire original lossless helper unchanged "+name)
 index=parse(original["complete-transport-index.json"]);need(len(index["entries"])==33 and len(index["definitions"])==4,"all33 original transport parts")
 restored={};transport=[]
 for i,d in enumerate(index["definitions"]):
  entries=sorted((x for x in index["entries"] if x["name"].startswith("chunks/%d/"%i)),key=lambda x:x["name"])
  offset=0;parts=[]
  for e in entries:
   b=original[e["name"]];need(pin(b)=={k:e[k] for k in ("bytes","sha256")},"original chunk envelope")
   q=parse(b);part=base64.b64decode(q["data_base64"],validate=True)
   need(q["offset"]==offset and q["path"]==d["path"] and q["version"]==d["version"] and q["size"]==d["gzip"]["bytes"] and q["next_offset"]==offset+len(part) and len(part)==min(65536,d["gzip"]["bytes"]-offset) and hashlib.sha256(part).hexdigest()==q["chunk_sha256"] and q["eof"] is (q["next_offset"]==q["size"]),"complete ordered immutable chunk")
   offset=q["next_offset"];parts.append(part)
  compressed=b"".join(parts);need(offset==d["next"]==d["gzip"]["bytes"] and pin(compressed)==d["gzip"],"whole original compressed bytes")
  z=zlib.decompressobj(31);b=z.decompress(compressed,d["raw"]["bytes"]+1)
  need(z.eof and not z.unused_data and not z.unconsumed_tail and z.flush()==b"" and pin(b)==d["raw"],"complete CRC EOF and exact original report")
  restored[d["name"]]=b;save(out/"restored"/d["name"],b);transport.append(dict(name=d["name"],raw=pin(b),gzip=pin(compressed),chunks=len(entries)))
 cm=parse(original["custody/portable-manifest.json"]);parts=[]
 for row in cm["parts"]:
  b=original["custody/"+row["path"]];need(pin(b)=={k:row[k] for k in ("bytes","sha256")},"whole original custody part envelope")
  part=base64.b64decode(b.strip(),validate=True);need(pin(part)=={k:row["raw"][k] for k in ("bytes","sha256")},"whole original custody compressed part");parts.append(part)
 compressed=b"".join(parts);need(pin(compressed)=={k:cm["gzip"][k] for k in ("bytes","sha256")},"whole original custody gzip")
 z=zlib.decompressobj(31);custody=z.decompress(compressed,12636110)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and z.flush()==b"" and pin(custody)==dict(bytes=12636109,sha256="0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92"),"complete original17467 custody bytes")
 save(out/"restored/complete-private-custody.json",custody)
 bundle=parse(restored["complete-source-case-reports-and-streams.json"])
 values=bundle if isinstance(bundle,dict) else {"root":bundle}
 structure={k:dict(type=type(v).__name__,length=len(v) if hasattr(v,"__len__") else None) for k,v in values.items()}
 samples={}
 for k,v in values.items():
  if isinstance(v,list) and v:samples[k]=dict(first_type=type(v[0]).__name__,first_keys=list(v[0]) if isinstance(v[0],dict) else None)
  if isinstance(v,dict) and v:
   name=next(iter(v));first=v[name];samples[k]=dict(first_name=name,first_type=type(first).__name__,first_keys=list(first) if isinstance(first,dict) else None)
 for path,want in BOUND.items():need(pin(stable(path))==want,"all complete immutable inputs reread")
 result=dict(status="PASS_ALL33_ORIGINAL_CHUNKS_FOUR_COMPLETE_REPORTS_AND_WHOLE_CUSTODY",transports=transport,custody=pin(custody),inputs=BOUND,bundle_structure=structure,bundle_samples=samples,native_executed=False,Torch_executed=False)
 save_json(out/"restoration-report.json",result);print(json.dumps({k:result[k] for k in ("status","bundle_structure","bundle_samples")}),flush=True)
if __name__=="__main__":main()
