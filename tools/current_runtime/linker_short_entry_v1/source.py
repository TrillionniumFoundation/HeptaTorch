"""Derive a dedicated HIA linker for the two exact short-output diagnostic entry names."""
import hashlib
import re
import stat
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = ROOT / "tools/current_runtime/linker_image16_v1/source.py"
PARENT_SHA = "399657c88437e56e56785134c3a11c0db166d0f153846253e15e5b29d9c67598"
IMAGE16_SHA = "cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"
GUARD_PATH = HERE / "entry-guard.hepta"
GUARD_SHA = "801523f9f2b58e46f8e1c237a79a0c70260a5b4211dccb91b3df65d8705b1878"
EXPECTED_SOURCE_SHA = "7557190f9a29646f91b031a862cfaaf65b746748b142d296020ba6c33875d617"
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)
STAT_FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
ENTRY_NAMES = ("coexist60028_short32_step", "coexist60028_short63_step")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def fixed(path, expected):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "complete ordinary fixed source")
    raw = path.read_bytes()
    after = path.lstat()
    facts = {key:str(getattr(before,key)) for key in STAT_FIELDS}
    need(facts == {key:str(getattr(after,key)) for key in STAT_FIELDS},
         "complete fixed source physical identity unchanged")
    need(len(raw) == before.st_size and identity(raw)["sha256"] == expected,
         "complete fixed source EOF and SHA256")
    return raw, facts


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode("ascii"):m[0] for m in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ",raw,re.M)),
         "whole unique HIA function inventory")
    return result


def transform(original):
    parent_raw, parent_facts = fixed(PARENT,PARENT_SHA)
    guard, guard_facts = fixed(GUARD_PATH,GUARD_SHA)
    parent = types.ModuleType("short_entry_original_image16_source")
    parent.__file__ = str(PARENT)
    exec(compile(parent_raw,str(PARENT),"exec",dont_inherit=True,optimize=0),parent.__dict__)
    image16, inherited = parent.transform(original)
    need(identity(image16)["sha256"] == IMAGE16_SHA, "complete original image16 HIA source")
    before = functions(image16)
    addition = functions(guard)
    need(len(before) == 44 and set(addition) == {"f44"} and "f44" not in before
         and addition["f44"] == guard, "one complete fresh guard definition")
    edits = (
        (b'  v142:u64 = const() {"value":4}\n',
         b'  v142:u64 = const() {"value":25}\n',
         "exact short diagnostic entry length"),
        (b'  v158:u64 = call(v144,v156,v157) {"function":"f12"}\n',
         b'  v158:u64 = call(v144,v156,v157) {"function":"f44"}\n',
         "complete exact entry name guard"),
    )
    current, stages = image16, []
    for old,new,purpose in edits:
        need(current.count(old) == 1 and current.count(new) == 0
             and functions(current)["f0"].count(old) == 1,
             "one exact original f0 context")
        previous = current
        position = current.index(old)
        current = current[:position] + new + current[position+len(old):]
        stages.append(dict(purpose=purpose,old=old.decode("ascii"),new=new.decode("ascii"),
                           position=position,input=identity(previous),output=identity(current)))
    prefix = current
    current += guard
    after = functions(current)
    need(set(after) == set(before) | {"f44"}
         and [name for name in before if after[name] != before[name]] == ["f0"]
         and after["f44"] == guard, "all43 other complete image16 functions remain byte-identical")
    inverse = current[:-len(guard)]
    need(current[-len(guard):] == guard and inverse == prefix, "whole appended guard inverse")
    for row in reversed(stages):
        old,new = row["old"].encode("ascii"),row["new"].encode("ascii")
        at = row["position"]
        need(identity(inverse) == row["output"] and inverse.count(new) == 1
             and inverse[at:at+len(new)] == new, "whole exact inverse stage")
        inverse = inverse[:at] + old + inverse[at+len(new):]
        need(identity(inverse) == row["input"], "whole restored stage identity")
    need(inverse == image16 and identity(current)["sha256"] == EXPECTED_SOURCE_SHA,
         "whole original image16 source restored and fixed dedicated source")
    need(fixed(PARENT,PARENT_SHA) == (parent_raw,parent_facts)
         and fixed(GUARD_PATH,GUARD_SHA) == (guard,guard_facts),
         "all fixed sources remain physically unchanged through derivation")
    report = dict(schema="heptatorch.linker-short-entry.source.v1",
        original_sha256=identity(original)["sha256"],
        source_sha256=identity(current)["sha256"],functions=45,
        image16_source=identity(image16),complete_original_image16_derivation=inherited,
        original_source_helper=identity(parent_raw),complete_guard=identity(guard),
        original_source_physical=parent_facts,guard_physical=guard_facts,
        changed_image16_functions=["f0"],added_functions=["f44"],
        unchanged_image16_function_count=43,complete_source_inverse=True,
        changes=inherited["changes"] + stages + [dict(purpose="append complete exact-name HIA guard",
                                                     source=identity(guard),name="f44")],
        allowed_entry_names=list(ENTRY_NAMES),entry_name_bytes=25,
        only_original_4_byte_entry_guard_replaced=True,
        complete_object_relocation_stack_ABI_and_image_checks_preserved=True,
        input_bytes=32<<20,image_bytes=16<<20,workspace_bytes=32<<20,stack_bytes=8<<20,
        production_Owner_source_or_objects_changed=False,
        original_production_linker_replaced=False,native_executed=False,
        application_qualified=False,full_pytorch_rewrite_complete=False)
    return current, report
