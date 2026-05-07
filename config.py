#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
配置文件（简化）
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = os.path.join(BASE_DIR, 'logs')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')
DATA_DIR = os.path.join(BASE_DIR, 'data')
os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

COOKIE = os.getenv('WEIBO_COOKIE', 'YOUR_COOKIE_HERE')
CHANGCHUN_KEYWORDS = ['长春','吉林长春','长春IP','吉林省']
WEIBO_API_BASE = 'https://m.weibo.cn'
WEIBO_CN_BASE = 'https://weibo.cn'

USER_AGENTS = [
    'Mozilla/5.0 (iPhone; CPU iPhone OS 14_7_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.36',
]

MIN_REQUEST_DELAY = 1
MAX_REQUEST_DELAY = 5
REQUEST_TIMEOUT = 30
MAX_RETRIES = 3
PROXY_LIST = []
USE_PROXY = False
MAX_COMMENTS_PER_PAGE = 200

class Config:
    def __init__(self):
        self.cookie = COOKIE
        self.user_agents = USER_AGENTS
        self.proxy_list = PROXY_LIST
        self.request_delay = (MIN_REQUEST_DELAY, MAX_REQUEST_DELAY)
        self.max_retries = MAX_RETRIES
