import logging
from typing import Optional

def setup_logging(level: Optional[int] = logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")

def health_check():
    return {"status": "ok"}
