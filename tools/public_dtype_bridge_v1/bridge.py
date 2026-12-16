#!/usr/bin/env python3
"""Explicit transitional Python object bridge to the five pure-HIA dtype exports.

The native library owns argument/status decisions and the complete ScalarType
rules. This host module owns Python objects, exception text, callbacks and mode
stack lifetime. A documented host-assisted CPython call adapter preserves raw
call objects. Neither host component is a qualified all-HIA frontend.
"""
import builtins as _b
import ctypes as _ct
import _ctypes
import hashlib as _hashlib
import importlib.util as _util
import os as _os
from pathlib import Path as _Path
import struct as _struct
import threading as _threading
from types import SimpleNamespace as _Namespace, BuiltinFunctionType as _BuiltinFunction

_ROWS = [[0,"uint8","","Byte"],[1,"int8","","Char"],[2,"int16","short","Short"],[3,"int32","int","Int"],[4,"int64","long","Long"],[5,"float16","half","Half"],[6,"float32","float","Float"],[7,"float64","double","Double"],[8,"complex32","chalf","ComplexHalf"],[9,"complex64","cfloat","ComplexFloat"],[10,"complex128","cdouble","ComplexDouble"],[11,"bool","","Bool"],[12,"qint8","","QInt8"],[13,"quint8","","QUInt8"],[14,"qint32","","QInt32"],[15,"bfloat16","","BFloat16"],[16,"quint4x2","","QUInt4x2"],[17,"quint2x4","","QUInt2x4"],[18,"bits1x8","","Bits1x8"],[19,"bits2x4","","Bits2x4"],[20,"bits4x2","","Bits4x2"],[21,"bits8","","Bits8"],[22,"bits16","","Bits16"],[23,"float8_e5m2","","Float8_e5m2"],[24,"float8_e4m3fn","","Float8_e4m3fn"],[25,"float8_e5m2fnuz","","Float8_e5m2fnuz"],[26,"float8_e4m3fnuz","","Float8_e4m3fnuz"],[27,"uint16","","UInt16"],[28,"uint32","","UInt32"],[29,"uint64","","UInt64"],[30,"uint1","bit","UInt1"],[31,"uint2","","UInt2"],[32,"uint3","","UInt3"],[33,"uint4","","UInt4"],[34,"uint5","","UInt5"],[35,"uint6","","UInt6"],[36,"uint7","","UInt7"],[37,"int1","","Int1"],[38,"int2","","Int2"],[39,"int3","","Int3"],[40,"int4","","Int4"],[41,"int5","","Int5"],[42,"int6","","Int6"],[43,"int7","","Int7"],[44,"float8_e8m0fnu","","Float8_e8m0fnu"],[45,"float4_e2m1fn_x2","","Float4_e2m1fn_x2"],[46,"bcomplex32","","BComplex32"]]
_SYMBOLS = ("heptatorch_can_cast","heptatorch_promote_types","heptatorch_dtype_bind",
            "heptatorch_dtype_keyword","heptatorch_dtype_finish")
_ARITIES = (2,2,7,2,3)
_MISSING = object()
_U64 = (1 << 64)-1
_TLS = _threading.local()


class _DTypeMeta(type):
    def __call__(cls,*args,**kwargs):
        raise TypeError("cannot create 'torch.dtype' instances")


class dtype(metaclass=_DTypeMeta):
    __slots__ = ()
    __module__ = "torch"
    def __init_subclass__(cls,**kwargs):
        raise TypeError("type 'torch.dtype' is not an acceptable base type")
    def __repr__(self):
        return "torch."+_ROWS[_IDS[id(self)]][1]
    def __reduce__(self):
        return _ROWS[_IDS[id(self)]][1]


_VALUES = tuple(object.__new__(dtype) for _row in _ROWS)
_IDS = {id(value):index for index,value in enumerate(_VALUES)}


def _stack():
    if not hasattr(_TLS,"modes"):
        _TLS.modes = []
        _TLS.disabled = 0
    return _TLS.modes


class TorchFunctionMode:
    def __enter__(self):
        _stack().append(self)
        return self
    def __exit__(self,exc_type,exc_value,traceback):
        modes = _stack()
        if not modes or modes[-1] is not self:
            raise RuntimeError("HeptaTorch dtype mode stack exited out of order")
        modes.pop()
        return False
    def __torch_function__(self,func,types,args=(),kwargs=None):
        return func(*args,**(kwargs or {}))


class DisableTorchFunction:
    def __enter__(self):
        _stack()
        self._previous = _TLS.disabled
        _TLS.disabled += 1
        return self
    def __exit__(self,exc_type,exc_value,traceback):
        _TLS.disabled = self._previous
        return False


class _Native:
    def __init__(self,path,expected_sha256,trace):
        path = _Path(path).resolve(strict=True)
        before = path.stat()
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")
        if not path.is_file() or any(getattr(before,k)!=getattr(after,k) for k in fields):
            raise RuntimeError("unstable whole HIA shared library")
        digest = _hashlib.sha256(raw).hexdigest()
        if expected_sha256 is not None and digest != expected_sha256:
            raise RuntimeError("whole HIA shared library identity mismatch")
        self.path,self.sha256,self.bytes = str(path),digest,len(raw)
        self._library = _ct.CDLL(str(path),mode=_os.RTLD_LOCAL|_os.RTLD_NOW)
        self._functions = []
        self._trace = None
        try:
            for name,arity in zip(_SYMBOLS,_ARITIES):
                function = getattr(self._library,name)
                function.argtypes = [_ct.c_uint64]*arity
                function.restype = _ct.c_uint64
                self._functions.append(function)
            self._trace_path = str(_Path(trace).absolute()) if trace is not None else None
            self._trace = open(self._trace_path,"xb") if trace is not None else None
        except BaseException:
            self._functions = []
            _ctypes.dlclose(self._library._handle)
            self._library._handle = 0
            raise
        self._lock = _threading.Lock()
        self._case,self._index = _U64,0
        self._counts = [0]*5
        self._closed = False
    def case(self,index):
        if _b.type(index) is not _b.int or not 0 <= index < 30186:
            raise ValueError("exact frozen public-call case index")
        self._case = index
    def call(self,symbol,*args):
        if _b.type(symbol) is not _b.int or not 0 <= symbol < 5 or len(args) != _ARITIES[symbol]:
            raise RuntimeError("complete native public argument signature")
        if any(_b.type(value) is not _b.int or not 0 <= value <= _U64 for value in args):
            raise RuntimeError("native public argument is not a complete u64")
        with self._lock:
            if self._closed:
                raise RuntimeError("closed HIA dtype library")
            result = self._functions[symbol](*args)
            if _b.type(result) is not _b.int or not 0 <= result <= _U64:
                raise RuntimeError("native dtype return is not a complete u64")
            if self._trace is not None:
                self._trace.write(_struct.pack("<11Q",self._case,self._index,symbol,
                    *(args+(0,)*(7-len(args))),result))
            self._counts[symbol] += 1
            self._index += 1
            return result
    def close(self):
        with self._lock:
            if self._closed:
                raise RuntimeError("HIA dtype library closed twice")
            if self._trace is not None:
                self._trace.flush()
                _os.fsync(self._trace.fileno())
                self._trace.close()
            handle = self._library._handle
            self._functions = []
            _ctypes.dlclose(handle)
            self._library._handle = 0
            self._closed = True
            return dict(actual_native_calls=self._index,by_export=dict(zip(_SYMBOLS,self._counts)),
                        library=self.path,library_sha256=self.sha256,trace=self._trace_path,
                        actual_dlopen_calls=1,actual_dlclose_calls=1,actual_dlsym_export_calls=5)


def _classify(value,overloaded):
    if value is _MISSING:
        return 130
    found = _IDS.get(id(value))
    if found is not None and value is _VALUES[found]:
        return found
    for number,kind in ((64,_b.int),(65,_b.float),(66,_b.bool),(67,_b.complex)):
        if value is kind:
            return number
    _stack()
    if not _TLS.disabled and getattr(value,"__torch_function__",_MISSING) is not _MISSING:
        kind = _b.type(value)
        if all(_b.type(previous) is not kind for previous in overloaded):
            at = len(overloaded)
            for index,previous in enumerate(overloaded):
                if issubclass(kind,_b.type(previous)):
                    at = index
                    break
            overloaded.insert(at,value)
        return 129
    return 128


def _type_name(value):
    kind = _b.type(value)
    if value is dtype:
        return "type"
    if kind is dtype:
        return "torch.dtype"
    return kind.__name__


def _parse_error(name,code,npos,names,left,right,key):
    if code == 16:
        message = name+"() takes 2 positional arguments but "+str(npos)+" were given"
    elif code == 17:
        message = name+'() missing 2 required positional argument: "'+names[0]+'", "'+names[1]+'"'
    elif code == 18:
        message = name+'() missing 1 required positional arguments: "'+names[1]+'"'
    elif code in (19,20,21,22):
        which = 0 if code in (19,20) else 1
        value = left if which == 0 else right
        position = " (position "+str(which+1)+")" if code in (19,21) else ""
        message = name+"(): argument '"+names[which]+"'"+position+" must be torch.dtype, not "+_type_name(value)
    elif code in (23,24):
        message = name+"() got multiple values for argument '"+names[code-23]+"'"
    elif code == 25:
        message = name+"() got an unexpected keyword argument '"+key+"'"
    elif code == 26:
        message = "keywords must be strings"
    else:
        raise RuntimeError("invalid native HIA public-argument status "+str(code))
    raise TypeError(message)


def _promotion_error(code,left,right):
    a,b = _ROWS[left][3],_ROWS[right][3]
    if code == 2:
        message = ("promoteTypes with quantized numbers is not handled yet; figure out what "
                   "the correct rules should be, offending types: "+a+" "+b)
    elif code == 3:
        message = "Promotion from "+a+" and "+b+" is unsupported."
    elif code == 4:
        message = "Promotion for Float8 Types is not supported, attempted to promote "+a+" and "+b
    elif code == 5:
        message = "Promotion for uint16, uint32, uint64 types is not supported, attempted to promote "+a+" and "+b
    elif code in (6,7):
        side = "a" if code == 6 else "b"
        # Preserve the true native assertion side without inventing a wheel's
        # source build pathname or claiming byte-identical internal diagnostics.
        message = ("ix_"+side+" != -1 INTERNAL ASSERT FAILED at HeptaTorch HIA dtype rules; "
                   "the input has no promotion-table index.")
    else:
        raise RuntimeError("invalid native HIA promotion status "+str(code))
    raise RuntimeError(message)


def _dispatch(function,args,kwargs,overloaded):
    kinds = tuple(_b.type(value) for value in overloaded)
    modes = _stack()
    mode = None
    result = NotImplemented
    if modes and not _TLS.disabled:
        mode = modes.pop()
        try:
            method = getattr(mode,"__torch_function__")
            if getattr(method,"__self__",None) is not mode:
                raise RuntimeError("Defining your mode's "+chr(96)+"__torch_function__"+chr(96)
                    +" as a classmethod is not supported, please make it a plain method")
            result = method(function,kinds,args,kwargs)
        finally:
            modes.append(mode)
        if result is not NotImplemented:
            return result
    for value in overloaded:
        result = getattr(value,"__torch_function__")(function,kinds,args,kwargs)
        if result is not NotImplemented:
            return result
    message = ("Multiple dispatch failed for 'torch."+function.__name__
               +"'; all __torch_function__ handlers returned NotImplemented:\n\n")
    if mode is not None:
        message += "  - mode object "+repr(mode)+"\n"
    for kind in kinds:
        message += "  - tensor subclass "+repr(kind)+"\n"
    message += "\nFor more information, try re-running with TORCH_LOGS=not_implemented"
    raise TypeError(message)


def _entry(native,api,function,args,kwargs):
    names = ("from_","to") if api == 0 else ("type1","type2")
    npos,nkw = len(args),len(kwargs)
    # This first real native call rejects excessive arity before any object
    # classification, descriptor access, or lookup of the second argument.
    word = native.call(2,api,npos,nkw,130,130,130,130)
    if word >> 32 != 17:
        _parse_error(function.__name__,word>>32,npos,names,_MISSING,_MISSING,None)
    left = args[0] if npos else kwargs.get(names[0],_MISSING)
    overloaded = []
    left_tag = _classify(left,overloaded)
    word = native.call(2,api,npos,nkw,left_tag if npos else 130,130,
                       left_tag if not npos else 130,130)
    if word >> 32 != 18:
        _parse_error(function.__name__,word>>32,npos,names,left,_MISSING,None)
    right = args[1] if npos == 2 else kwargs.get(names[1],_MISSING)
    right_tag = _classify(right,overloaded)
    bound = native.call(2,api,npos,nkw,left_tag if npos else 130,
        right_tag if npos == 2 else 130,left_tag if not npos else 130,right_tag if npos < 2 else 130)
    if bound >> 32 not in (0,8):
        _parse_error(function.__name__,bound>>32,npos,names,left,right,None)
    keyword_error,key = 0,None
    if bound >> 32 == 8:
        for key in kwargs:
            kind = 4 if not isinstance(key,_b.str) else 1 if key == names[0] else 2 if key == names[1] else 3
            keyword_error = native.call(3,npos,kind)
            if keyword_error:
                break
    _stack()
    enabled = _b.int(bool(_TLS.modes) and not _TLS.disabled)
    result = native.call(4,bound,keyword_error,enabled)
    code,value = result >> 32,result & 0xffffffff
    if code == 9:
        if value != bound & 0xffffffff:
            raise RuntimeError("native callback record changed after parsing")
        return _dispatch(function,args,kwargs,overloaded)
    if code in (16,17,18,19,20,21,22,23,24,25,26):
        _parse_error(function.__name__,code,npos,names,left,right,key)
    if code:
        if api != 1 or code not in (2,3,4,5,6,7) or value:
            raise RuntimeError("invalid complete native public dtype result")
        _promotion_error(code,bound & 255,(bound>>8)&255)
    if api == 0:
        if value not in (0,1):
            raise RuntimeError("native can_cast returned a nonboolean")
        return _b.bool(value)
    if not 0 <= value < 47:
        raise RuntimeError("native promotion returned an invalid public dtype")
    return _VALUES[value]


def _load_call_adapter(path,expected_sha256):
    path = _Path(path).resolve(strict=True)
    before = path.stat()
    raw = path.read_bytes()
    fields = ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")
    if not path.is_file() or _hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise RuntimeError("whole host-assisted CPython call adapter identity mismatch")
    specification = _util.spec_from_file_location("_heptatorch_dtype_call_adapter",path)
    if specification is None or specification.loader is None:
        raise RuntimeError("documented CPython extension loader required")
    adapter = _util.module_from_spec(specification)
    specification.loader.exec_module(adapter)
    after = path.stat()
    if (any(getattr(before,key) != getattr(after,key) for key in fields)
            or path.read_bytes() != raw or adapter.API_VERSION != 1
            or adapter.CALL_CONVENTION != "METH_VARARGS|METH_KEYWORDS"):
        raise RuntimeError("complete host call adapter changed during ordinary extension loading")
    return adapter,dict(path=str(path),bytes=len(raw),sha256=expected_sha256,
        API_version=1,calling_convention=adapter.CALL_CONVENTION,
        documented_CPython_Limited_API=True,host_assisted_C_API_infrastructure=True,
        raw_call_objects_forwarded_positionally=True,native_dtype_decisions_in_adapter=False,
        pure_HIA_CPython_frontend_qualified=False)


def load(library,*,call_adapter,call_adapter_sha256,sha256=None,trace=None):
    """Load the HIA library and explicit host call adapter for the bounded namespace."""
    adapter,adapter_identity = _load_call_adapter(call_adapter,call_adapter_sha256)
    native = _Native(library,sha256,trace)
    try:
        namespace = _Namespace(dtype=dtype,_native=native,
            overrides=_Namespace(TorchFunctionMode=TorchFunctionMode),
            _C=_Namespace(DisableTorchFunction=DisableTorchFunction),
            _call_adapter=adapter,_call_adapter_identity=adapter_identity)
        for number,primary,alias,enum_name in _ROWS:
            setattr(namespace,primary,_VALUES[number])
            if alias:
                setattr(namespace,alias,_VALUES[number])
        context = adapter.bind(_entry,native)
        namespace._call_context = context
        for name in ("can_cast","promote_types"):
            function = getattr(context,name)
            if (type(function) is not _BuiltinFunction or function.__name__ != name
                    or function.__qualname__ != name or function.__module__ != "torch"):
                raise RuntimeError("documented builtin call adapter has the exact bounded public name")
            setattr(namespace,name,function)
        return namespace
    except BaseException:
        native.close()
        raise
