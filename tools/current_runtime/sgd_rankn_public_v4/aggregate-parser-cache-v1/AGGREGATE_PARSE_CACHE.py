"""Exact-byte memoization of the original aggregate parser, with fresh results.

The caller must load each builder from the supplied complete identical source.
All unit parses still call that builder's original parser.  This object carries
no source/native/Owner qualification and does not cache any admission gate.
"""
import copy
import hashlib
import json

def _canonical(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()

def _pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

class AggregateParseCache:
    def __init__(self,builder_source,limits):
        if type(builder_source) is not bytes:raise TypeError("complete immutable builder bytes required")
        self._builder_source=builder_source
        self._limits=_canonical(limits)
        self._values={}
        self._installed=[]
        self._stats={"aggregate_requests":0,"original_aggregate_calls":0,"aggregate_cache_hits":0,
                     "unit_original_calls":0,"other_uncached_calls":0,"aggregate_failures":0,
                     "fresh_deepcopies_returned":0,"aggregate_events":[],"installed_builders":[]}

    def install(self,module,builder_source,label):
        if type(builder_source) is not bytes or builder_source!=self._builder_source:
            raise AssertionError("complete original builder source differs")
        if _canonical(module.LIMITS)!=self._limits:raise AssertionError("all original limits differ")
        if any(module is m for m in self._installed):raise AssertionError("builder already wrapped")
        original=module.parse_source
        if original.__globals__ is not module.__dict__:raise AssertionError("original parser belongs to another module")
        # These are the original parse_source/signature dependencies. They stay
        # identical within each loaded builder even when a shared cache is hit.
        bindings={name:module.__dict__[name] for name in ("NAME","HEADER","CALL","signature","require","re")}
        self._installed.append(module)
        self._stats["installed_builders"].append({"label":label,"source":_pin(builder_source)})
        def wrapped(raw,unit=False):
            if _canonical(module.LIMITS)!=self._limits:raise AssertionError("original limits changed after install")
            if any(module.__dict__.get(name) is not value for name,value in bindings.items()):
                raise AssertionError("original parser dependency changed after install")
            if unit is not False:
                self._stats["unit_original_calls"]+=1
                return original(raw,unit=unit)
            if type(raw) is not bytes:
                self._stats["other_uncached_calls"]+=1
                return original(raw,unit=unit)
            self._stats["aggregate_requests"]+=1
            event={"builder":label,"input":_pin(raw),"cache_hit":raw in self._values}
            self._stats["aggregate_events"].append(event)
            if raw not in self._values:
                self._stats["original_aggregate_calls"]+=1
                try:value=original(raw,unit=unit)
                except BaseException:
                    self._stats["aggregate_failures"]+=1
                    event["original_parse_failed"]=True
                    raise
                self._values[raw]=copy.deepcopy(value)
            else:self._stats["aggregate_cache_hits"]+=1
            result=copy.deepcopy(self._values[raw])
            self._stats["fresh_deepcopies_returned"]+=1
            return result
        module.parse_source=wrapped
        return wrapped

    def snapshot(self):
        result=copy.deepcopy(self._stats)
        result["cache_entries"]=len(self._values)
        result["cache_key_kind"]="full immutable raw bytes, not length or digest"
        result["all_unit_parses_uncached"]=True
        result["every_successful_aggregate_return_is_deepcopy"]=True
        result["builder_source"]=_pin(self._builder_source)
        result["qualification_granted"]=False
        return result
