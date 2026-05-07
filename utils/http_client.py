#!/usr/bin/env python
# -*- coding: utf-8 -*-
import requests
from typing import Optional

class HttpClient:
    def __init__(self, session: requests.Session):
        self.session = session

    def get(self, url: str, params: dict = None, timeout: int = 30, proxies: Optional[dict] = None):
        return self.session.get(url, params=params, timeout=timeout, proxies=proxies)

    def post(self, url: str, data: dict = None, json: dict = None, timeout: int = 30, proxies: Optional[dict] = None):
        return self.session.post(url, data=data, json=json, timeout=timeout, proxies=proxies)
