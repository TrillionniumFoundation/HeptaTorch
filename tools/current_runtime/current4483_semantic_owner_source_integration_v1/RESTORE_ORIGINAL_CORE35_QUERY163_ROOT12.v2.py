#!/usr/bin/env python3
"""Materialize all original Core35, Query163 and root12 input roles.

Every destination is a new ordinary single-link file. The original manifests,
contents, JSON ordering and all repeated logical roles remain unchanged. This
preparation component does not import or execute a model, grant Core permission,
launch SOURCE, or inherit a historical physical identity.
"""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import time
import traceback

SPEC = {"bytes":104363,"sha256":"a929fcd024a73df7e671d9b02c03a38200042da311378152ea29d2e1887f5428","git_blob_sha":"f4e3dd4ef123c7cf0c97876d7758621e24e57e01"}
GROUPS = (("semantic35","semantic_core",35),("query163","query_core",163),("root12","root_component",12))
SOURCE_BUDGET = {"inner_seconds":180,"outer_seconds":420,"memory_max_bytes":2147483648}

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def git_id(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def parse(raw):
    def pairs(rows):
        out = {}
        for name, value in rows:
            need(name not in out,"duplicate JSON key")
            out[name] = value
        return out
    def nonfinite(value):
        raise ValueError("nonfinite JSON value "+value)
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=nonfinite)

def stamp(s):
    return {"device":s.st_dev,"inode":s.st_ino,"mode":s.st_mode,
            "nlink":s.st_nlink,"uid":s.st_uid,"gid":s.st_gid,
            "bytes":s.st_size,"mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns}

def absolute(value):
    path = Path(value)
    need(path.is_absolute() and str(path)==os.path.normpath(str(path))
         and all(x not in (".","..") for x in path.parts),"absolute normalized path")
    return path

def member(root, name):
    need(type(name) is str and name and "\\" not in name,"relative member text")
    part = PurePosixPath(name)
    need(not part.is_absolute() and part.as_posix()==name
         and all(x not in ("",".","..") for x in part.parts),"normalized relative member")
    return root.joinpath(*part.parts)

def identity(raw, want):
    need(type(raw) is bytes and pin(raw)=={k:want[k] for k in ("bytes","sha256")},
         "whole original byte identity")
    if "git_blob_sha" in want:
        need(git_id(raw)==want["git_blob_sha"],"whole original Git identity")

def whole(path, want=None, single_link=False):
    path = absolute(path)
    parents = []
    fd = None
    try:
        current = os.open(path.anchor,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        parents.append(current)
        for name in path.parts[1:-1]:
            current = os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=current)
            parents.append(current)
        fd = os.open(path.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=current)
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and (not single_link or before.st_nlink==1),
             "ordinary complete input and required link identity")
        chunks = []
        while True:
            raw = os.read(fd,262144)
            if not raw:
                break
            chunks.append(raw)
        value = b"".join(chunks)
        after = os.fstat(fd)
        named = os.stat(path.name,dir_fd=current,follow_symlinks=False)
        need(stamp(before)==stamp(after)==stamp(named) and len(value)==before.st_size,
             "complete EOF and stable nine-field entity")
    finally:
        if fd is not None:
            os.close(fd)
        for current in reversed(parents):
            os.close(current)
    if want is not None:
        identity(value,want)
    return value,{"path":str(path),**pin(value),"git_blob_sha":git_id(value),
                 "entity":stamp(after),"whole_EOF":True}

def emit(path, raw):
    path = absolute(path)
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    for current in (path.parent,*path.parent.parents):
        need(not current.is_symlink() and current.is_dir(),"ordinary output ancestry")
    with path.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    actual, row = whole(path,single_link=True)
    need(actual==raw,"complete create-only destination readback")
    return row

def decoded_source(repo, role):
    source = role.get("transport",role)
    path = member(repo,source["repository_path"])
    raw, observed = whole(path,source)
    if "transport" in role:
        need(source["kind"]=="canonical_base64_single_line_with_final_LF"
             and raw.endswith(b"\n") and b"\n" not in raw[:-1] and b"\r" not in raw,
             "exact original binary transport")
        body = base64.b64decode(raw[:-1],validate=True)
        need(base64.b64encode(body)+b"\n"==raw,"canonical complete binary inverse")
    else:
        body = raw
    identity(body,role)
    return body,observed
def validate_spec(spec, manifests):
    need(type(spec) is dict and spec["schema"]=="heptatorch.current4483.original-core35-query163-root12-restoration.v1",
         "fixed complete original role specification")
    need(spec["basis_repository"]=="TrillionniumFoundation/HeptaTorch"
         and spec["basis_commit"]=="6052f46629f8b73f0d103917bbed12809535977b"
         and spec["original_SOURCE_budget"]==SOURCE_BUDGET,
         "unchanged original source authority and resource")
    need(spec["logical_roles"]==210 and spec["logical_bytes"]==11321563
         and spec["unique_content_count"]==168 and spec["unique_content_bytes"]==9075158,
         "entire original population without reduction")
    need(spec["model_execution"] is False and spec["Core_grant"] is False
         and spec["full_SOURCE_admission"] is None,"restoration has no execution authority")
    rows = spec["roles"]
    need(type(rows) is list and len(rows)==210,"all original logical roles")
    all_names = set()
    unique = {}
    at = 0
    for group, root, count in GROUPS:
        m = manifests[group]
        need(type(m["files"]) is dict and len(m["files"])==count,"original manifest membership")
        expected = list(m["files"].items())
        selected = rows[at:at+count]
        need(len(selected)==count,"entire original group interval")
        for index, (row, (name, want)) in enumerate(zip(selected,expected)):
            need(row["group"]==group and row["index"]==index and row["name"]==name
                 and row["destination"]==root+"/"+name
                 and {k:row[k] for k in ("bytes","sha256")}==want,
                 "original manifest ordering and full expected content")
            need(row["destination"] not in all_names,"unique output role")
            member(Path("/validation-only"),row["destination"])
            all_names.add(row["destination"])
            need(re.fullmatch(r"[0-9a-f]{40}",row["git_blob_sha"]) is not None,
                 "complete Git body identity")
            key = row["git_blob_sha"]
            current = {k:row[k] for k in ("bytes","sha256")}
            need(key not in unique or unique[key]==current,"one original byte identity")
            unique[key] = current
        at += count
    need(at==210 and len(all_names)==210 and len(unique)==168
         and sum(x["bytes"] for x in rows)==11321563
         and sum(x["bytes"] for x in unique.values())==9075158,"whole population totals")

def closed_files(root):
    names = []
    for here, directories, files in os.walk(root,followlinks=False):
        need(not Path(here).is_symlink(),"ordinary output tree")
        for name in directories:
            path = Path(here)/name
            need(path.is_dir() and not path.is_symlink(),"ordinary output subdirectory")
        for name in files:
            path = Path(here)/name
            need(stat.S_ISREG(path.lstat().st_mode) and not path.is_symlink(),
                 "ordinary closed output member")
            names.append(path.relative_to(root).as_posix())
    return sorted(names)

def run(a):
    started = time.monotonic()
    repo = absolute(a.repository_root)
    out = absolute(a.output)
    spec_path = absolute(a.specification)
    need(repo.is_dir() and not out.exists() and repo not in out.parents
         and out not in repo.parents and out!=repo,"new independent output root")
    spec_raw, spec_row = whole(spec_path,SPEC)
    spec = parse(spec_raw)
    manifest_bytes = {}
    manifest_values = {}
    sources = {}
    for entry in spec["original_manifests"]:
        source = member(repo,entry["repository_path"])
        raw, row = whole(source,entry)
        need(entry["group"] not in manifest_values,"one manifest per original group")
        manifest_bytes[entry["group"]] = raw
        manifest_values[entry["group"]] = parse(raw)
        sources[str(source)] = row
    need(set(manifest_values)=={g for g,_,_ in GROUPS},"all three complete original manifests")
    validate_spec(spec,manifest_values)
    out.mkdir(mode=0o700)
    inputs = out/"inputs"
    inputs.mkdir(mode=0o700)
    result = {"schema":"heptatorch.current4483.original210-role-restoration-actual.v1",
              "status":"FAIL_ORIGINAL_INPUT_RESTORATION","specification":spec_row,
              "input_root":str(inputs),"repository_root":str(repo),
              "original_SOURCE_budget":SOURCE_BUDGET,
              "model_executed":False,"SOURCE_executed":False,"Core_grant":False,
              "original32_admission":None,"full_SOURCE_admission":None,
              "historical_entity_identity_inherited":False,
              "original_predicates_or_populations_modified":False,
              "copied_roles":[],"manifest_copies":[]}
    try:
        for entry in spec["original_manifests"]:
            raw = manifest_bytes[entry["group"]]
            target = member(inputs,entry["file"])
            row = emit(target,raw)
            source = sources[str(member(repo,entry["repository_path"]))]
            need((row["entity"]["device"],row["entity"]["inode"])!=
                 (source["entity"]["device"],source["entity"]["inode"]),
                 "actual new manifest entity")
            result["manifest_copies"].append({"group":entry["group"],"source":source,"destination":row})
        for role in spec["roles"]:
            raw, source = decoded_source(repo,role)
            old = sources.get(source["path"])
            need(old is None or old==source,"unchanged source entity across logical roles")
            sources[source["path"]] = source
            destination = emit(member(inputs,role["destination"]),raw)
            need((destination["entity"]["device"],destination["entity"]["inode"])!=
                 (source["entity"]["device"],source["entity"]["inode"]),
                 "actual controlled copy to an independent entity")
            result["copied_roles"].append({"group":role["group"],"index":role["index"],
                    "name":role["name"],"source":source,"destination":destination,
                    "transport":role.get("transport"),"whole_copy_equal":True})
        expected = sorted([r["destination"] for r in spec["roles"]]+
                          [r["file"] for r in spec["original_manifests"]])
        need(len(expected)==213 and closed_files(inputs)==expected,"all213 exact physical output members")
        output_rows = [x["destination"] for x in result["manifest_copies"]+result["copied_roles"]]
        need(len({(r["entity"]["device"],r["entity"]["inode"]) for r in output_rows})==213,
             "all logical output files are distinct ordinary entities")
        final_sources = []
        for path, original in sources.items():
            raw, actual = whole(path,original)
            need(actual==original,"entire source bytes and nine fields unchanged after all copies")
            final_sources.append(actual)
        final_outputs = []
        for original in output_rows:
            raw, actual = whole(original["path"],original,single_link=True)
            need(actual==original,"every actual copied entity remains unchanged")
            final_outputs.append(actual)
        raw, final_spec = whole(spec_path,SPEC)
        need(raw==spec_raw and final_spec==spec_row,"whole unchanged specification entity")
        need(closed_files(inputs)==expected,"closed final complete output membership")
        result.update(status="PASS_ALL_ORIGINAL_CORE35_QUERY163_ROOT12_COMPLETE_COPIES",
                      logical_roles=210,unique_content_count=168,logical_bytes=11321563,
                      unique_content_bytes=9075158,output_files=213,
                      final_source_readbacks=final_sources,final_output_readbacks=final_outputs,
                      all_original_input_bytes_unchanged=True,all_original_role_order_retained=True)
        status = 0
    except BaseException as error:
        result["error"] = {"type":type(error).__name__,"message":str(error),
                           "traceback":traceback.format_exc()}
        status = 1
    result["elapsed_seconds"] = time.monotonic()-started
    report = emit(out/"REPORT.json",encode(result))
    print(json.dumps({"status":result["status"],"report":report,
                      "input_root":str(inputs),"full_SOURCE_admission":None},sort_keys=True),flush=True)
    return status

if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--repository-root",required=True)
    p.add_argument("--specification",required=True)
    p.add_argument("--output",required=True)
    raise SystemExit(run(p.parse_args()))
