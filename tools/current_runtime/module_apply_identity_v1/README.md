# Module.apply and Identity construction

Module.apply recursively visits each child, invokes the callback on the current module and returns the same module. Exceptions propagate with the already performed callbacks preserved. Direct shared children follow the existing children() deduplication; a child reached through two separate parents is visited through both parent paths.

Identity accepts unused positional and keyword constructor arguments and returns its input object unchanged.

The two added method ASTs match the retained installed upstream method definitions after removing only docstrings and type annotations. Every existing method AST, every other named top-level AST and the other ten binding modules remain unchanged. The source pins and full inverse check are in change.json; prepare.py records the transformation. Ordinary API smoke observations and their exact invocation are retained in smoke.json. No new Torch oracle or native runtime qualification is claimed for these small Python module API additions.
