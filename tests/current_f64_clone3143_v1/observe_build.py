"""Only freeze a profile after both entire actual3143 cold trees pass"""
import hashlib as _hashlib
import json as _json
from pathlib import Path as _Path
import sys as _sys
_sys.path.insert(0,str(_Path(__file__).resolve().parent))
import derive as _derive
_ROOT=_Path(__file__).resolve().parents[2]
_ORIGINAL=_ROOT/'tests/unified3131_sgd_saved_v1/observe_build.py'
_raw=_ORIGINAL.read_bytes()
if _derive.pin(_raw)!={'bytes': 2893, 'sha256': '329ce69a3c97c547c1fd9a152b3ed10400d423d87643be651cf1471a571ce622'}:raise ValueError("entire frozen original source")
_edits=_json.loads('[["heptatorch.unified3131.sgd-saved.observed-paired-cold.v1","heptatorch.current3143.complete-clone.observed-paired-cold.v1",1]]')
_effective,_proof=_derive.apply(_raw,_edits,'Only freeze a profile after both entire actual3143 cold trees pass')
if _derive.pin(_effective.encode())!={'bytes': 2898, 'sha256': '7b839670dc3b63d9bf3f83c8efd627ff2386730d5fad81952ed23cb905b70078'} or _ORIGINAL.read_bytes()!=_raw:raise ValueError("whole source before/after and full inverse")
SOURCE_DERIVATION=_proof
exec(compile(_effective,str(_ORIGINAL)+":current3143-whole-inverse","exec",dont_inherit=True,optimize=0),globals())
