from __future__ import annotations

import contextlib
import logging
from typing import Generator

from pre_commit import color
from pre_commit import output

logger = logging.getLogger('pre_commit')

LOG_LEVEL_COLORS = {
    'DEBUG': '',
    'INFO': '',
    'WARNING': color.YELLOW,
    'ERROR': color.RED,
}


class LoggingHandler(logging.Handler):

    def __init__(self, use_color: bool) ->None:
        """TODO: Implement this function"""
        super().__init__()
        self.use_color = use_color

    def emit(self, record: logging.LogRecord) ->None:
        """TODO: Implement this function"""
        msg = self.format(record)
        color_val = LOG_LEVEL_COLORS.get(record.levelname, '')
        if self.use_color and color_val:
            msg = f'{color_val}{msg}{color.TEXT_RESET}'
        output.write_line(msg)


@contextlib.contextmanager
def logging_handler(use_color: bool) -> Generator[None, None, None]:
    handler = LoggingHandler(use_color)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    try:
        yield
    finally:
        logger.removeHandler(handler)
