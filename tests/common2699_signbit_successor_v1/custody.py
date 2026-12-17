"""Explicit actual-entry custody; every other complete original reader byte restores."""
import importlib.util
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding as b

ORIGINAL = "tests/pinned_reference_custody.py"
ENTRY = "tests/common2699_signbit_successor_v1/entry.py"
ORIGINAL_RUN = "tests/signbit/run.py"


def derive():
    raw = b.original(ORIGINAL)
    edits = [
        ("parent_script==bind(repo/PurePosixPath(script_relative).with_name('run.py'))",
         "parent_script==bind(repo/SIGNBIT_ACTUAL_ENTRY,SIGNBIT_ENTRY_SHA256)", 1),
        ("parent['script']['path']==paths['repository']+'/'+str(PurePosixPath(script_relative).with_name('run.py'))",
         "parent['script']['path']==paths['repository']+'/'+SIGNBIT_ACTUAL_ENTRY", 1),
        ("    supervisor_source=bind(repo/'tests/current_runtime_process.py',SUPERVISOR)",
         "    SIGNBIT_COMPLETE_LAUNCHER_BINDING(repo,bind,parent)\n"
         "    supervisor_source=bind(repo/'tests/current_runtime_process.py',SUPERVISOR)", 1),
    ]
    value = raw
    for before, after, count in edits:
        before, after = before.encode(), after.encode()
        b.need(value.count(before) == count and after not in value, "one explicit whole custody entry replacement")
        value = value.replace(before, after)
    inverse = value
    for before, after, count in reversed(edits):
        before, after = before.encode(), after.encode()
        b.need(inverse.count(after) == count, "whole actual-entry custody inverse cardinality")
        inverse = inverse.replace(after, before)
    b.need(inverse == raw, "every complete original custody byte restored")
    compile(value, str(HERE / "custody.py") + ":entire-original-reader", "exec", dont_inherit=True, optimize=0)
    return value, dict(original=b.identity(raw), derived=b.identity(value),
        complete_original_file_inverse=True,
        actual_supervisor_script_relative=ENTRY,
        historical_supervisor_script_relative=ORIGINAL_RUN,
        historical_supervisor_entry_assertion_not_reclassified=True,
        all_other_process_environment_pid_argv_EOF_installation_and_wheel_predicates_unchanged=True,
        edits=[dict(before=a, after=z, occurrences=n) for a, z, n in edits])


def load():
    body, proof = derive()
    entry = b.read(b.ROOT / ENTRY)
    original_run = b.original(ORIGINAL_RUN)
    source_census = b.source_census()

    def complete(repo, bind, parent):
        b.need(Path(repo).resolve() == b.ROOT.resolve(), "actual configured physical repository")
        b.need(bind(repo / ORIGINAL_RUN) == original_run, "entire original runner is retained as an explicit input")
        b.need(bind(repo / ENTRY) == entry, "entire actual supervising entry source")
        for name in ("binding.py", "derive.py", "entry.py", "custody.py"):
            path = HERE / name
            b.need(b.identity(bind(path)) == source_census[str(path)],
                   "the actual complete launcher and its full derivation are bound")
        argv = parent["argv"]
        b.need(len(argv) >= 5 and argv[1:5] == ["-I", "-S", "-B", str(b.ROOT / ENTRY)]
               and parent["flags"] == dict(isolated=1, no_site=1, no_user_site=1,
                   ignore_environment=1, dont_write_bytecode=1, optimize=0),
               "actual isolated supervising entry invocation, without forged argv or Python flags")
        b.need(b.source_census() == source_census, "all complete current and original custody producers unchanged")

    value = types.ModuleType("signbit97_complete_original_custody_actual_entry")
    value.__file__ = str(b.ROOT / ORIGINAL)
    value.__dict__.update(SIGNBIT_ACTUAL_ENTRY=ENTRY, SIGNBIT_ENTRY_SHA256=b.sha(entry),
                          SIGNBIT_COMPLETE_LAUNCHER_BINDING=complete)
    exec(compile(body, str(value.__file__) + ":actual-supervisor-entry", "exec", dont_inherit=True, optimize=0),
         value.__dict__)
    value.DERIVATION = proof
    return value, proof
