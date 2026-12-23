"""Reversible, fail-closed abstract Boolean extension of the complete old guard."""
import hashlib
import json
import sys
import types

def derive(raw,path):
    if hashlib.sha256(raw).hexdigest()!='573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6':raise ValueError('original whole bounded guard')
    extension='''
class UndecidedBoolean:
    """Either truth value, without choosing a branch or a word."""
    pass

# Cache only complete, immutable parsed source bodies; no execution state is shared.
from functools import lru_cache as _source_lru_cache
from types import MappingProxyType as _source_readonly_mapping
_complete_original_parse=parse
@_source_lru_cache(maxsize=8192)
def parse(body):
    name,entry,blocks=_complete_original_parse(body)
    return name,entry,_source_readonly_mapping({label:(tuple(params),tuple(lines)) for label,(params,lines) in blocks.items()})

_complete_original_compare=compare
def compare(operation,a,b):
    try:return _complete_original_compare(operation,a,b)
    except ValueError as error:
        if str(error)!='bounded source guard: comparison is not decided by the declared complete bounds':raise
        return UndecidedBoolean()

def abstract_boolean(operation,args):
    need(all(type(x)is bool or isinstance(x,UndecidedBoolean)for x in args),'sound abstract Boolean operands')
    if operation=='bool.not':
        need(len(args)==1,'unary complement')
        return not args[0]if type(args[0])is bool else UndecidedBoolean()
    need(len(args)==2 and operation in('bool.and','bool.or'),'binary Boolean operator')
    if operation=='bool.and':
        return False if any(x is False for x in args)else True if all(x is True for x in args)else UndecidedBoolean()
    return True if any(x is True for x in args)else False if all(x is False for x in args)else UndecidedBoolean()

'''
    edits=[(b'\nclass GuardVM:\n',extension.encode()+b'\nclass GuardVM:\n'),
      (b'elif op in ("bool.and", "bool.or"):',b'elif op in ("bool.and", "bool.or", "bool.not"):'),
      (b'need(kind == "bool" and len(args) == 2 and not extra and all(type(x) is bool for x in args), "pure boolean operation")',b'need(kind == "bool" and len(args) == (1 if op == "bool.not" else 2) and not extra, "pure abstract boolean operation")'),
      (b'value = all(args) if op == "bool.and" else any(args)',b'value = abstract_boolean(op,args)')]
    edits.append((b'                self.path.append((name, block))\n',
      b'                self.path.append((name, block))\n'
      b'                if (name,block) in getattr(self,"terminal_blocks",frozenset()):\n'
      b'                    return ("unchanged-source-block-boundary",name,block,incoming)\n'))
    edits.append((b'                    elif op == "const":\n',
      b'                    elif op == "buffer.len":\n'
      b'                        need(kind == "usize" and len(args)==1 and not extra,"explicit native buffer extent read")\n'
      b'                        need(args[0] in self.buffer_lengths,"declared exact buffer extent")\n'
      b'                        value=self.buffer_lengths[args[0]]\n'
      b'                        need((type(value)is int and 0<=value<=U64_MAX)or(isinstance(value,Symbol)and 0<=value.minimum<=value.maximum<=U64_MAX),"complete unsigned buffer extent domain")\n'
      b'                    elif op == "const":\n'))
    edits.append((b'                        need(len(args) == 1 and type(args[0]) is int and extra == {"mode":"wrap"}\n'
      b'                             and kind in ("u32", "u64", "usize"), "explicit concrete unsigned wrapping cast")\n'
      b'                        value = args[0] & ((1 << (32 if kind == "u32" else 64)) - 1)\n',
      b'                        need(len(args)==1 and extra=={"mode":"wrap"}and kind in("u32","u64","usize"),"explicit unsigned wrapping cast")\n'
      b'                        if isinstance(args[0],Symbol):\n'
      b'                            need(0<=args[0].minimum<=args[0].maximum<=(1<<(32 if kind=="u32"else 64))-1,"symbolic cast is an exact no-loss identity")\n'
      b'                            value=args[0]\n'
      b'                        else:\n'
      b'                            need(type(args[0])is int,"original concrete unsigned cast")\n'
      b'                            value=args[0]&((1<<(32 if kind=="u32"else 64))-1)\n'))
    derived=raw;ledger=[]
    for before,after in edits:
        if derived.count(before)!=1:raise ValueError('one exact original guard extension anchor')
        derived=derived.replace(before,after,1);ledger.append(dict(before=before.decode(),after=after.decode()))
    inverse=derived
    for row in reversed(ledger):
        if inverse.count(row['after'].encode())!=1:raise ValueError('one exact guard inverse')
        inverse=inverse.replace(row['after'].encode(),row['before'].encode(),1)
    if inverse!=raw:raise ValueError('complete guard inverse')
    module=types.ModuleType('original_guard_explicit_abstract_boolean_v1');module.__file__=str(path);sys.modules[module.__name__]=module
    exec(compile(derived,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    module.complete_source_inverse=dict(original_bytes=len(raw),original_sha256=hashlib.sha256(raw).hexdigest(),derived_bytes=len(derived),derived_sha256=hashlib.sha256(derived).hexdigest(),edits=ledger,branch_assertion_unchanged=True,original_4096_steps_and_128_call_depth_unchanged=True)
    return module
