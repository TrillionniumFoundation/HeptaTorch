#!/usr/bin/env python3
"""Execute the complete counted entry source for the explicit numeric485 successor."""
import importlib.util
from pathlib import Path
_HERE=Path(__file__).resolve().parent
_spec=importlib.util.spec_from_file_location("numeric485_current_dispatch_deriver",_HERE/"derive.py")
SUCCESSOR_DERIVER=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SUCCESSOR_DERIVER)
_body,_proof=SUCCESSOR_DERIVER.derive("entry",_HERE.parents[1])
exec(compile(_body,str(Path(__file__).resolve()),"exec",dont_inherit=True,optimize=0),globals())
