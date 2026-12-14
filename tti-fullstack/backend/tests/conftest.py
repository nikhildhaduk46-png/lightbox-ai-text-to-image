import os
import sys
import tempfile
from pathlib import Path

os.environ["OUTPUT_DIR"] = tempfile.mkdtemp(prefix="tti_test_")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
