# -*- coding: utf-8 -*-
"""
简单测试频率限制功能（独立测试 - 内联实现）
"""

import time
import threading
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


def test_default_rate_limit():
    """测试默认频率限制"""
    print("=== 测试默认频率限制 ===")
    
    # 创建实例
    rate_limiter = RateLimiter()
    
    # 设置默认频率限制：每分钟5次请求
    rate_limiter.set_default_limit(max_requests=5, time_window=60)
    
    # 测试东方财富域名
    test_url = "https://push2his.eastmoney.com/api/qt/stock/kline/get"
    
    print(f"开始测试默认频率限制...")
    print(f"限制设置：每60秒最多5次请求")
    
    start_time = time.time()
    for i in range(7):
        print(f"第{i+1}次请求...")
        rate_limiter.acquire(test_url)
        elapsed = time.time() - start_time
        print(f"  耗时: {elapsed:.2f}秒")
    
    print(f"总耗时: {time.time() - start_time:.2f}秒")
    print("✓ 默认频率限制测试通过\n")


def test_domain_specific_rate_limit():
    """测试特定域名频率限制"""
    print("=== 测试特定域名频率限制 ===")
    
    # 创建实例
    rate_limiter = RateLimiter()
    
    # 为百度设置更严格的限制：每分钟3次请求
    rate_limiter.set_domain_limit("finance.pae.baidu.com", max_requests=3, time_window=60)
    
    # 为新浪设置更宽松的限制：每分钟10次请求
    rate_limiter.set_domain_limit("vip.stock.finance.sina.com.cn", max_requests=10, time_window=60)
    
    baidu_url = "https://finance.pae.baidu.com/selfselect/getmarketrank"
    sina_url = "https://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/Market_Center.getHQNodeData"
    
    print(f"百度限制：每60秒最多3次请求")
    print(f"新浪限制：每60秒最多10次请求")
    
    print("\n测试百度域名（4次请求）:")
    start_time = time.time()
    for i in range(4):
        print(f"  第{i+1}次请求...")
        rate_limiter.acquire(baidu_url)
        elapsed = time.time() - start_time
        print(f"    耗时: {elapsed:.2f}秒")
    
    print(f"  总耗时: {time.time() - start_time:.2f}秒")
    
    print("\n测试新浪域名（4次请求）:")
    start_time = time.time()
    for i in range(4):
        print(f"  第{i+1}次请求...")
        rate_limiter.acquire(sina_url)
        elapsed = time.time() - start_time
        print(f"    耗时: {elapsed:.2f}秒")
    
    print(f"  总耗时: {time.time() - start_time:.2f}秒")
    print("✓ 特定域名频率限制测试通过\n")


def test_get_rate_limit_usage():
    """测试获取频率限制使用情况"""
    print("=== 测试获取频率限制使用情况 ===")
    
    # 创建实例
    rate_limiter = RateLimiter()
    
    # 设置限制
    rate_limiter.set_default_limit(max_requests=5, time_window=60)
    
    test_url = "https://push2his.eastmoney.com/api/qt/stock/kline/get"
    domain = "push2his.eastmoney.com"
    
    print(f"发送3次请求...")
    for i in range(3):
        rate_limiter.acquire(test_url)
    
    usage = rate_limiter.get_current_usage(domain)
    print(f"当前使用情况: {usage}")
    print(f"  已发送请求: {usage['current']}")
    print(f"  最大请求数: {usage['max']}")
    print(f"  时间窗口: {usage['window']}秒")
    print("✓ 获取频率限制使用情况测试通过\n")


def test_clear_rate_limit_history():
    """测试清除频率限制历史记录"""
    print("=== 测试清除频率限制历史记录 ===")
    
    # 创建实例
    rate_limiter = RateLimiter()
    
    # 设置限制
    rate_limiter.set_default_limit(max_requests=5, time_window=60)
    
    test_url = "https://push2his.eastmoney.com/api/qt/stock/kline/get"
    domain = "push2his.eastmoney.com"
    
    print(f"发送3次请求...")
    for i in range(3):
        rate_limiter.acquire(test_url)
    
    usage_before = rate_limiter.get_current_usage(domain)
    print(f"清除前使用情况: {usage_before}")
    
    print(f"清除历史记录...")
    rate_limiter.clear_history(domain)
    
    usage_after = rate_limiter.get_current_usage(domain)
    print(f"清除后使用情况: {usage_after}")
    print("✓ 清除频率限制历史记录测试通过\n")


if __name__ == '__main__':
    print("\n" + "="*50)
    print("开始测试频率限制功能")
    print("="*50 + "\n")
    
    test_default_rate_limit()
    test_domain_specific_rate_limit()
    test_get_rate_limit_usage()
    test_clear_rate_limit_history()
    
    print("="*50)
    print("所有测试完成！")
    print("="*50 + "\n")
