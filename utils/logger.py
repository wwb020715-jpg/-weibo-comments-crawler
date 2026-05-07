#!/usr/bin/env python
# -*- coding: utf-8 -*-
import logging
import sys
from logging import StreamHandler, FileHandler, Formatter
from config import LOG_DIR

def get_logger(name: str):
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    fmt = Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    sh = StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    fh = FileHandler(f'{LOG_DIR}/crawler.log')
    fh.setFormatter(fmt)
    logger.addHandler(sh)
    logger.addHandler(fh)
    return logger
