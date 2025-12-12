import os
import sys
from pathlib import Path

import uvicorn


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    data_dir = base_dir / "data"
    src_dir = base_dir / "src"

    # Ensure data directory exists
    data_dir.mkdir(exist_ok=True)

    # Ensure src is in sys.path and PYTHONPATH
    if src_dir.exists():
        src_str = str(src_dir)
        if src_str not in sys.path:
            sys.path.insert(0, src_str)
        os.environ.setdefault("PYTHONPATH", src_str)

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))

    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=True,  # dev auto-reload
    )


if __name__ == "__main__":
    main()
