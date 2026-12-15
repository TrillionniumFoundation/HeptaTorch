#!/usr/bin/env python3
"""Retain every logical230 test predicate on the exact combined2332 build."""
import argparse
import hashlib
import importlib.util
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT/"tests/rankn_logical_reduce230_v1"
PINS = {
    "native.py":"8832d65d9ff50625ee799f9f740843d880e1bbd702e30fe3e079081cb474800f",
    "replay.py":"e4fdf7dd0b230dc64c9de20d41b124dac08fd075fd0183cbc7477360eafd8b43",
    "final_gate.py":"d6193a66f00255bf6f92d08372d1c7cb3cd82435e0c7fda682cd671cbd763929"
}


def need(ok,message):
    if not ok:
        raise AssertionError(message)


def once(source,before,after):
    need(source.count(before)==1,"one explicit build-binding adaptation")
    return source.replace(before,after,1)


def source(name):
    raw = (ORIGINAL/name).read_bytes()
    need(hashlib.sha256(raw).hexdigest()==PINS[name],"complete unchanged logical230 producer "+name)
    return raw.decode("utf-8")


def execute(name,text):
    result = types.ModuleType("logical230_combined2332_"+name.replace(".","_"))
    result.__file__ = str(ORIGINAL/name)
    sys.modules[result.__name__] = result
    exec(compile(text,str(ORIGINAL/name),"exec"),result.__dict__)
    return result


def native_module():
    original = source("native.py")
    first,last = original.index("def bind_build("),original.index("\ndef bind_reference(")
    before = original[first:last]
    after = once(before,'"heptatorch.rankn-logical230.build.v1"','"heptatorch.rankn-logical231.build.v1"')
    after = once(after,'report["functions"] in (2304,2322)','report["functions"] == 2332')
    after = once(after,'admission["inherited_opcode230_collisions"]','admission["inherited_opcode231_collisions"]')
    old_parent = '''admission["parent"] in ({"bytes":7169806, "sha256":"ed8272fe5c1fd35f5cf494f69305d04eb237660f96dacd5d56c865bb52d3c0b3"},
                                    {"bytes":7205603, "sha256":"1d5ea872f0d76a484ebfbffaec91534f512e6d07fa2b64469ce9439237e83820"})'''
    new_parent = '''admission["parent_functions"] == 2322 and admission["complete_options2317_inverse"]
         and admission["ancestor_options2317"] ==
             {"bytes":7205603, "sha256":"1d5ea872f0d76a484ebfbffaec91534f512e6d07fa2b64469ce9439237e83820"}'''
    after = once(after,old_parent,new_parent)
    candidate = original[:first]+after+original[last:]
    candidate = once(candidate,
        '(Path(__file__).resolve(),HERE/"cases.py",HERE/"replay.py")',
        '(Path(__file__).resolve(),HERE/"cases.py",HERE/"replay.py",*EXTRA_SOURCES)')
    result = execute("native.py",candidate)
    result.EXTRA_SOURCES = (Path(__file__).resolve(),)
    old_bind = result.bind_build

    def complete_bind(directory,binary):
        binding = old_bind(directory,binary)
        import json
        report = json.loads((directory/"report.json").read_bytes())
        compose_process = [row for row in report["processes"] if row["label"]=="compose"]
        need(len(compose_process)==1 and compose_process[0]["exit_code"]==0,
             "one successful complete source composer")
        argv = compose_process[0]["argv"]
        need(argv.count("--parent")==1,"one exact parent source argument")
        parent = Path(argv[argv.index("--parent")+1])
        path = ROOT/"tools/current_runtime/rankn_logical_axes231_v1/compose.py"
        spec = importlib.util.spec_from_file_location("axis231_complete_source_binding",path)
        composer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(composer)
        recomposed,admission = composer.compose(parent)
        need(recomposed==(directory/"native/runtime.hepta").read_bytes()
             and admission==json.loads((directory/"composed/source-admission.json").read_bytes()),
             "complete actual2332 source rederived from exact logical2322/options2317")
        return binding

    result.bind_build = complete_bind
    return result


def program(name):
    if name=="native.py":
        return native_module()
    text = source(name)
    if name=="final_gate.py":
        need(text.count("2322")==4,"exact original final build-profile references")
        text = text.replace("2322","2332")
    result = execute(name,text)
    old_module = result.module
    def load(path,name):
        if Path(path).resolve()==(ORIGINAL/"native.py").resolve():
            return native_module()
        return old_module(path,name)
    result.module = load
    return result


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode",choices=("native","replay","final"),required=True)
    args,remaining = parser.parse_known_args()
    name = {"native":"native.py","replay":"replay.py","final":"final_gate.py"}[args.mode]
    selected = program(name)
    sys.argv = [str(ORIGINAL/name),*remaining]
    selected.main()


if __name__ == "__main__":
    main()
