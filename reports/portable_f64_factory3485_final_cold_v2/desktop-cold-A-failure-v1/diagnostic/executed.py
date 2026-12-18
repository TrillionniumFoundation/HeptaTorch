#!/usr/bin/env python3
"""Finite compiler-only entry-parameter name diagnostic; no runtime qualification."""
from pathlib import Path
import hashlib,json,os,re,stat,subprocess,time,traceback
ROOT=Path("/tmp/heptatorch-final3485-entry-parameter-diagnostic-c10d-v1")
UNIT=Path("/tmp/heptatorch-final3485-desktop-ordered-cold-A-c10d-v2/native/hiafactory3485final_01.hepta")
COMPILER=Path("/tmp/heptatorch-final3485-desktop-ordered-cold-A-c10d-v2/native/toolchain/stack-module-compiler")
UNIT_SHA="b09d1b6d37ae9e9fec04390d2f4226f382ed3defa38c29b25103f4bdeaf167a9"
COMPILER_SHA="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def whole(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link")
    raw=path.read_bytes();b=path.lstat()
    identity=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,stat.S_IMODE(s.st_mode),s.st_nlink)
    need(identity(a)==identity(b) and len(raw)==a.st_size,"stable complete read")
    return raw,dict(path=str(path),bytes=len(raw),sha256=sha(raw),identity=list(identity(a)))
def save(path,value):
    raw=value if isinstance(value,bytes) else (json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
    with path.open("xb") as f:
        os.fchmod(f.fileno(),0o644);f.write(raw);f.flush();os.fsync(f.fileno())
    return whole(path)[1]
def transform(original,names):
    out=original;edits=[]
    for name in names:
        matches=list(re.finditer(rb"(?m)^fn "+name.encode()+rb"\(([^)\n]*)\)([^\n]* entry\(([^)\n]+)\))\n",out))
        need(len(matches)==1,"one exact target header")
        m=matches[0];block=re.search(rb"(?m)^block "+re.escape(m[3])+rb"\(([^)\n]*)\)\n",out[m.end():])
        need(block is not None,"actual entry block")
        old,new=m[1],block[1]
        a=[x.split(b":") for x in old.split(b",")];b=[x.split(b":") for x in new.split(b",")]
        need(len(a)==len(b) and [x[1] for x in a]==[x[1] for x in b] and old!=new,"names-only exact types and arity")
        offset=m.start(1);out=out[:offset]+new+out[m.end(1):]
        edits.append(dict(function=name,offset=offset,before=old.decode(),after=new.decode()))
    inverse=out
    for e in reversed(edits):
        o=e["offset"];a=e["after"].encode();b=e["before"].encode()
        need(inverse[o:o+len(a)]==a,"inverse segment")
        inverse=inverse[:o]+b+inverse[o+len(a):]
    need(inverse==original,"complete unit inverse")
    return out,edits
def main():
    original,original_pin=whole(UNIT);tool,tool_pin=whole(COMPILER)
    need(len(original)==410644 and sha(original)==UNIT_SHA and sha(tool)==COMPILER_SHA,"fixed whole actual failed input and compiler")
    need(not ROOT.exists() and not ROOT.is_symlink(),"new diagnostic root")
    ROOT.mkdir(mode=0o755);save(ROOT/"original-unit.hepta",original);save(ROOT/"inputs.json",dict(unit=original_pin,compiler=tool_pin))
    variants=(("f64_only",["f64ad_geometry"]),("gc_only",["ranknmmad3128_gc_selected"]),("both",["f64ad_geometry","ranknmmad3128_gc_selected"]))
    rows=[]
    for label,names in variants:
        out=ROOT/label;out.mkdir()
        raw,edits=transform(original,names)
        source_pin=save(out/"unit.hepta",raw)
        save(out/"source-inverse.json",dict(original_sha256=UNIT_SHA,derived_sha256=sha(raw),edits=edits,whole_original_unit_inverse=True))
        request=dict(argv=[str(COMPILER)],cwd=str(out),env={"PATH":""},timeout_seconds=120,input=source_pin)
        save(out/"request.json",request);start=time.monotonic()
        try:
            child=subprocess.run(request["argv"],input=raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=out,env=request["env"],timeout=120)
            stdout,stderr=child.stdout,child.stderr
            row=dict(label=label,exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,timed_out=False,elapsed_seconds=time.monotonic()-start)
        except subprocess.TimeoutExpired as error:
            stdout,stderr=error.stdout or b"",error.stderr or b""
            row=dict(label=label,exit_code=None,stdout_EOF=False,stderr_EOF=False,timed_out=True,elapsed_seconds=time.monotonic()-start)
        row["stdout"]=save(out/"stdout",stdout);row["stderr"]=save(out/"stderr",stderr)
        row["source"]=source_pin;row["edits"]=edits
        save(out/"terminal.json",row);rows.append(row)
        need(whole(UNIT)==(original,original_pin) and whole(COMPILER)==(tool,tool_pin),"original source/tool unchanged after each compile")
    result=dict(schema="heptatorch.final3485.entry-header-finite-compile-diagnostic.v1",status="COMPLETE_THREE_FINITE_COMPILER_OBSERVATIONS",rows=rows,compiler_processes=3,native_runtime_processes=0,Torch_processes=0,new_candidate_qualified=False,full_cold_qualified=False,all_original_inputs_unchanged=True)
    report=save(ROOT/"report.json",result)
    print(json.dumps(dict(status=result["status"],report=report,outcomes=[dict(label=r["label"],exit_code=r["exit_code"],stdout_bytes=r["stdout"]["bytes"],stderr_bytes=r["stderr"]["bytes"]) for r in rows]),sort_keys=True),flush=True)
if __name__=="__main__":
    try:main()
    except BaseException:
        if ROOT.is_dir() and not (ROOT/"failure.json").exists():save(ROOT/"failure.json",dict(status="FAIL_DIAGNOSTIC",traceback=traceback.format_exc()))
        raise
