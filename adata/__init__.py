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
from adata.common.utils.rate_limiter import rate_limiter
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
    """
    if domain:
        rate_limiter.set_domain_limit(domain, max_requests, time_window)
    else:
        rate_limiter.set_default_limit(max_requests, time_window)
    return


def get_rate_limit_usage(domain: str):
    """
    获取当前域名的频率限制使用情况
    :param domain: 域名
    :return: {'current': int, 'max': int, 'window': int}
    """
    return rate_limiter.get_current_usage(domain)


def clear_rate_limit_history(domain: str = None):
    """
    清除频率限制历史记录
    :param domain: 域名，如果为None则清除所有
    """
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
