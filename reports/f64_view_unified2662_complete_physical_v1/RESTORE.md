# Restore the complete view1124 evidence

Keep manifest.json and every complete-cas.tar.xz.part-* file in one package directory. Run:

```sh
python3 -I -S -B restore-portable.py --package /absolute/package --output /absolute/new-output
```

The portable reader restores all 19,688 original files and modes, verifies every complete content digest, reconstructs the native/pure report joins, and requires no access to the original execution roots. Root tested this with an audit hook forbidding every original-root read; no forbidden reads occurred. The archive and original successful native/pure reports were unchanged.

On the original execution machine, add --compare-current-originals to compare every restored byte and mode against the still-present original files. The original restore.py retains the earlier mandatory original-file comparison. The four complete counted source changes that add the portable option are retained in portable-reader-inverse.json.

These commands restore captured evidence. They do not execute PyTorch, the HIA binary or the compiler, and do not reconstruct unavailable intermediate Owner endpoints or qualify other images. External installed wheels and parent build lineages are identified by the original inventories and stored separately.
