import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from ai_crm.dashboard import main  # noqa: E402

main()
