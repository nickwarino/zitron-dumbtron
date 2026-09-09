"""Rebuild research indexes and reconciled coverage from saved evidence; no network."""
import subprocess
import sys
from pathlib import Path
scripts=Path(__file__).resolve().parent
for name in ('merge_archive_index.py','build_catalog.py','build_reposts.py','build_topic_index.py','build_recovery_status.py'):
    subprocess.run([sys.executable,str(scripts/name)],check=True)
