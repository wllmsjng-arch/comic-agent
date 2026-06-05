import logging
from datetime import datetime
from pathlib import Path

LOG_DIR = Path("logs")


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger  # 避免重复添加 handler

    logger.setLevel(logging.DEBUG)

    # 终端：INFO 级，简洁格式
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(logging.Formatter("%(levelname)s %(message)s"))

    # 文件：DEBUG 级，完整格式，按日期滚动
    LOG_DIR.mkdir(exist_ok=True)
    log_path = LOG_DIR / f"{datetime.today().strftime('%Y-%m-%d')}.log"
    fh = logging.FileHandler(log_path, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(logging.Formatter("%(asctime)s [%(name)s] %(levelname)s %(message)s"))

    logger.addHandler(ch)
    logger.addHandler(fh)
    return logger
