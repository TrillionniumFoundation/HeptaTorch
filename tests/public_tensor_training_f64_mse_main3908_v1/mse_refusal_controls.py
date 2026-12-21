"""Finite NON_NATIVE controls for actual Saved-refusal reader functions.
Only exact extracted Python functions and synthetic prevalidated frame rows run.
This does not execute the complete Owner parser, native code, Torch or tensor math.
"""
import ast
import copy
import traceback
import types

class Check:
    @staticmethod
    def need(value,message):
        if not value:
            raise ValueError(message)

class ModelNativeError(Exception):
    def __init__(self,status,opcodes):
        self.status,self.opcodes=status,tuple(opcodes)
        super().__init__("declared NON_NATIVE refusal")

def function(raw,name,namespace=None):
    text=raw.decode("utf-8")
    tree=ast.parse(text)
    rows=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name==name]
    Check.need(len(rows)==1,"one exact complete SOURCE function "+name)
    source=ast.get_source_segment(text,rows[0])
    environment={} if namespace is None else dict(namespace)
    exec(compile(source,"<NON_NATIVE complete "+name+">","exec",dont_inherit=True,optimize=0),environment)
    return environment[name],source

def fixtures(prefix=False):
    owner="/NON_NATIVE/owner-0"
    frames=[dict(status=0,records=[],commands=[],request={},response={}) for unused in range(2)]
    rows=[]
    for ordinal in (16,17,18):
        first=len(frames)+1
        output,seed=ordinal+100,ordinal+200
        if prefix:
            frames.append(dict(status=0,records=[dict(opcode=41,value=1,payload=b"")],
                commands=[(41,900+ordinal,0,0,0,0,0,0)],request={},response={}))
        frames.append(dict(status=6,records=[],commands=[(57,output,seed,0,0,0,0,0)],
            request=dict(bytes=96,sha256="0"*64),response=dict(bytes=32,sha256="1"*64)))
        locator=lambda handle:dict(owner_root=owner,tensor_identity=str(handle),
            query_first_frame=first-1,query_last_frame=first-1)
        rows.append(dict(ordinal=ordinal,id="declared-"+str(ordinal),
            status="OBSERVED_SAVED_VERSION_ERROR",
            forward=dict(complete_native_wire=locator(output)),
            seed=dict(complete_native_wire=locator(seed)),
            backward_error=dict(native_status=6,native_opcodes=[57],
                complete_native_failure_window=dict(owner_root=owner,
                    first_frame=first,last_frame=len(frames)))))
    return dict(complete_observations=rows),{owner:dict(rows=frames)}

def run(observer_raw,wire_raw,original_reader_raw):
    need=Check.need
    actual,actual_source=function(wire_raw,"_bind_saved_failures")
    parent,parent_source=function(original_reader_raw,"bind_expected_native_error")
    original=types.SimpleNamespace(bind_expected_native_error=parent)
    results=[]
    def trial(label,modify=None,prefix=False,accept=False):
        value,owners=fixtures(prefix)
        if modify is not None:
            modify(value,owners)
        try:
            answer=actual(Check,original,value,owners)
        except (ValueError,KeyError,IndexError,TypeError) as error:
            need(not accept,"unexpected NON_NATIVE refusal "+label)
            results.append(dict(label=label,outcome="REFUSED",error_type=type(error).__name__,message=str(error)))
        else:
            need(accept and len(answer)==3 and [row["ordinal"] for row in answer]==[16,17,18],
                 "missing NON_NATIVE refusal "+label)
            results.append(dict(label=label,outcome="ACCEPTED_SYNTHETIC",complete_result=answer))
    def row(value): return value["complete_observations"][0]
    def last(value,owners):
        e=row(value)["backward_error"]["complete_native_failure_window"]
        return owners[e["owner_root"]]["rows"][e["last_frame"]-1]
    trial("exact-three57",accept=True)
    trial("successful-deferred-release-then57",prefix=True,accept=True)
    trial("other-status6-opcode",lambda v,o:row(v)["backward_error"].update(native_opcodes=[41]))
    trial("raw-opcode-does-not-match-error",lambda v,o:last(v,o).update(commands=[(41,116,216,0,0,0,0,0)]))
    trial("wrong-native-status",lambda v,o:row(v)["backward_error"].update(native_status=5))
    trial("refusal-has-record",lambda v,o:last(v,o).update(records=[dict(opcode=57)]))
    def failed_prefix(v,o):
        e=row(v)["backward_error"]["complete_native_failure_window"]
        o[e["owner_root"]]["rows"][e["first_frame"]-1]["status"]=6
    trial("earlier-window-refusal",failed_prefix,prefix=True)
    trial("wrong-loss-handle",lambda v,o:last(v,o).update(commands=[(57,999,216,0,0,0,0,0)]))
    trial("wrong-seed-handle",lambda v,o:last(v,o).update(commands=[(57,116,999,0,0,0,0,0)]))
    trial("different-retain-graph",lambda v,o:last(v,o).update(commands=[(57,116,216,1,0,0,0,0)]))
    trial("nonzero-trailing-word",lambda v,o:last(v,o).update(commands=[(57,116,216,0,0,0,0,1)]))
    trial("foreign-Owner",lambda v,o:row(v)["seed"]["complete_native_wire"].update(owner_root="/OTHER"))
    trial("seed-window-not-adjacent",lambda v,o:row(v)["seed"]["complete_native_wire"].update(query_last_frame=0))
    trial("missing-final-frame",lambda v,o:row(v)["backward_error"]["complete_native_failure_window"].update(last_frame=999))
    trial("missing-original-case",lambda v,o:v["complete_observations"].pop())
    trial("reordered-original-cases",lambda v,o:v["complete_observations"].reverse())
    text=observer_raw.decode("utf-8");tree=ast.parse(text)
    single=next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=="_single")
    handler=next(node for node in ast.walk(single) if isinstance(node,ast.ExceptHandler))
    statuses=[node.value for node in handler.body if isinstance(node,ast.Assign)
        and any(isinstance(target,ast.Subscript) and isinstance(target.slice,ast.Constant)
                and target.slice.value=="status" for target in node.targets)]
    need(len(statuses)==1,"one actual complete classification expression")
    expression=compile(ast.Expression(statuses[0]),"<NON_NATIVE actual classification>","eval",
                       dont_inherit=True,optimize=0)
    for label,error,expected,status in (
        ("original57",ModelNativeError(6,[57]),"observe_saved_version_error","OBSERVED_SAVED_VERSION_ERROR"),
        ("other-status6",ModelNativeError(6,[41]),"observe_saved_version_error","UNEXPECTED_BACKWARD_ERROR"),
        ("different-status",ModelNativeError(5,[57]),"observe_saved_version_error","UNEXPECTED_BACKWARD_ERROR"),
        ("ordinary-Python-error",ValueError("declared"),"observe_saved_version_error","UNEXPECTED_BACKWARD_ERROR"),
        ("unexpected-Saved-error",ModelNativeError(6,[57]),"observe_forward_and_backward","UNEXPECTED_BACKWARD_ERROR")):
        actual_status=eval(expression,dict(error=error,expected=expected,
            api=types.SimpleNamespace(NativeError=ModelNativeError),
            result=dict(backward_error=dict(native_opcodes=list(getattr(error,"opcodes",()))))))
        need(actual_status==status,"exact actual observer classification "+label)
        results.append(dict(label="classification-"+label,outcome=actual_status))
    describe,describe_source=function(observer_raw,"_error",dict(traceback=traceback))
    for label,error,opcodes in (("native",ModelNativeError(6,[57]),[57]),("ordinary",ValueError("declared"),[])):
        actual_error=describe(error)
        need(actual_error["native_opcodes"]==opcodes,"complete error opcodes "+label)
        results.append(dict(label="error-"+label,outcome="PRESERVED",complete_error=actual_error))
    need(len(results)==23,"complete bounded refusal control population")
    return dict(schema="heptatorch.f64-mse.Saved-wire-controls.v1",
        classification="NON_NATIVE_EXACT_EXTRACTED_FUNCTIONS_SYNTHETIC_PREVALIDATED_FRAMES",
        actual_native=False,actual_Torch=False,actual_complete_Owner_parser=False,
        cases=len(results),all_passed=True,complete_results=results,
        complete_actual_functions=dict(wire=actual_source,original=parent_source,error=describe_source))
