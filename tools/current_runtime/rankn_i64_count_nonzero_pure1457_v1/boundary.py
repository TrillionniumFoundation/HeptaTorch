#!/usr/bin/env python3
"""Exact native record population, with an explicitly external H authority."""
from pathlib import Path
def need(ok,message):
    if not ok:raise AssertionError(message)
def bind(record,authority,census,E):
    record=Path(record).absolute();authority=Path(authority).absolute()
    need(record.resolve(strict=True)==record and record.is_dir(),"ordinary exact record root")
    need(authority.resolve(strict=True)==authority and authority.is_file(),"ordinary explicit external authority")
    need(authority!=record and record not in authority.parents,"H authority outside native records")
    need(type(census)is dict,"entire original record census")
    for name,row in census.items():E.inside(record,name);E.validate_file_record(row)
    need("records.json"not in census and "report.json"not in census,"pre-report census excludes self/report")
    names=set(census)|{"records.json","report.json"}
    need(E.file_census(record)==names,"every native artifact exact; no ignored or transport exception")
    return names,dict(schema="heptatorch.argextrema153.external-authority-boundary.v1",
      record_directory=str(record),authority_path=str(authority),native_record_files=len(census),
      out_of_band_H_transport_entries=0,authority_is_native_record=False)
