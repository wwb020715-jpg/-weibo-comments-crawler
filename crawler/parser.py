#!/usr/bin/env python
# -*- coding: utf-8 -*-
import re
import html
from typing import Dict, List, Optional
from lxml import etree
from bs4 import BeautifulSoup
from utils.logger import get_logger
logger = get_logger(__name__)

class WeiboParser:
    def parse_weibo_text(self, html_text: str) -> str:
        try:
            soup = BeautifulSoup(html_text, 'html.parser')
            text = soup.get_text()
            text = re.sub(r'\s+', ' ', text).strip()
            return text
        except Exception as e:
            logger.error(f'Error parsing weibo text: {str(e)}')
            return html_text

    def extract_mentions(self, text: str) -> List[str]:
        pattern = r'@([\u4e00-\u9fa5\w-]+)'
        return re.findall(pattern, text)

    def extract_hashtags(self, text: str) -> List[str]:
        pattern = r'#([^#]+)#'
        return re.findall(pattern, text)

    def clean_text(self, text: str) -> str:
        text = html.unescape(text)
        text = re.sub(r'<[^>]+>', '', text)
        text = re.sub(r'\s+', ' ', text).strip()
        text = re.sub(r'[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F]', '', text)
        return text

    def parse_timestamp(self, timestamp_str: str) -> Optional[str]:
        try:
            if '分钟前' in timestamp_str:
                minutes = int(re.search(r'\d+', timestamp_str).group())
                from datetime import datetime, timedelta
                return (datetime.now() - timedelta(minutes=minutes)).isoformat()
            elif '小时前' in timestamp_str:
                hours = int(re.search(r'\d+', timestamp_str).group())
                from datetime import datetime, timedelta
                return (datetime.now() - timedelta(hours=hours)).isoformat()
            elif '昨天' in timestamp_str:
                from datetime import datetime, timedelta
                return (datetime.now() - timedelta(days=1)).isoformat()
            else:
                return timestamp_str
        except Exception as e:
            logger.error(f'Error parsing timestamp: {str(e)}')
            return timestamp_str
