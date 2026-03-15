# -*- coding: utf-8 -*-
"""
频率限制器 - 基于滑动窗口算法

使用示例:
    from adata.common.utils.rate_limiter import rate_limiter
    
    # 设置默认限制: 30次/分钟
    rate_limiter.set_default_limit(30, 60)
    
    # 设置特定域名限制
    rate_limiter.set_domain_limit('api.example.com', 10, 60)
"""

import threading
import time
from collections import defaultdict
from urllib.parse import urlparse


class RateLimiter:
    """频率限制器 - 单例模式"""
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        
        # 默认限制: 30次/分钟
        self._default_max_requests = 30
        self._default_time_window = 60
        
        # 域名特定限制
        self._domain_limits = {}
        
        # 请求历史记录: {domain: [timestamp1, timestamp2, ...]}
        self._request_history = defaultdict(list)
        self._history_lock = threading.Lock()
    
    def set_default_limit(self, max_requests: int, time_window: int = 60):
        """设置默认频率限制
        
        :param max_requests: 最大请求数
        :param time_window: 时间窗口（秒），默认60秒
        """
        self._default_max_requests = max_requests
        self._default_time_window = time_window
    
    def set_domain_limit(self, domain: str, max_requests: int, time_window: int = 60):
        """设置特定域名的频率限制
        
        :param domain: 域名，如 'api.example.com'
        :param max_requests: 最大请求数
        :param time_window: 时间窗口（秒），默认60秒
        """
        self._domain_limits[domain] = {
            'max_requests': max_requests,
            'time_window': time_window
        }
    
    def get_domain_limit(self, domain: str) -> dict:
        """获取域名的频率限制配置
        
        :param domain: 域名
        :return: {'max_requests': int, 'time_window': int}
        """
        return self._domain_limits.get(domain, {
            'max_requests': self._default_max_requests,
            'time_window': self._default_time_window
        })
    
    def acquire(self, url: str):
        """获取请求许可，如果超过频率限制则等待
        
        :param url: 请求的URL
        """
        domain = urlparse(url).netloc
        limit_config = self.get_domain_limit(domain)
        max_requests = limit_config['max_requests']
        time_window = limit_config['time_window']
        
        with self._history_lock:
            current_time = time.time()
            history = self._request_history[domain]
            
            # 添加当前请求时间
            history.append(current_time)
            
            # 清理过期的请求记录（滑动窗口）
            cutoff_time = current_time - time_window
            self._request_history[domain] = [t for t in history if t > cutoff_time]
            
            # 检查是否超过限制
            if len(self._request_history[domain]) > max_requests:
                # 计算需要等待的时间
                oldest_request = self._request_history[domain][0]
                wait_time = time_window - (current_time - oldest_request) + 0.1
                if wait_time > 0:
                    time.sleep(wait_time)
    
    def clear_history(self, domain: str = None):
        """清除请求历史记录
        
        :param domain: 域名，如果为None则清除所有
        """
        with self._history_lock:
            if domain:
                self._request_history[domain] = []
            else:
                self._request_history.clear()
    
    def get_current_usage(self, domain: str) -> dict:
        """获取当前域名的频率限制使用情况
        
        :param domain: 域名
        :return: {'current': int, 'max': int, 'window': int}
        """
        limit_config = self.get_domain_limit(domain)
        
        with self._history_lock:
            current_time = time.time()
            history = self._request_history.get(domain, [])
            cutoff_time = current_time - limit_config['time_window']
            valid_requests = [t for t in history if t > cutoff_time]
            
            return {
                'current': len(valid_requests),
                'max': limit_config['max_requests'],
                'window': limit_config['time_window']
            }


# 全局单例实例
rate_limiter = RateLimiter()
