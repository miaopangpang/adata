# -*- coding: utf-8 -*-
"""
@desc: adata
@author: 1nchaos
@time: 2023/4/4
"""
# -*- coding: utf-8 -*-

import logging

from adata.__version__ import __version__
from adata.bond import bond
from adata.common.utils.sunrequests import SunProxy
from adata.fund import fund
from adata.sentiment import sentiment
from adata.stock import stock


def version():
    return __version__


def proxy(is_proxy=False, ip: str = None, proxy_url: str = None):
    """
    设置请求代理
    :param is_proxy: 是否启用代理，默认：否
    :param ip: 代理ip地址；格式样例：192.123.123.4:4568
    :param proxy_url: 能获取到代理的url，返回格式必须和ip一样
    """
    SunProxy.set('is_proxy', is_proxy)
    SunProxy.set('ip', ip)
    SunProxy.set('proxy_url', proxy_url)
    return


def set_rate_limit(max_requests: int = 30, time_window: int = 60, domain: str = None):
    """
    设置请求频率限制
    
    :param max_requests: 最大请求数，默认30次
    :param time_window: 时间窗口（秒），默认60秒
    :param domain: 域名，如果为None则设置默认限制，否则设置特定域名的限制
    
    使用示例:
        # 设置默认限制: 30次/分钟
        adata.set_rate_limit(30, 60)
        
        # 设置特定域名限制: 10次/分钟
        adata.set_rate_limit(10, 60, domain='api.example.com')
    """
    from adata.common.utils.rate_limiter import rate_limiter
    if domain:
        rate_limiter.set_domain_limit(domain, max_requests, time_window)
    else:
        rate_limiter.set_default_limit(max_requests, time_window)
    return


def get_rate_limit_usage(domain: str = None):
    """
    获取当前频率限制使用情况
    
    :param domain: 域名，如果为None则返回所有域名的使用情况
    :return: 使用情况字典
    
    使用示例:
        # 获取特定域名使用情况
        usage = adata.get_rate_limit_usage('api.example.com')
        print(f"当前请求数: {usage['current']}/{usage['max']}")
    """
    from adata.common.utils.rate_limiter import rate_limiter
    if domain:
        return rate_limiter.get_current_usage(domain)
    else:
        # 返回所有域名的使用情况
        return {}


def clear_rate_limit_history(domain: str = None):
    """
    清除频率限制历史记录
    
    :param domain: 域名，如果为None则清除所有域名的历史记录
    
    使用示例:
        # 清除特定域名历史
        adata.clear_rate_limit_history('api.example.com')
        
        # 清除所有历史
        adata.clear_rate_limit_history()
    """
    from adata.common.utils.rate_limiter import rate_limiter
    rate_limiter.clear_history(domain)
    return


# set up logging
logger = logging.getLogger("adata")


def set_logger():
    format_string = "%(asctime)s - %(levelname)s - %(message)s"
    formatter = logging.Formatter(format_string, datefmt="%Y-%m-%dT%H:%M:%S")
    handler = logging.StreamHandler()
    handler.setFormatter(formatter)

    logger.addHandler(handler)


set_logger()
