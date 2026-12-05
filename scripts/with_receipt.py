"""Run one command and keep a gzip receipt: python3 scripts/with_receipt.py <receipt.json.gz> -- <cmd...>"""
import sys

sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

receipt_path, cmd = sys.argv[1], sys.argv[sys.argv.index("--") + 1:]
r = integrity.run_with_receipt(cmd, receipt_path, timeout=1800)
sys.stdout.write(r["stdout"])
sys.stderr.write(r["stderr"])
sys.exit(0 if r["returncode"] == 0 else 1)
