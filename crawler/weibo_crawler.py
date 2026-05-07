#!/usr/bin/env python
# -*- coding: utf-8 -*-
import json
import time
import random
import logging
from typing import List, Dict, Optional
import requests
from config import (
    WEIBO_API_BASE, USER_AGENTS, MIN_REQUEST_DELAY, MAX_REQUEST_DELAY,
    REQUEST_TIMEOUT, MAX_RETRIES, COOKIE, CHANGCHUN_KEYWORDS, PROXY_LIST, USE_PROXY
)
from utils.logger import get_logger
from utils.http_client import HttpClient
from .parser import WeiboParser

logger = get_logger(__name__)

class WeiboCrawler:
    def __init__(self, cookie=None, use_proxy=USE_PROXY, proxy_list=None):
        self.cookie = cookie or COOKIE
        self.use_proxy = use_proxy
        self.proxy_list = proxy_list or PROXY_LIST
        self.parser = WeiboParser()
        self.session = self._create_session()
        self.http_client = HttpClient(self.session)
        self.stats = {'total_requests':0,'successful_requests':0,'failed_requests':0,'total_weibos':0}
        logger.info('WeiboCrawler initialized')

    def _create_session(self) -> requests.Session:
        session = requests.Session()
        session.headers.update({'User-Agent': random.choice(USER_AGENTS),'Referer': WEIBO_API_BASE,'X-Requested-With':'XMLHttpRequest'})
        if self.cookie and self.cookie!='YOUR_COOKIE_HERE':
            session.headers['Cookie'] = self.cookie
        return session

    def _get_proxy(self) -> Optional[Dict[str,str]]:
        if not self.use_proxy or not self.proxy_list:
            return None
        proxy = random.choice(self.proxy_list)
        return {'http':proxy,'https':proxy}

    def _random_delay(self):
        time.sleep(random.uniform(MIN_REQUEST_DELAY, MAX_REQUEST_DELAY))

    def search_weibos(self, keyword: str, max_pages: int = 3) -> List[Dict]:
        logger.info(f'Searching weibos with keyword: {keyword}')
        weibos = []
        for page in range(1, max_pages+1):
            try:
                params = {'type':'all','q':keyword,'page':page}
                url = f'{WEIBO_API_BASE}/api/container/getIndex'
                self.session.headers['User-Agent'] = random.choice(USER_AGENTS)
                resp = self.session.get(url, params=params, timeout=REQUEST_TIMEOUT, proxies=self._get_proxy())
                self.stats['total_requests'] += 1
                if resp.status_code==200:
                    self.stats['successful_requests'] += 1
                    data = resp.json()
                    if data.get('ok')!=1:
                        break
                    weibos.extend(self._parse_weibos_from_response(data))
                    self._random_delay()
                else:
                    self.stats['failed_requests'] += 1
            except Exception as e:
                logger.error('Error fetching page %s: %s'%(page,str(e)))
                self.stats['failed_requests'] += 1
                continue
        self.stats['total_weibos'] += len(weibos)
        return weibos

    def fetch_changchun_weibos(self, max_pages:int=3) -> List[Dict]:
        all_weibos = []
        for kw in CHANGCHUN_KEYWORDS:
            all_weibos.extend(self.search_weibos(kw, max_pages))
        return self._deduplicate(all_weibos)

    def _parse_weibos_from_response(self, data: Dict) -> List[Dict]:
        weibos = []
        cards = data.get('data',{}).get('cards',[]) or []
        for card in cards:
            if card.get('card_type')!=9:
                continue
            mblog = card.get('mblog',{})
            weibo_item = {'id':mblog.get('id'),'mid':mblog.get('mid'),'bid':card.get('itemid'),'user':mblog.get('user'),'text':mblog.get('text'),'created_at':mblog.get('created_at'),'attitudes_count':mblog.get('attitudes_count',0),'comments_count':mblog.get('comments_count',0),'reposts_count':mblog.get('reposts_count',0),'pics':[p.get('large',{}).get('url') for p in mblog.get('pics',[]) if p]}
            weibos.append(weibo_item)
        return weibos

    def _deduplicate(self, weibos: List[Dict]) -> List[Dict]:
        seen=set(); unique=[]
        for w in weibos:
            wid = w.get('id')
            if wid and wid not in seen:
                seen.add(wid); unique.append(w)
        return unique

    def close(self):
        self.session.close()
