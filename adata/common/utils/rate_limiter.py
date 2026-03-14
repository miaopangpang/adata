# -*- coding: utf-8 -*-
"""
@desc: 频率限制器
@author: 1nchaos
@time: 2024/03/14
@log: 为请求添加频率限制
"""

import threading
import time
from collections import defaultdict
from urllib.parse import urlparse


class RateLimiter(object):
    _instance_lock = threading.Lock()
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not hasattr(cls, "_instance"):
            with cls._instance_lock:
                if not hasattr(cls, "_instance"):
                    cls._instance = object.__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialized = True
            self._default_max_requests = 30
            self._default_time_window = 60
            self._domain_limits = {}
            self._request_history = defaultdict(list)
            self._history_lock = threading.Lock()

    def set_default_limit(self, max_requests: int, time_window: int = 60):
        """
        设置默认频率限制
        :param max_requests: 最大请求数
        :param time_window: 时间窗口（秒），默认60秒
        """
        self._default_max_requests = max_requests
        self._default_time_window = time_window

    def set_domain_limit(self, domain: str, max_requests: int, time_window: int = 60):
        """
        设置特定域名的频率限制
        :param domain: 域名
        :param max_requests: 最大请求数
        :param time_window: 时间窗口（秒），默认60秒
        """
        self._domain_limits[domain] = {
            'max_requests': max_requests,
            'time_window': time_window
        }

    def get_domain_limit(self, domain: str):
        """
        获取域名的频率限制配置
        :param domain: 域名
        :return: {'max_requests': int, 'time_window': int}
        """
        return self._domain_limits.get(domain, {
            'max_requests': self._default_max_requests,
            'time_window': self._default_time_window
        })

    def acquire(self, url: str):
        """
        获取请求许可，如果超过频率限制则等待
        :param url: 请求的URL
        """
        domain = urlparse(url).netloc
        limit_config = self.get_domain_limit(domain)
        max_requests = limit_config['max_requests']
        time_window = limit_config['time_window']

        with self._history_lock:
            current_time = time.time()
            history = self._request_history[domain]

            history.append(current_time)

            cutoff_time = current_time - time_window
            self._request_history[domain] = [t for t in history if t > cutoff_time]

            if len(self._request_history[domain]) > max_requests:
                oldest_request = self._request_history[domain][0]
                wait_time = time_window - (current_time - oldest_request) + 0.1
                if wait_time > 0:
                    time.sleep(wait_time)

    def clear_history(self, domain: str = None):
        """
        清除请求历史记录
        :param domain: 域名，如果为None则清除所有
        """
        with self._history_lock:
            if domain:
                self._request_history[domain] = []
            else:
                self._request_history.clear()

    def get_current_usage(self, domain: str):
        """
        获取当前域名的请求使用情况
        :param domain: 域名
        :return: {'current': int, 'max': int, 'window': int}
        """
        limit_config = self.get_domain_limit(domain)
        max_requests = limit_config['max_requests']
        time_window = limit_config['time_window']

        with self._history_lock:
            current_time = time.time()
            cutoff_time = current_time - time_window
            history = self._request_history.get(domain, [])
            recent_requests = [t for t in history if t > cutoff_time]

        return {
            'current': len(recent_requests),
            'max': max_requests,
            'window': time_window
        }


rate_limiter = RateLimiter()
