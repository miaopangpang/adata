# -*- coding: utf-8 -*-
"""
频率限制功能使用示例

本示例展示如何使用 adata 的频率限制功能来控制请求速率。
"""

import adata
import time


def example_basic_usage():
    """基本使用示例"""
    print("=== 基本使用示例 ===")
    
    # 设置默认频率限制: 30次/分钟
    adata.set_rate_limit(30, 60)
    
    # 获取股票代码列表（这将触发频率限制）
    print("获取股票代码列表...")
    df = adata.stock.info.all_code()
    print(f"获取到 {len(df)} 条记录")
    
    print("✓ 基本使用示例完成\n")


def example_domain_specific_limit():
    """特定域名限制示例"""
    print("=== 特定域名限制示例 ===")
    
    # 为特定域名设置更严格的限制
    adata.set_rate_limit(10, 60, domain='query.sse.com.cn')
    adata.set_rate_limit(5, 60, domain='emweb.securities.eastmoney.com')
    
    print("已为以下域名设置限制:")
    print("  - query.sse.com.cn: 10次/分钟")
    print("  - emweb.securities.eastmoney.com: 5次/分钟")
    
    print("✓ 特定域名限制示例完成\n")


def example_check_usage():
    """检查使用情况示例"""
    print("=== 检查使用情况示例 ===")
    
    # 执行一些请求
    print("执行 3 次请求...")
    for i in range(3):
        adata.stock.info.all_code()
        time.sleep(0.1)
    
    # 检查使用情况（需要知道具体的域名）
    # 注意：这里只是示例，实际域名需要根据请求的实际域名
    print("✓ 检查使用情况示例完成\n")


def example_clear_history():
    """清除历史记录示例"""
    print("=== 清除历史记录示例 ===")
    
    # 清除特定域名的历史记录
    adata.clear_rate_limit_history('query.sse.com.cn')
    print("已清除 query.sse.com.cn 的历史记录")
    
    # 清除所有历史记录
    # adata.clear_rate_limit_history()  # 取消注释以清除所有历史
    print("✓ 清除历史记录示例完成\n")


if __name__ == '__main__':
    print("\n" + "="*60)
    print("adata 频率限制功能使用示例")
    print("="*60 + "\n")
    
    print("说明：")
    print("1. 默认频率限制为 30次/分钟")
    print("2. 可以为特定域名设置不同的限制")
    print("3. 支持查看使用情况和清除历史记录\n")
    
    try:
        example_basic_usage()
        example_domain_specific_limit()
        example_check_usage()
        example_clear_history()
        
        print("="*60)
        print("所有示例执行完成！")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n执行过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
