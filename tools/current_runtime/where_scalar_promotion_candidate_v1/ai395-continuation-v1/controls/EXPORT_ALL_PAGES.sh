#!/bin/bash
set -euo pipefail
where_export_root=/tmp/heptatorch-where-ai395-continuation-cp166-v1
for where_export_label in 15 16 17 18 19 20 21 controls; do
  /usr/bin/python3 -I -S -B "$where_export_root/controls/EXPORT_READBACK_PAGES.py" "$where_export_label"
done
