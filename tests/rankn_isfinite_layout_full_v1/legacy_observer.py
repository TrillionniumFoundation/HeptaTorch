"""Retain the complete legacy physical decoder with the exact admitted Owner tags."""
import hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
ORIGINAL=ROOT/'tests/differentiable_view_native_review/native_observer_direct02.py'
ORIGINAL_SHA='1e9c197867cab126ec6022e4316505288ab79e63cccc95fc9ecec02f8c884814'
BEFORE="raw[64:72] in (b'HTVAD002',) and raw[BASE:BASE+8] in (b'HTOVAD02',)"
AFTER="raw[64:72] in (b'HTSINT02',) and raw[BASE:BASE+8] in (b'HTOSIN02',)"
raw=ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA:raise ValueError('complete original legacy physical reader')
text=raw.decode()
if text.count(BEFORE)!=1 or AFTER in text:raise ValueError('one complete header identity binding site')
source=text.replace(BEFORE,AFTER,1)
if source.replace(AFTER,BEFORE,1).encode()!=raw:raise ValueError('every original physical reader byte restores')
scope=dict(__name__='isfinite_legacy_physical_header_binding',__file__=str(Path(__file__).resolve()))
exec(compile(source,str(Path(__file__).with_name('derived-legacy-observer.py')),'exec'),scope)
Memory=scope['Memory']
DERIVATION=dict(original_sha256=ORIGINAL_SHA,derived_sha256=hashlib.sha256(source.encode()).hexdigest(),
    complete_original_source_inverse=True,only_change='exact two existing Owner magic literals on the fully pinned 2544/2547 images',
    physical_tensor_and_all_row_stride_storage_decoders_unchanged=True,before=BEFORE,after=AFTER)
