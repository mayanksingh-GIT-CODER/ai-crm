import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from ai_crm.api import app  # noqa: E402

__all__ = ["app"]
