"""Restore whole fixed3405 source and its exact parent; extract source only."""
import argparse,base64,hashlib,json,re,stat,sys,zlib
from pathlib import Path

HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
def need(ok,why):
    if not ok: raise ValueError(why)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,want=None):
    p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary exact source input")
    raw=p.read_bytes();b=p.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")) and len(raw)==a.st_size,"complete source read identity")
    need(want is None or pin(raw)==want,"whole pinned source input "+str(path));return raw
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(raw)
    need(read(path)==raw,"whole pure output readback");return pin(raw)
def functions(raw):
    need(raw.startswith(HEADER),"exact original HIA header")
    out={};offset=len(HEADER)
    for match in re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S):
        name=match[1].decode()
        need(match.start()==offset and name not in out,"every complete contiguous unique function")
        out[name]=match[0];offset=match.end()
    need(offset==len(raw) and HEADER+b"".join(out.values())==raw,"every original byte accounted for")
    return out
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--config",type=Path,required=True);p.add_argument("--sha256",required=True);a=p.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__,"isolated pure source review preparation")
    config_raw=read(a.config);need(pin(config_raw)["sha256"]==a.sha256,"full frozen configuration")
    c=json.loads(config_raw);root=Path(c["root"]);output=Path(c["output"]);need(not output.exists(),"fresh pure source output")
    attempts=[]
    def audit(event,args):
        if event.startswith(("subprocess.","socket.")) or event in ("os.system","os.fork","os.exec","os.posix_spawn","os.posix_spawnp"):
            attempts.append(event);raise RuntimeError("source-only no execution/network")
        if event=="import" and args and str(args[0]).split(".")[0]=="torch":
            attempts.append("Torch");raise RuntimeError("no Torch")
    sys.addaudithook(audit)
    sources={name:read(root/name,want) for name,want in c["inputs"].items()}
    packet=json.loads(sources["inputs/package.json"]);inv=json.loads(sources["inputs/inverse.json"]);changes=json.loads(sources["inputs/changes.json"])
    for name,row in packet["files"].items():need(pin(row["text"].encode())==row["pin"],"whole source capsule file "+name)
    text=sources["inputs/candidate.hepta.gz.b64"];need(text.endswith(b"\n") and text.count(b"\n")==1,"complete canonical one-line base64")
    packed=base64.b64decode(text[:-1],validate=True);need(base64.b64encode(packed)+b"\n"==text,"entire base64 spelling")
    z=zlib.decompressobj(16+zlib.MAX_WBITS);raw=z.decompress(packed,11177345+1)
    need(z.eof and not z.unused_data and not z.unconsumed_tail,"one complete candidate gzip with CRC/EOF")
    raw+=z.flush();need(pin(raw)==packet["expected_candidate"]==inv["candidate"]==changes["candidate"],"whole original3405 source pin")
    all_functions=functions(raw);need(len(all_functions)==3405,"full3405 count")
    need(len(inv["parent_order"])==3400 and list(all_functions)==inv["parent_order"]+inv["appended"],"whole original order and five appended functions")
    need(set(inv["replacements"])==set(changes["changed"])=={"binary","f64binaryad_node_valid","f64binaryad_backward"},"exact three replaced functions")
    old=dict(all_functions)
    for name,row in inv["replacements"].items():
        before,after=row["original"].encode(),row["effective"].encode()
        need(pin(before)==row["original_pin"] and pin(after)==row["effective_pin"] and all_functions[name]==after,"whole replacement body "+name)
        old[name]=before
    for name in inv["appended"]:
        need(all_functions[name]==changes["added_bodies"][name].encode(),"entire exact added helper "+name)
        del old[name]
    parent=HEADER+b"".join(old[name] for name in inv["parent_order"])
    need(pin(parent)==inv["parent"]==changes["parent"]==packet["parent_archive"]["source"],"complete immediate parent byte inverse")
    forward=dict(old)
    for edit in changes["edits"]:
        before,after=edit["before"].encode(),edit["after"].encode();name=edit["name"]
        need(forward[name].count(before)==edit["count"]>0,"exact whole declared forward edit")
        forward[name]=forward[name].replace(before,after)
    for name in inv["appended"]:forward[name]=changes["added_bodies"][name].encode()
    need(HEADER+b"".join(forward.values())==raw,"complete source forward roundtrip")
    need(sum(all_functions[n]==old[n] for n in old)==3397,"every3397 untouched parent body")
    selected=list(inv["appended"])+list(inv["replacements"])+[
        "bindex","f64ad_geometry","f64inplacead_leaf_valid","f64divad_constant_leaf_valid",
        "gradient_shape_matches","typed_descriptor","f64binaryad_add_leaf","f64binaryad_computed_leaf",
        "tget","taddr","typed_store","f64_scalar_binary"]
    need(len(set(selected))==len(selected),"unique explicit source-review function set")
    output.mkdir(parents=True)
    source_pin=write(output/"aggregate.hepta",raw);parent_pin=write(output/"parent3400.hepta",parent)
    extracted={}
    for name in selected:
        need(name in all_functions,"required complete source function "+name)
        body=all_functions[name]
        extracted[name]=dict(**write(output/"functions"/(name+".hepta"),body),
            direct_calls=sorted(set(re.findall(r'\{"function":"([^"]+)"\}',body.decode()))))
    report=dict(status="PASS_WHOLE3405_SOURCE_INVERSE_AND_COMPLETE_READONLY_REVIEW_INPUTS",
        source=source_pin,parent=parent_pin,functions=3405,unchanged_parent_functions=3397,
        replaced=list(inv["replacements"]),added=inv["appended"],source_capsule_files=len(packet["files"]),
        input_pins=c["inputs"],candidate_gzip=pin(packed),extracted_complete_functions=extracted,
        whole_source_inverse_exact=True,whole_source_roundtrip_exact=True,
        native_Torch_or_subject_source_executed=False,arithmetic_or_memory_semantics_proved=False,
        network_process_or_Torch_attempts=attempts)
    need(attempts==[],"no external work")
    for name,want in c["inputs"].items():read(root/name,want)
    need(read(a.config)==config_raw,"configuration unchanged")
    report_pin=write(output/"report.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
    print(json.dumps(dict(status=report["status"],source=source_pin,parent=parent_pin,extracted=len(extracted),report=report_pin),sort_keys=True))
if __name__=="__main__":main()
