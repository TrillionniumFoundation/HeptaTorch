"""Explicit whole-source loader changes above fixed, retained prior layers."""
import ast
import hashlib
import json

RULES = json.loads(r'''{
  "support-original": {
    "basis": {
      "bytes": 13960,
      "sha256": "884109d75ff7733bf27cb8fdcf8fc7938127dbb0bb2aa9935ef05b0ced69509d"
    },
    "basis_file": "basis/support-original.py",
    "intermediate": {
      "bytes": 13960,
      "sha256": "884109d75ff7733bf27cb8fdcf8fc7938127dbb0bb2aa9935ef05b0ced69509d"
    },
    "prior_edits": [],
    "edits": [
      {
        "before": "    exec(compile(raw,str(path),\"exec\",dont_inherit=True,optimize=0),result.__dict__)\n",
        "after": "    _explicit_dense_loader.execute(raw, path, result.__dict__)\n"
      }
    ],
    "changed_functions": [
      "load"
    ]
  },
  "support-e891": {
    "basis": {
      "bytes": 13960,
      "sha256": "dd1120d4c215977fa817f37e9d1d229bc66e2ad0cf439d179f15d3d60d02e81f"
    },
    "basis_file": "basis/support-e891.py",
    "intermediate": {
      "bytes": 13960,
      "sha256": "dd1120d4c215977fa817f37e9d1d229bc66e2ad0cf439d179f15d3d60d02e81f"
    },
    "prior_edits": [],
    "edits": [
      {
        "before": "    exec(compile(raw,str(path),\"exec\",dont_inherit=True,optimize=0),result.__dict__)\n",
        "after": "    _explicit_dense_loader.execute(raw, path, result.__dict__)\n"
      }
    ],
    "changed_functions": [
      "load"
    ]
  },
  "support-factory": {
    "basis": {
      "bytes": 13961,
      "sha256": "686ce5db22af95e935bb1d5b62c538077ff641b0c7b193043dc0a430913d9b65"
    },
    "basis_file": "basis/support-factory.py",
    "intermediate": {
      "bytes": 13961,
      "sha256": "686ce5db22af95e935bb1d5b62c538077ff641b0c7b193043dc0a430913d9b65"
    },
    "prior_edits": [],
    "edits": [
      {
        "before": "    exec(compile(raw,str(path),\"exec\",dont_inherit=True,optimize=0),result.__dict__)\n",
        "after": "    _explicit_dense_loader.execute(raw, path, result.__dict__)\n"
      }
    ],
    "changed_functions": [
      "load"
    ]
  },
  "support-noalias": {
    "basis": {
      "bytes": 13976,
      "sha256": "4c6d3a590fd5909771e1cf83380b9bd31a7984b51e644508f07e219f0af666bb"
    },
    "basis_file": "basis/support-noalias.py",
    "intermediate": {
      "bytes": 13976,
      "sha256": "4c6d3a590fd5909771e1cf83380b9bd31a7984b51e644508f07e219f0af666bb"
    },
    "prior_edits": [],
    "edits": [
      {
        "before": "    exec(compile(raw,str(path),\"exec\",dont_inherit=True,optimize=0),result.__dict__)\n",
        "after": "    _explicit_dense_loader.execute(raw, path, result.__dict__)\n"
      }
    ],
    "changed_functions": [
      "load"
    ]
  },
  "dense-partition": {
    "basis": {
      "bytes": 7800,
      "sha256": "b82846dd36ffb9d6891e6da69fd97288efcbe11706a5f69f86f8f381ca5b5da9"
    },
    "basis_file": "basis/dense-partition.py",
    "intermediate": {
      "bytes": 7800,
      "sha256": "b82846dd36ffb9d6891e6da69fd97288efcbe11706a5f69f86f8f381ca5b5da9"
    },
    "prior_edits": [],
    "edits": [
      {
        "before": "spec.loader.exec_module(build)\n",
        "after": "spec.loader.exec_module(build); _explicit_dense_loader.install_after_original_import(spec, build)\n"
      }
    ],
    "changed_functions": []
  },
  "parent-common": {
    "basis": {
      "bytes": 5177,
      "sha256": "ac4e5ed550f44f96cdec4455d88dc1181475336a6ed244ad1d98b356a56a24eb"
    },
    "basis_file": "basis/parent-common.py",
    "intermediate": {
      "bytes": 5177,
      "sha256": "ac4e5ed550f44f96cdec4455d88dc1181475336a6ed244ad1d98b356a56a24eb"
    },
    "prior_edits": [],
    "edits": [
      {
        "before": "    exec(compile(raw,str(path),'exec'),value.__dict__)\n",
        "after": "    _explicit_dense_loader.execute(raw, path, value.__dict__, compile_defaults=True)\n"
      }
    ],
    "changed_functions": [
      "module"
    ]
  },
  "parent-custody": {
    "basis": {
      "bytes": 6107,
      "sha256": "901d687e8a4a3497fad72facb038eae0d049c83ff2eaf191a9811e1dde609917"
    },
    "basis_file": "basis/parent-custody.py",
    "intermediate": {
      "bytes": 6173,
      "sha256": "d3ff56122591244a89c4e0e6d7c0e06858fba209087d38eb7d6da891a96cb98c"
    },
    "prior_edits": [
      {
        "before": "    if expected is not None:\n",
        "after": "    raw_pin = None\n    if expected is not None:\n",
        "offset": 2735
      },
      {
        "before": "same(pin(raw), {name: expected[name]",
        "after": "same((raw_pin := pin(raw)), {name: expected[name]",
        "offset": 2831
      },
      {
        "before": "return raw, dict(path=str(path), **pin(raw), mode=",
        "after": "return raw, dict(path=str(path), **(pin(raw) if raw_pin is None else raw_pin), mode=",
        "offset": 3066
      }
    ],
    "edits": [
      {
        "before": "    exec(compile(raw, str(path), \"exec\", dont_inherit=True, optimize=0), module.__dict__)\n",
        "after": "    _explicit_dense_loader.execute(raw, path, module.__dict__)\n"
      }
    ],
    "changed_functions": [
      "load"
    ]
  },
  "cold-custody": {
    "basis": {
      "bytes": 10024,
      "sha256": "de22210b15363e479b65242bcc471a7c73915b6e341a4d40b2b076db373f7e45"
    },
    "basis_file": "basis/cold-custody.py",
    "intermediate": {
      "bytes": 10090,
      "sha256": "1e6e5011ad94bb2df986ecf8f7dfe27ced397c303d35d31a3b2c4a595b680803"
    },
    "prior_edits": [
      {
        "before": "    if expected is not None:\n",
        "after": "    raw_pin = None\n    if expected is not None:\n",
        "offset": 6478
      },
      {
        "before": "same(pin(raw), {name: expected[name]",
        "after": "same((raw_pin := pin(raw)), {name: expected[name]",
        "offset": 6574
      },
      {
        "before": "return raw, dict(path=str(path), **pin(raw), mode=",
        "after": "return raw, dict(path=str(path), **(pin(raw) if raw_pin is None else raw_pin), mode=",
        "offset": 6809
      }
    ],
    "edits": [
      {
        "before": "    exec(compile(raw, str(path), \"exec\", dont_inherit=True, optimize=0), module.__dict__)\n",
        "after": "    _explicit_dense_loader.execute(raw, path, module.__dict__)\n"
      }
    ],
    "changed_functions": [
      "load"
    ]
  }
}''')

def need(ok,message):
    if not ok:raise AssertionError("fixed dense loader: "+message)

def pin(raw):
    need(type(raw) is bytes,"whole immutable source bytes")
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def functions(raw):
    lines=raw.splitlines(keepends=True);tree=ast.parse(raw)
    nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
    need(len(nodes)==len({n.name for n in nodes}),"unique complete functions")
    return {n.name:b"".join(lines[n.lineno-1:n.end_lineno]) for n in nodes}

def locations(raw):
    return [(n.name,n.lineno,n.end_lineno) for n in ast.parse(raw).body
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]

def apply(raw,edits,phase):
    current=raw;rows=[]
    for edit in edits:
        before,after=edit["before"].encode(),edit["after"].encode()
        need(before and current.count(before)==1,"unique "+phase+" whole literal")
        at=current.index(before)
        if "offset" in edit:need(at==edit["offset"],"fixed prior offset")
        rows.append(dict(phase=phase,offset=at,before=before.decode(),after=after.decode()))
        current=current[:at]+after+current[at+len(before):]
    return current,rows

def restore(raw,rows):
    current=raw
    for row in reversed(rows):
        at=row["offset"];before=row["before"].encode();after=row["after"].encode()
        need(type(at) is int and at>=0 and current[at:at+len(after)]==after,"full inverse current span")
        current=current[:at]+before+current[at+len(after):]
    return current

def derive(raw,role):
    need(type(role) is str and role in RULES,"one fixed complete loader role")
    rule=RULES[role]
    need(pin(raw)==rule["basis"],"complete original loader source "+role)
    need(b"_explicit_dense_loader" not in raw,"separate explicit loader capability")
    intermediate,prior=apply(raw,rule["prior_edits"],"retained-read-once")
    need(pin(intermediate)==rule["intermediate"],"complete existing read-once intermediate")
    if prior:
        left,right=functions(raw),functions(intermediate)
        need(list(left)==list(right) and [n for n in left if left[n]!=right[n]]==["read"],
             "only the already declared read pin reuse precedes this layer")
    candidate,edits=apply(intermediate,rule["edits"],"dense-loader")
    need(all(row["before"].count("\n")==row["after"].count("\n")==1 for row in edits),
         "one physical line for every new loader substitution")
    need(restore(candidate,edits)==intermediate and restore(candidate,prior+edits)==raw,
         "whole intermediate and complete original inverse")
    left,right=functions(intermediate),functions(candidate)
    need(list(left)==list(right),"all original functions and order")
    changed=[n for n in left if left[n]!=right[n]]
    need(changed==rule["changed_functions"],"only the declared loader function changes")
    need(locations(intermediate)==locations(candidate)
         and intermediate.count(b"\n")==candidate.count(b"\n"),"all prior physical lines retained")
    compile(candidate,"explicit-dense-loader-source-only","exec",dont_inherit=True,optimize=0)
    return candidate,dict(schema="heptatorch.noalias3485.dense-loader-source-inverse.v1",
        status="PASS_FIXED_LOADER_SOURCE_INVERSE_ONLY",role=role,basis=pin(raw),
        retained_intermediate=pin(intermediate),candidate=pin(candidate),prior_edits=prior,
        loader_edits=edits,complete_original_inverse=pin(restore(candidate,prior+edits)),
        changed_functions_from_intermediate=changed,all_prior_function_locations=locations(intermediate),
        unchanged_functions_from_intermediate={n:pin(v) for n,v in left.items() if n not in changed},
        all_new_edits_one_physical_line=True,original_physical_read_and_census_bodies_retained=True,
        retained_read_once_layer=bool(prior),entire_original_SourceFileLoader_call_retained=role=="dense-partition",
        explicit_new_capability="_explicit_dense_loader",compiler_executed=False,native_executed=False,
        Torch_executed=False,full_reader_executed=False,performance_qualified=False,runtime_qualified=False)

def inverse(candidate,original,role):
    expected,proof=derive(original,role)
    need(type(candidate) is bytes and candidate==expected,"entire fixed derived loader")
    result=restore(candidate,proof["prior_edits"]+proof["loader_edits"])
    need(result==original,"complete original loader restored")
    return result,proof
