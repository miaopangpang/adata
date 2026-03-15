# -*- coding: utf-8 -*-
"""
频率限制功能测试
"""

import time
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from adata.common.utils.rate_limiter import RateLimiter, rate_limiter


def test_singleton():
    """测试单例模式"""
    print("=== 测试单例模式 ===")
    rl1 = RateLimiter()
    rl2 = RateLimiter()
    assert rl1 is rl2, "RateLimiter 应该是单例"
    print("✓ 单例模式测试通过\n")


def test_default_limit():
    """测试默认限制"""
    print("=== 测试默认限制 ===")
    rl = RateLimiter()
    
    # 检查默认限制
    assert rl._default_max_requests == 30
    assert rl._default_time_window == 60
    
    # 设置新的默认限制
    rl.set_default_limit(50, 120)
    assert rl._default_max_requests == 50
    assert rl._default_time_window == 120
    
    print("✓ 默认限制测试通过\n")


def test_domain_limit():
    """测试域名特定限制"""
    print("=== 测试域名特定限制 ===")
    rl = RateLimiter()
    
    # 设置特定域名限制
    rl.set_domain_limit('api.example.com', 10, 60)
    
    limit = rl.get_domain_limit('api.example.com')
    assert limit['max_requests'] == 10
    assert limit['time_window'] == 60
    
    # 未设置限制的域名使用默认
    limit2 = rl.get_domain_limit('api.other.com')
    assert limit2['max_requests'] == rl._default_max_requests
    
    print("✓ 域名特定限制测试通过\n")


def test_acquire():
    """测试请求许可获取"""
    print("=== 测试请求许可获取 ===")
    rl = RateLimiter()
    rl.set_default_limit(100, 60)  # 设置高限制以便测试
    
    url = 'https://api.example.com/data'
    
    # 正常获取许可
    start = time.time()
    rl.acquire(url)
    elapsed = time.time() - start
    
    # 应该立即返回
    assert elapsed < 0.1, f"应该立即返回，但实际耗时 {elapsed:.3f}s"
    
    print("✓ 请求许可获取测试通过\n")


def test_rate_limit_enforcement():
    """测试速率限制执行"""
    print("=== 测试速率限制执行 ===")
    rl = RateLimiter()
    rl.clear_history()
    
    # 设置严格限制：2次/秒
    rl.set_default_limit(2, 1)
    
    url = 'https://api.example.com/data'
    
    # 前两次应该立即通过
    start = time.time()
    rl.acquire(url)
    rl.acquire(url)
    
    # 第三次应该等待
    rl.acquire(url)
    elapsed = time.time() - start
    
    # 应该至少等待了 1 秒（窗口时间）
    assert elapsed >= 0.9, f"应该等待至少 1 秒，但实际只等了 {elapsed:.3f}s"
    
    print(f"✓ 速率限制执行测试通过（实际等待 {elapsed:.3f}s）\n")


def test_usage_stats():
    """测试使用统计"""
    print("=== 测试使用统计 ===")
    rl = RateLimiter()
    rl.clear_history()
    
    rl.set_default_limit(10, 60)
    url = 'https://api.example.com/data'
    
    # 获取初始状态
    stats = rl.get_current_usage('api.example.com')
    assert stats['current'] == 0
    assert stats['max'] == 10
    
    # 发起几次请求
    for _ in range(3):
        rl.acquire(url)
    
    stats = rl.get_current_usage('api.example.com')
    assert stats['current'] == 3
    
    print("✓ 使用统计测试通过\n")


def test_clear_history():
    """测试清除历史记录"""
    print("=== 测试清除历史记录 ===")
    rl = RateLimiter()
    
    url1 = 'https://api1.example.com/data'
    url2 = 'https://api2.example.com/data'
    
    # 添加一些请求记录
    rl.acquire(url1)
    rl.acquire(url1)
    rl.acquire(url2)
    
    # 清除特定域名的历史
    rl.clear_history('api1.example.com')
    
    stats1 = rl.get_current_usage('api1.example.com')
    stats2 = rl.get_current_usage('api2.example.com')
    
    assert stats1['current'] == 0
    assert stats2['current'] == 1
    
    # 清除所有历史
    rl.clear_history()
    stats2 = rl.get_current_usage('api2.example.com')
    assert stats2['current'] == 0
    
    print("✓ 清除历史记录测试通过\n")


if __name__ == '__main__':
    print("\n" + "="*50)
    print("开始测试 RateLimiter 功能")
    print("="*50 + "\n")
    
    test_singleton()
    test_default_limit()
    test_domain_limit()
    test_acquire()
    test_rate_limit_enforcement()
    test_usage_stats()
    test_clear_history()
    
    print("="*50)
    print("所有测试通过！")
    print("="*50 + "\n")
