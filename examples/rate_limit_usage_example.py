# -*- coding: utf-8 -*-
"""
频率限制功能使用示例
"""

import adata


def example_basic_usage():
    """基本使用示例"""
    print("=== 基本使用示例 ===")
    
    # 设置默认频率限制：每分钟30次请求（默认值）
    adata.set_rate_limit(max_requests=30, time_window=60)
    
    # 获取股票代码（会自动应用频率限制）
    res_df = adata.stock.info.all_code()
    print(f"获取到 {len(res_df)} 条股票代码")
    print()


def example_custom_domain_limit():
    """自定义域名限制示例"""
    print("=== 自定义域名限制示例 ===")
    
    # 为特定域名设置更严格的限制
    adata.set_rate_limit(max_requests=10, time_window=60, domain="finance.pae.baidu.com")
    adata.set_rate_limit(max_requests=50, time_window=60, domain="push2his.eastmoney.com")
    
    # 查看当前使用情况
    usage = adata.get_rate_limit_usage("finance.pae.baidu.com")
    print(f"百度域名当前使用情况: {usage}")
    print()


def example_check_usage():
    """检查使用情况示例"""
    print("=== 检查使用情况示例 ===")
    
    # 设置限制
    adata.set_rate_limit(max_requests=30, time_window=60)
    
    # 查看某个域名的使用情况
    domain = "push2his.eastmoney.com"
    usage = adata.get_rate_limit_usage(domain)
    print(f"{domain} 使用情况:")
    print(f"  当前请求数: {usage['current']}")
    print(f"  最大请求数: {usage['max']}")
    print(f"  时间窗口: {usage['window']}秒")
    print()


def example_clear_history():
    """清除历史记录示例"""
    print("=== 清除历史记录示例 ===")
    
    # 设置限制
    adata.set_rate_limit(max_requests=30, time_window=60)
    
    # 清除特定域名的历史记录
    adata.clear_rate_limit_history("push2his.eastmoney.com")
    print("已清除东方财富域名的历史记录")
    
    # 清除所有历史记录
    adata.clear_rate_limit_history()
    print("已清除所有域名的历史记录")
    print()


def example_combined_with_proxy():
    """与代理功能结合使用示例"""
    print("=== 与代理功能结合使用示例 ===")
    
    # 设置代理
    adata.proxy(is_proxy=True, ip='60.167.21.27:1133')
    
    # 设置频率限制
    adata.set_rate_limit(max_requests=30, time_window=60)
    
    # 获取数据（会同时使用代理和频率限制）
    res_df = adata.stock.info.all_code()
    print(f"获取到 {len(res_df)} 条股票代码")
    print()


if __name__ == '__main__':
    print("\n" + "="*50)
    print("频率限制功能使用示例")
    print("="*50 + "\n")
    
    example_basic_usage()
    example_custom_domain_limit()
    example_check_usage()
    example_clear_history()
    example_combined_with_proxy()
    
    print("="*50)
    print("所有示例完成！")
    print("="*50 + "\n")
