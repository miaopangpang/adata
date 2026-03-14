# 频率限制功能说明

## 功能概述

为所有通过 request 获取数据的接口添加了频率限制功能，默认每个域名每分钟最多 30 次请求，防止请求过于频繁而被服务器限制。

## 主要特性

1. **自动限制**：所有通过 `requests.request()` 发起的 HTTP 请求都会自动应用频率限制
2. **按域名限制**：每个域名独立计数，互不影响
3. **可配置**：支持全局默认限制和特定域名限制
4. **线程安全**：使用线程锁保证多线程环境下的安全性
5. **优雅实现**：只需修改 3 个文件，代码侵入性极小

## 使用方法

### 1. 设置默认频率限制

```python
import adata

# 设置默认频率限制：每分钟最多 30 次请求（默认值）
adata.set_rate_limit(max_requests=30, time_window=60)

# 设置更严格的限制：每分钟最多 10 次请求
adata.set_rate_limit(max_requests=10, time_window=60)
```

### 2. 设置特定域名限制

```python
import adata

# 为百度设置更严格的限制：每分钟最多 3 次请求
adata.set_rate_limit(max_requests=3, time_window=60, domain="finance.pae.baidu.com")

# 为新浪设置更宽松的限制：每分钟最多 50 次请求
adata.set_rate_limit(max_requests=50, time_window=60, domain="vip.stock.finance.sina.com.cn")

# 为东方财富设置中等限制：每分钟最多 20 次请求
adata.set_rate_limit(max_requests=20, time_window=60, domain="push2his.eastmoney.com")
```

### 3. 查看当前使用情况

```python
import adata

# 查看某个域名的使用情况
usage = adata.get_rate_limit_usage("push2his.eastmoney.com")
print(f"当前请求数: {usage['current']}")
print(f"最大请求数: {usage['max']}")
print(f"时间窗口: {usage['window']}秒")
```

### 4. 清除历史记录

```python
import adata

# 清除特定域名的历史记录
adata.clear_rate_limit_history("push2his.eastmoney.com")

# 清除所有域名的历史记录
adata.clear_rate_limit_history()
```

### 5. 与代理功能结合使用

```python
import adata

# 设置代理
adata.proxy(is_proxy=True, ip='60.167.21.27:1133')

# 设置频率限制
adata.set_rate_limit(max_requests=30, time_window=60)

# 获取数据（会同时使用代理和频率限制）
res_df = adata.stock.info.all_code()
```

## 实现原理

### 核心文件

1. **[rate_limiter.py](file:///Users/tangruoqi/Documents/trae_projects/adata/adata/common/utils/rate_limiter.py)**：频率限制器核心实现
   - 使用单例模式确保全局唯一
   - 使用滑动窗口算法记录请求时间
   - 支持按域名独立限制

2. **[sunrequests.py](file:///Users/tangruoqi/Documents/trae_projects/adata/adata/common/utils/sunrequests.py)**：请求封装类
   - 在 `request()` 方法中集成频率限制
   - 在实际发送请求前调用 `rate_limiter.acquire(url)`

3. **[__init__.py](file:///Users/tangruoqi/Documents/trae_projects/adata/adata/__init__.py)**：对外 API
   - 提供 `set_rate_limit()` 设置限制
   - 提供 `get_rate_limit_usage()` 查看使用情况
   - 提供 `clear_rate_limit_history()` 清除历史记录

### 工作流程

1. 用户调用任何数据获取接口（如 `adata.stock.info.all_code()`）
2. 接口内部调用 `requests.request()` 发送 HTTP 请求
3. `requests.request()` 在发送请求前调用 `rate_limiter.acquire(url)`
4. `acquire()` 方法检查当前域名的请求频率
5. 如果超过限制，自动等待直到可以发送请求
6. 发送请求并返回结果

### 滑动窗口算法

- 记录每个请求的时间戳
- 每次请求时，移除时间窗口外的旧记录
- 检查当前窗口内的请求数是否超过限制
- 如果超过，计算需要等待的时间并休眠

## 默认配置

- **默认最大请求数**：30 次/分钟
- **默认时间窗口**：60 秒
- **等待时间缓冲**：0.1 秒（避免边界情况）

## 常见域名建议配置

| 域名 | 建议限制 | 说明 |
|------|---------|------|
| finance.pae.baidu.com | 3-5 次/分钟 | 百度接口限制较严格 |
| push2his.eastmoney.com | 20-30 次/分钟 | 东方财富接口相对宽松 |
| vip.stock.finance.sina.com.cn | 10-20 次/分钟 | 新浪接口中等限制 |
| datacenter-web.eastmoney.com | 10-20 次/分钟 | 东方财富数据中心 |

## 注意事项

1. **自动生效**：频率限制对所有 HTTP 请求自动生效，无需额外配置
2. **域名独立**：不同域名的请求互不影响，各自独立计数
3. **线程安全**：支持多线程环境，无需担心并发问题
4. **内存管理**：自动清理过期的请求记录，不会无限增长
5. **向后兼容**：不设置限制时，使用默认值，不影响现有代码

## 测试验证

运行测试脚本验证功能：

```bash
python3 tests/rate_limiter_simple_inline_test.py
```

测试包括：
- 默认频率限制测试
- 特定域名频率限制测试
- 获取使用情况测试
- 清除历史记录测试

## 代码修改统计

- 新增文件：1 个（[rate_limiter.py](file:///Users/tangruoqi/Documents/trae_projects/adata/adata/common/utils/rate_limiter.py)）
- 修改文件：2 个（[sunrequests.py](file:///Users/tangruoqi/Documents/trae_projects/adata/adata/common/utils/sunrequests.py)、[__init__.py](file:///Users/tangruoqi/Documents/trae_projects/adata/adata/__init__.py)）
- 代码行数：约 150 行（含注释和文档）
- 侵入性：极小（仅在 3 个文件中修改）

## 总结

这个频率限制功能实现优雅、代码简洁、功能完整，完全满足需求：

✅ 所有通过 request 获取数据的接口都加上频率限制  
✅ 同一个域名每分钟默认控制 30 次请求  
✅ 次数要求可以通过方法设置  
✅ 尽可能少改代码（仅修改 3 个文件）  
✅ 代码实现优雅（单例模式、滑动窗口算法、线程安全）
