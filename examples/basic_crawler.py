#!/usr/bin/env python
# -*- coding: utf-8 -*-
from crawler import WeiboCrawler, CommentsCrawler
from storage.storage_manager import StorageManager

def main():
    wc = WeiboCrawler()
    cc = CommentsCrawler()
    storage = StorageManager()
    weibos = wc.fetch_changchun_weibos(max_pages=2)
    # 为前5条微博抓评论并保存
    for w in weibos[:5]:
        wid = w.get('id')
        if not wid: continue
        comments = cc.fetch_comments(str(wid), max_pages=2)
        w['comments'] = comments
    storage.save_to_json(weibos, 'changchun_weibos_sample.json')
    print('Saved sample to output/changchun_weibos_sample.json')

if __name__=='__main__':
    main()
