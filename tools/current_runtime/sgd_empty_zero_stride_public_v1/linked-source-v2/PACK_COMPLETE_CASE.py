#!/usr/bin/env python3
"""Capture every byte of one already completed source diagnostic, no model run."""
import argparse,base64,gzip,hashlib,json,os,stat,zipfile,zlib
from pathlib import Path
def need(x,m):
    if not x:raise AssertionError(m)
def identity(b):
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),
            "git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def stat9(p):
    s=p.stat();return {"dev":s.st_dev,"ino":s.st_ino,"mode":s.st_mode,"nlink":s.st_nlink,
        "uid":s.st_uid,"gid":s.st_gid,"size":s.st_size,"mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns}
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--case-root",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    r=json.loads((a.case_root/"result/REPORT.json").read_bytes());t=json.loads((a.case_root/"TERMINAL.json").read_bytes())
    need(t["child_reaped"] and t["stdout_eof"] and t["stderr_eof"] and t["process_group_gone"],"original completed process and both complete streams")
    sources={}
    for p in sorted(a.case_root.rglob("*")):
        s=p.lstat();need(not stat.S_ISLNK(s.st_mode),"no symlink")
        if p.is_dir():continue
        need(stat.S_ISREG(s.st_mode),"only regular original files")
        rel=str(p.relative_to(a.case_root));need(not rel.startswith("/") and ".." not in Path(rel).parts,"safe member")
        before=stat9(p);b=p.read_bytes();after=stat9(p);need(before==after,"stable original physical input")
        sources[rel]={"identity":identity(b),"before":before,"after":after}
    need(set(sources)=={"REQUEST.json","TERMINAL.json","stdout.original.log","stderr.original.log","result/REPORT.json"}|{"result/"+x["path"] for x in r["files"]},"whole exact output population")
    need(len(r["files"])==len({x["path"] for x in r["files"]}),"unique producer file paths")
    decoded_total=0
    for row in r["files"]:
        p=a.case_root/"result"/row["path"];b=p.read_bytes()
        need(all(identity(b).get(k)==v for k,v in row.items() if k in ("bytes","sha256","git_blob_sha")),"complete producer file identity")
        if "decoded" in row:
            wanted=row["decoded"];need(wanted["bytes"]<=2147483648,"original source process address-space bound")
            d=zlib.decompressobj(31);raw=d.decompress(b,wanted["bytes"]+1)
            need(d.eof and not d.unused_data and not d.unconsumed_tail,"single full gzip CRC and EOF")
            need(identity(raw)==wanted,"complete nested decoded identity")
            decoded_total+=len(raw)
    for name in ("stdout.original.log","stderr.original.log"):
        b=(a.case_root/name).read_bytes()
        need({k:identity(b)[k] for k in ("bytes","sha256")}==t[name],"complete process stream binding")
    zpath=a.output/"complete.zip"
    with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for rel in sorted(sources):z.write(a.case_root/rel,rel)
    census=[]
    with zipfile.ZipFile(zpath) as z:
        need(len(z.infolist())==len(sources),"complete member count")
        need(len({x.filename for x in z.infolist()})==len(sources),"no duplicate members")
        for i in z.infolist():
            b=z.read(i);need(identity(b)==sources[i.filename]["identity"],"whole member readback and CRC")
            census.append({"path":i.filename,**identity(b),"CRC":i.CRC})
    whole=zpath.read_bytes();part_rows=[]
    for off in range(0,len(whole),262144):
        i=off//262144;b=whole[off:off+262144]
        row={"schema":"heptatorch.fixed-complete-zip.part.v1","zip":identity(whole),"part":i,
             "offset":off,**identity(b),"base64":base64.b64encode(b).decode()}
        name="part-%03d.json"%i;raw=encoded(row);(a.output/name).write_bytes(raw)
        need(base64.b64decode(json.loads(raw)["base64"],validate=True)==b,"whole transport decoded inverse")
        part_rows.append({"path":name,**identity(raw),"offset":off,"decoded":identity(b)})
    manifest={"schema":"heptatorch.full-public-sgd-source-case.custody.v1","case":r["case"],
              "ZIP":identity(whole),"members":census,"nested_gzip_decoded_bytes":decoded_total,
              "all_CRC_EOF_full_read":True,"physical_originals":sources,"parts":part_rows,
              "source_model_reexecuted":False,"native_executed":False}
    (a.output/"CENSUS.json").write_bytes(encoded(manifest))
    summary={"case":r["case"],"status":r["status"],"outcome":r.get("candidate_outcome"),
             "exception":r.get("exception"),"source_profile":r.get("source_profile"),
             "process_exit":t["exit_code"],"process_seconds":t["elapsed_seconds"],
             "observations":[{k:x[k] for k in ("label","result","exception","steps","reply_words")} for x in r["observations"]],
             "source":r["source"],"initial":r.get("initial_snapshot"),"public220":r.get("public220_snapshot"),
             "candidate":r.get("candidate_snapshot"),"resource_observed":r["resource_observed"],
             "parent_model_input_identity":r["input_bindings"],"ZIP":identity(whole),
             "all_original_streams_and_outputs_preserved":True,"native_executed":False,
             "whole_qualification":False}
    (a.output/"SUMMARY.json").write_bytes(encoded(summary))
    print(json.dumps({"directory":str(a.output),"ZIP":identity(whole),"members":len(census),
                      "nested_gzip_decoded_bytes":decoded_total,"parts":part_rows,"outcome":summary["outcome"],"process_exit":t["exit_code"]}))
if __name__=="__main__":main()
