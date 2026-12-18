#!/usr/bin/env python3
"""Resolve native-build paths before child phases change their working directory."""
import argparse
import os
from pathlib import Path
import sys

PATH_OPTIONS = ("source-work", "parent", "builder", "compiler", "linker", "supervisor", "output")

def main():
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError("invoke Python -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--driver", type=Path, required=True)
    for name in PATH_OPTIONS:
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    driver = args.driver.resolve(strict=True)
    if not driver.is_file():
        raise ValueError("native builder must be a regular Python file")
    argv = [sys.executable, "-I", "-S", "-B", str(driver)]
    for name in PATH_OPTIONS:
        argv.extend(("--" + name, str(getattr(args, name.replace("-", "_")).resolve())))
    os.execv(sys.executable, argv)

if __name__ == "__main__":
    main()
