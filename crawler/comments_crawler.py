#!/usr/bin/env python
# -*- coding: utf-8 -*-
import json
import time
import random
import logging
from typing import List, Dict, Optional
import requests
from config import WEIBO_API_BASE, WEIBO_CN_BASE, USER_AGENTS, MIN_REQUEST_DELAY, MAX_REQUEST_DELAY, REQUEST_TIMEOUT, COOKIE, PROXY_LIST, USE_PROXY, MAX_COMMENTS_PER_PAGE
from utils.logger import get_logger

logger = get_logger(__name__)

class CommentsCrawler:
    def __init__(self, cookie=None, use_proxy=USE_PROXY, proxy_list=None):
        self.cookie = cookie or COOKIE
        self.use_proxy = use_proxy
        self.proxy_list = proxy_list or PROXY_LIST
        self.session = requests.Session()
        self._setup_session()
        self.stats = {'total_requests':0,'successful_requests':0,'failed_requests':0,'total_comments':0}
        logger.info('CommentsCrawler initialized')

    def _setup_session(self):
        self.session.headers.update({'User-Agent': random.choice(USER_AGENTS),'Referer': WEIBO_API_BASE,'X-Requested-With':'XMLHttpRequest'})
        if self.cookie and self.cookie!='YOUR_COOKIE_HERE':
            self.session.headers['Cookie'] = self.cookie

    def _get_proxy(self) -> Optional[Dict[str,str]]:
        if not self.use_proxy or not self.proxy_list:
            return None
        proxy = random.choice(self.proxy_list)
        return {'http':proxy,'https':proxy}

    def _random_delay(self):
        time.sleep(random.uniform(MIN_REQUEST_DELAY, MAX_REQUEST_DELAY))

    def fetch_comments(self, weibo_id: str, max_pages: int = 5, sort: str = 'hot') -> List[Dict]:
        comments=[]; max_id=0
        for page in range(1, max_pages+1):
            try:
                if sort=='hot':
                    page_comments = self._fetch_hot_comments(weibo_id, max_id)
                else:
                    page_comments = self._fetch_new_comments(weibo_id, page)
                if not page_comments:
                    break
                comments.extend(page_comments)
                if page_comments:
                    max_id = page_comments[-1].get('id',0)
                self._random_delay()
            except Exception as e:
                logger.error('Error fetching comments page %s: %s'%(page,str(e)))
                continue
        self.stats['total_comments'] += len(comments)
        return comments

    def _fetch_hot_comments(self, weibo_id: str, max_id: int = 0) -> List[Dict]:
        try:
            params = {'id':weibo_id,'mid':weibo_id,'max_id_type':'0'}
            if max_id>0: params['max_id']=max_id
            url = f'{WEIBO_API_BASE}/comments/hotflow'
            self.session.headers['User-Agent'] = random.choice(USER_AGENTS)
            resp = self.session.get(url, params=params, timeout=REQUEST_TIMEOUT, proxies=self._get_proxy())
            self.stats['total_requests'] += 1
            if resp.status_code==200:
                self.stats['successful_requests'] += 1
                return self._parse_comments(resp.json())
            else:
                self.stats['failed_requests'] += 1; return []
        except Exception as e:
            logger.error('Error fetching hot comments: %s'%str(e)); self.stats['failed_requests'] += 1; return []

    def _fetch_new_comments(self, weibo_id: str, page: int = 1) -> List[Dict]:
        try:
            params = {'id':weibo_id,'mid':weibo_id,'page':page,'count':MAX_COMMENTS_PER_PAGE}
            url = f'{WEIBO_CN_BASE}/comment'
            self.session.headers['User-Agent'] = random.choice(USER_AGENTS)
            resp = self.session.get(url, params=params, timeout=REQUEST_TIMEOUT, proxies=self._get_proxy())
            self.stats['total_requests'] += 1
            if resp.status_code==200:
                self.stats['successful_requests'] += 1
                return self._parse_comments(resp.json())
            else:
                self.stats['failed_requests'] += 1; return []
        except Exception as e:
            logger.error('Error fetching new comments: %s'%str(e)); self.stats['failed_requests'] += 1; return []

    def _parse_comments(self, data: Dict) -> List[Dict]:
        comments=[]
        try:
            comments_data = data.get('data',{}).get('data',[]) or []
            for c in comments_data:
                item={'id':c.get('id'),'user':c.get('user'),'text':c.get('text'),'created_at':c.get('created_at'),'like_count':c.get('like_count',0),'reply_count':c.get('reply_count',0)}
                comments.append(item)
        except Exception as e:
            logger.error('Error parsing comments: %s'%str(e))
        return comments

    def close(self):
        self.session.close()
