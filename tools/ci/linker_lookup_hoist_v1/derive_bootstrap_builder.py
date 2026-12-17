#!/usr/bin/env python3
"""Derive the retained-bootstrap entry point without changing native build steps."""
import argparse
import hashlib
import json
from pathlib import Path

PARENT=(10308,"df924af0293345980ea81716f7b250a1859f6b0c6eb86bd88e0f3a249fc6d3ac")

def derive(raw):
    def need(ok,why):
        if not ok:raise ValueError(why)
    def identity(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
    need((len(raw),identity(raw)["sha256"])==PARENT,"complete original archive-based builder")
    edits=[
      ("explicit bootstrap entry-point description",
       "This is a new native build. The completed hosted run is an input artifact;\nreading it never transfers its physical execution or application qualification.",
       "This is a new four-process HIA build. The compiler and bridge are explicit\nretained bootstrap inputs; their earlier execution is not a new build here."),
      ("load separately bound bootstrap reader",
       'AUDIT = HERE / "audit.py"',
       'AUDIT = HERE / "audit.py"\nBOOTSTRAP = HERE / "bootstrap.py"\n_bs = importlib.util.spec_from_file_location("linker_hoist_pinned_bootstrap", BOOTSTRAP)\n_bootstrap = importlib.util.module_from_spec(_bs)\n_bs.loader.exec_module(_bootstrap)'),
      ("explicit new input interface",
       'parser.add_argument("--artifact", type=Path, required=True)',
       'parser.add_argument("--bootstrap-capsule", type=Path, required=True)'),
      ("new truthful build schema",
       'schema="heptatorch.linker-lookup-hoist.actual-cold-build.v1"',
       'schema="heptatorch.linker-lookup-hoist.actual-retained-bootstrap-build.v1"'),
      ("state retained input scope",
       'archived_input_run=50070269056, new_independent_build=True,',
       'archived_input_run=50070269056, new_independent_build=True,\n        compiler_rebuilt=False, bridge_rebuilt=False, explicit_retained_bootstrap=True,'),
      ("bind exact bootstrap reader",
       '        audit.bind(AUDIT)',
       '        audit.bind(AUDIT)\n        audit.bind(BOOTSTRAP)'),
      ("select complete fixed bootstrap capsule",
       'compiler, bridge = archive_tools(audit, args.artifact.resolve(strict=True))',
       'compiler, bridge = _bootstrap.tools(audit, args.bootstrap_capsule.resolve(strict=True))'),
    ]
    parent=raw;rows=[]
    for purpose,before,after in edits:
        a,b=before.encode(),after.encode()
        need(raw.count(a)==1 and b not in raw,"one exact source adaptation: "+purpose)
        raw=raw.replace(a,b,1);rows.append(dict(purpose=purpose,before=before,after=after))
    restored=raw
    for row in reversed(rows):
        a,b=row["before"].encode(),row["after"].encode()
        need(restored.count(b)==1,"one complete inverse step");restored=restored.replace(b,a,1)
    need(restored==parent,"entire original builder byte inverse")
    native_block=parent[parent.index(b"        products = {}"):parent.index(b"        report.update(")]
    need(native_block in raw,"all four native calls, original timeouts and product predicates unchanged")
    compile(raw,"build_bootstrap.py","exec",dont_inherit=True,optimize=0)
    return raw,dict(schema="heptatorch.linker-lookup-hoist.bootstrap-builder-inverse.v1",
        original=identity(parent),derived=identity(raw),complete_byte_inverse=True,
        complete_native_build_loop_unchanged=True,original_source_derivation_unchanged=True,
        original_complete_archive_entry_point_unchanged=True,native_executed=False,changes=rows)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False)
    raw=args.original.read_bytes();derived,proof=derive(raw)
    (args.output/"build_bootstrap.py").write_bytes(derived)
    (args.output/"builder-derivation.json").write_text(json.dumps(proof,indent=2,sort_keys=True)+"\n")
    assert args.original.read_bytes()==raw
    print(json.dumps({k:proof[k] for k in ("original","derived","complete_byte_inverse","complete_native_build_loop_unchanged")}))
if __name__=="__main__":main()

