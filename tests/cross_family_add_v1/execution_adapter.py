#!/usr/bin/env python3
"""Keep complete original execution and select explicit92 terminal-Add scope."""
import re,sys,types
from pathlib import Path
import support
HERE=Path(__file__).resolve().parent
PINS={"qualify":"262c1a4078a34237f193d73ac3d59ea2d2ad16a3e76b6dcc0d582dabb6db6609",
 "read_record":"928c52c7ed650c464b24f651242233259a20728cc180b18f418088010c0fb62f",
 "run":"5056c4206bd8cfa1209b6dca5235a3a66bc9ca87b42f91485204943720979cd9"}
def derive(role):
    support.need(role in PINS,"one declared whole execution role");path=HERE/"frozen"/(role+"221.py");raw=path.read_bytes()
    support.need(support.sha(raw)==PINS[role],"complete unchanged original execution producer")
    original=raw.decode();current=original;edits=[]
    def replace(before,after,count=None):
        nonlocal current
        actual=current.count(before);support.need(actual==(actual if count is None else count)and actual>0,"exact execution context")
        cursor=0
        for _ in range(actual):
            at=current.index(before,cursor);edits.append((at,before,after));current=current[:at]+after+current[at+len(before):];cursor=at+len(after)
    for before,after in(("typed-backward221","cross-family-terminal-add2280"),("148","92"),("132","64")):replace(before,after)
    if role=="read_record":replace('report["build"]["functions"]==2069','report["build"]["functions"]==2280',1)
    if role=="qualify":
        replace('   name="case-"+str(row["spec"]["index"]).zfill(6);','   disk=os.statvfs(out);support.need(disk.f_bavail*disk.f_frsize >= 8<<30,"8GiB remaining capacity before next complete case")\n   name="case-"+str(row["spec"]["index"]).zfill(6);',1)
        replace('source/native/117 artifacts/ancestry','source/native/129 artifacts/ancestry',1)
    inverse=current
    for at,before,after in reversed(edits):
        support.need(inverse[at:at+len(after)]==after,"exact executable-byte inverse offset");inverse=inverse[:at]+before+inverse[at+len(after):]
    support.need(inverse.encode()==raw and path.read_bytes()==raw,"whole original execution producer byte inverse")
    pins=lambda t:re.findall(r'["\']([a-f0-9]{64})["\']',t)
    support.need(pins(current)==pins(original),"no frozen source/supervisor pin changes")
    proof=dict(original_sha256=PINS[role],derived_sha256=support.sha(current.encode()),whole_source_inverse=True,
        complete_original_capture_native_process_EOF_replay_raw_census_predicates_preserved=True,
        explicit_case_scope=92,implementation_supported=64,implementation_refusals=28)
    return current.encode(),proof
def run(role):
    support.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
    source,proof=derive(role);m=types.ModuleType("cross_complete_"+role);m.__file__=str(HERE/(role+".py"))
    exec(compile(source,str(HERE/"frozen"/(role+"221.py"))+":terminal-Add92","exec",dont_inherit=True,optimize=0),m.__dict__)
    return m.main()
