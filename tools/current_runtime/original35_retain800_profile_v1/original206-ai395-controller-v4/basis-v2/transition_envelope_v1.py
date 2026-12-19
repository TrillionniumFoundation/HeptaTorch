#!/usr/bin/env python3
"""Add one fully pinned program header to the complete original source reader."""
import ast,hashlib,types
ORIGINAL={"bytes":6898,"sha256":"db7db708330a2c886a7b6c56e6088d65e1ae6d003b9927ec88110ec035c45391"}
CURRENT={"bytes":11423800,"sha256":"8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"}
CURRENT_HEADER=b"hia-asm.v1 hepta.hia.program.v8 combined_scalar67_leafview_ad3836_v1\n"
LEGACY_HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(ok,message):
    if not ok:raise ValueError("complete program-header adapter: "+message)
def definitions(raw):
    lines=raw.splitlines(keepends=True)
    return {x.name:b"".join(lines[x.lineno-1:x.end_lineno])for x in ast.parse(raw).body if isinstance(x,ast.FunctionDef)}
def derive(original):
    need(pin(original)==ORIGINAL,"the entire unchanged original reader")
    inserted=(
        "CURRENT_HEADER = "+repr(CURRENT_HEADER)+"\n"
        "CURRENT_SOURCE = "+repr(CURRENT["sha256"])+"\n"
        "CURRENT_BYTES = "+repr(CURRENT["bytes"])+"\n\n"
        "def source_header(raw):\n"
        "    if raw.startswith(CURRENT_HEADER):\n"
        "        need(len(raw) == CURRENT_BYTES and sha(raw) == CURRENT_SOURCE,\n"
        "             \"the additional envelope requires the complete admitted current source\")\n"
        "        return CURRENT_HEADER\n"
        "    return HEADER\n\n\n"
    )
    edits=[
        dict(label="declare one complete pinned additional envelope",before="def bodies(raw, count=None):\n",after=inserted+"def bodies(raw, count=None):\n"),
        dict(label="account for every byte under the explicit source header",before='raw == HEADER + b"".join(result.values())',after='raw == source_header(raw) + b"".join(result.values())'),
        dict(label="rebuild the complete actual candidate with its admitted header",before='    rebuilt = HEADER + b"".join(additions[name] if name in additions else old[name]\n',after='    rebuilt = source_header(candidate) + b"".join(additions[name] if name in additions else old[name]\n'),
    ]
    changed=original
    for row in edits:
        before,after=row["before"].encode(),row["after"].encode()
        need(changed.count(before)==1 and after not in changed,"one complete original context")
        changed=changed.replace(before,after,1)
    value=changed
    for row in reversed(edits):
        before,after=row["before"].encode(),row["after"].encode()
        need(value.count(after)==1,"one complete inverse context");value=value.replace(after,before,1)
    need(value==original,"entire original parser, create, restore and all checks recovered")
    old,new=definitions(original),definitions(changed)
    need(set(new)==set(old)|{"source_header"},"one explicit additional parser helper")
    need({name for name in old if old[name]!=new[name]}=={"bodies","restore"},"only the two declared source-envelope sites change")
    need(all(old[name]==new[name]for name in("sha","need","create")),"all remaining original complete function bodies")
    return changed,dict(schema="heptatorch.original35.complete-program-header-reader-inverse.v1",
        original=ORIGINAL,derived=pin(changed),edits=edits,
        current_source=CURRENT,current_header_hex=CURRENT_HEADER.hex(),legacy_header_hex=LEGACY_HEADER.hex(),
        complete_original_inverse=True,all_function_bodies_and_order_still_checked=True,
        actual_compiled_source_modified=False,native_image_modified=False,numerical_qualification_transferred=False)
def verify(original,canonical,candidate,profile,source_transition):
    need(pin(candidate)==CURRENT,"the complete actual compiled source")
    derived,inverse=derive(original)
    old=types.ModuleType("original_unchanged_source_reader");new=types.ModuleType("current_program_header_source_reader")
    exec(compile(original,"<complete-original-reader>","exec",dont_inherit=True,optimize=0),old.__dict__)
    exec(compile(derived,"<complete-derived-reader>","exec",dont_inherit=True,optimize=0),new.__dict__)
    need(old.bodies(canonical,800)==new.bodies(canonical,800),"whole original800 parsing remains exact")
    normalized=LEGACY_HEADER+candidate[len(CURRENT_HEADER):]
    need(old.bodies(normalized,3632)==new.bodies(candidate,3632),"every actual function body and order remains byte-identical")
    need(CURRENT_HEADER+normalized[len(LEGACY_HEADER):]==candidate,"whole actual envelope round trip")
    controls=[]
    cases=[("legacy-reader-current-header",lambda:old.bodies(candidate,3632))]
    for name,b in(("truncated",candidate[:-1]),("appended",candidate+b"\n"),
                   ("altered-first-byte",bytes([candidate[0]^1])+candidate[1:]),
                   ("altered-header",candidate.replace(b"combined_scalar67_leafview_ad3836_v1",b"combined_scalar67_leafview_ad3836_v0",1)),
                   ("altered-body",candidate[:100]+bytes([candidate[100]^1])+candidate[101:])):
        cases.append((name,lambda b=b:new.bodies(b,3632)))
    cases.append(("wrong-function-count",lambda:new.bodies(candidate,3631)))
    for name,operation in cases:
        refused=False
        try:operation()
        except (ValueError,AssertionError):refused=True
        need(refused,"required refusal "+name);controls.append(dict(control=name,refused=True))
    for name,b in(("legacy-truncated",canonical[:-1]),("legacy-appended",canonical+b"\n"),("legacy-prefix",b" "+canonical)):
        refused=[]
        for module in(old,new):
            try:module.bodies(b,800)
            except (ValueError,AssertionError):refused.append(True)
            else:refused.append(False)
        need(refused==[True,True],"both complete legacy controls "+name)
        controls.append(dict(control=name,original_and_derived_refused=True))
    contract,delta,proof=source_transition(canonical,candidate,profile,new)
    need(proof["whole_round_trip_exact"]and proof["whole_source_inverse_exact"],"unchanged original source_transition complete forward and inverse")
    return dict(schema="heptatorch.original35.actual-program-header-reader-controls.v1",
        status="PASS_COMPLETE_SOURCE_HEADER_AND_ORIGINAL_SOURCE_TRANSITION_ONLY",
        reader_inverse=inverse,controls=controls,source_contract=contract,
        complete_delta=pin(delta),complete_source_inverse=proof,
        functions=3632,canonical_functions=800,units=31,numerical_qualification_transferred=False)

