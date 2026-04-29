#!/usr/bin/env python3
"""
API客户端模块 - 提供可靠的API调用机制
包含：超时监控、重试机制、缓存策略、性能指标收集
"""

import requests
import time
import json
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Callable, List
from dataclasses import dataclass, field
from enum import Enum
import threading
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class APISource(Enum):
    """API数据源类型"""
    REAL = "real_api"
    CACHE = "cache"
    TIMEOUT = "timeout"
    ERROR = "error"


@dataclass
class APIRequestMetrics:
    """API请求指标数据"""
    request_id: str
    endpoint: str
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_ms: Optional[float] = None
    success: bool = False
    timeout: bool = False
    error_message: Optional[str] = None
    retry_count: int = 0
    data_source: APISource = APISource.ERROR
    response_size: int = 0
    
    def complete(self, success: bool, error_message: str = None, timeout: bool = False):
        """完成请求记录"""
        self.end_time = datetime.now()
        self.duration_ms = (self.end_time - self.start_time).total_seconds() * 1000
        self.success = success
        self.error_message = error_message
        self.timeout = timeout
        
    def to_dict(self) -> Dict[str, Any]:
        return {
            "request_id": self.request_id,
            "endpoint": self.endpoint,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_ms": round(self.duration_ms, 2) if self.duration_ms else None,
            "success": self.success,
            "timeout": self.timeout,
            "retry_count": self.retry_count,
            "data_source": self.data_source.value,
            "response_size": self.response_size
        }


class APIMetricsCollector:
    """API指标收集器 - 单例模式"""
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
        self._metrics: List[APIRequestMetrics] = []
        self._max_metrics_size = 1000
        self._lock = threading.Lock()
        
    def record(self, metrics: APIRequestMetrics):
        """记录指标"""
        with self._lock:
            self._metrics.append(metrics)
            # 限制存储数量，防止内存溢出
            if len(self._metrics) > self._max_metrics_size:
                self._metrics = self._metrics[-self._max_metrics_size:]
    
    def get_statistics(self, window_minutes: int = 60) -> Dict[str, Any]:
        """获取统计信息"""
        with self._lock:
            cutoff_time = datetime.now() - timedelta(minutes=window_minutes)
            recent_metrics = [m for m in self._metrics if m.start_time > cutoff_time]
            
            if not recent_metrics:
                return {
                    "total_requests": 0,
                    "success_rate": 0,
                    "timeout_rate": 0,
                    "avg_response_time_ms": 0,
                    "max_response_time_ms": 0,
                    "min_response_time_ms": 0
                }
            
            total = len(recent_metrics)
            successful = sum(1 for m in recent_metrics if m.success)
            timeouts = sum(1 for m in recent_metrics if m.timeout)
            durations = [m.duration_ms for m in recent_metrics if m.duration_ms is not None]
            
            return {
                "total_requests": total,
                "success_rate": round(successful / total * 100, 2),
                "timeout_rate": round(timeouts / total * 100, 2),
                "avg_response_time_ms": round(sum(durations) / len(durations), 2) if durations else 0,
                "max_response_time_ms": round(max(durations), 2) if durations else 0,
                "min_response_time_ms": round(min(durations), 2) if durations else 0,
                "data_source_breakdown": self._get_source_breakdown(recent_metrics)
            }
    
    def _get_source_breakdown(self, metrics: List[APIRequestMetrics]) -> Dict[str, int]:
        """获取数据源分布"""
        breakdown = {}
        for source in APISource:
            count = sum(1 for m in metrics if m.data_source == source)
            if count > 0:
                breakdown[source.value] = count
        return breakdown
    
    def get_recent_metrics(self, count: int = 10) -> List[Dict]:
        """获取最近的指标记录"""
        with self._lock:
            return [m.to_dict() for m in self._metrics[-count:]]


class APICache:
    """API缓存管理器"""
    
    def __init__(self, default_ttl_seconds: int = 300):
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._default_ttl = default_ttl_seconds
        self._lock = threading.Lock()
    
    def _generate_key(self, endpoint: str, params: Dict) -> str:
        """生成缓存键"""
        key_data = f"{endpoint}:{json.dumps(params, sort_keys=True)}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get(self, endpoint: str, params: Dict) -> Optional[Any]:
        """获取缓存数据"""
        key = self._generate_key(endpoint, params)
        with self._lock:
            if key in self._cache:
                entry = self._cache[key]
                if datetime.now() < entry["expires_at"]:
                    logger.info(f"Cache hit for {endpoint}")
                    return entry["data"]
                else:
                    # 过期，删除
                    del self._cache[key]
        return None
    
    def set(self, endpoint: str, params: Dict, data: Any, ttl_seconds: int = None):
        """设置缓存数据"""
        key = self._generate_key(endpoint, params)
        ttl = ttl_seconds or self._default_ttl
        with self._lock:
            self._cache[key] = {
                "data": data,
                "expires_at": datetime.now() + timedelta(seconds=ttl),
                "created_at": datetime.now()
            }
    
    def clear(self):
        """清空缓存"""
        with self._lock:
            self._cache.clear()
    
    def get_stats(self) -> Dict[str, int]:
        """获取缓存统计"""
        with self._lock:
            now = datetime.now()
            total = len(self._cache)
            expired = sum(1 for entry in self._cache.values() if entry["expires_at"] < now)
            valid = total - expired
            return {
                "total_entries": total,
                "valid_entries": valid,
                "expired_entries": expired
            }


class ReliableAPIClient:
    """
    可靠的API客户端
    功能：超时监控、重试机制、缓存、性能指标收集
    """
    
    def __init__(
        self,
        timeout_seconds: float = 10.0,
        max_retries: int = 3,
        retry_delay_base: float = 1.0,
        enable_cache: bool = True,
        cache_ttl_seconds: int = 300
    ):
        self.timeout = timeout_seconds
        self.max_retries = max_retries
        self.retry_delay_base = retry_delay_base
        self.enable_cache = enable_cache
        self.cache = APICache(cache_ttl_seconds) if enable_cache else None
        self.metrics_collector = APIMetricsCollector()
        
    def _generate_request_id(self) -> str:
        """生成请求ID"""
        return hashlib.md5(f"{time.time()}{threading.current_thread().ident}".encode()).hexdigest()[:12]
    
    def _calculate_retry_delay(self, attempt: int) -> float:
        """计算指数退避延迟"""
        import random
        # 指数退避: base * 2^attempt + 随机抖动
        delay = self.retry_delay_base * (2 ** attempt)
        jitter = random.uniform(0, 0.5)  # 0-0.5秒的随机抖动
        return delay + jitter
    
    def request(
        self,
        method: str,
        url: str,
        params: Dict = None,
        headers: Dict = None,
        use_cache: bool = True,
        cache_ttl: int = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        发起可靠的API请求
        
        Returns:
            {
                "success": bool,
                "data": Any,
                "error": str,
                "timeout": bool,
                "data_source": str,
                "metrics": APIRequestMetrics
            }
        """
        request_id = self._generate_request_id()
        metrics = APIRequestMetrics(
            request_id=request_id,
            endpoint=url,
            start_time=datetime.now()
        )
        
        # 检查缓存
        if self.enable_cache and use_cache and method.upper() == "GET":
            cached_data = self.cache.get(url, params or {})
            if cached_data is not None:
                metrics.complete(success=True)
                metrics.data_source = APISource.CACHE
                self.metrics_collector.record(metrics)
                return {
                    "success": True,
                    "data": cached_data,
                    "error": None,
                    "timeout": False,
                    "data_source": APISource.CACHE.value,
                    "metrics": metrics
                }
        
        # 发起请求（带重试）
        last_error = None
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Request {request_id}: Attempt {attempt + 1}/{self.max_retries} to {url}")
                
                response = requests.request(
                    method=method,
                    url=url,
                    params=params,
                    headers=headers,
                    timeout=self.timeout,
                    **kwargs
                )
                
                response.raise_for_status()
                data = response.json()
                
                # 成功
                metrics.complete(success=True)
                metrics.retry_count = attempt
                metrics.data_source = APISource.REAL
                metrics.response_size = len(response.content)
                self.metrics_collector.record(metrics)
                
                # 缓存结果
                if self.enable_cache and use_cache and method.upper() == "GET":
                    self.cache.set(url, params or {}, data, cache_ttl)
                
                return {
                    "success": True,
                    "data": data,
                    "error": None,
                    "timeout": False,
                    "data_source": APISource.REAL.value,
                    "metrics": metrics
                }
                
            except requests.exceptions.Timeout as e:
                last_error = f"Timeout after {self.timeout}s"
                metrics.timeout = True
                logger.warning(f"Request {request_id}: Timeout on attempt {attempt + 1}")
                
                if attempt < self.max_retries - 1:
                    delay = self._calculate_retry_delay(attempt)
                    logger.info(f"Request {request_id}: Retrying in {delay:.2f}s...")
                    time.sleep(delay)
                
            except requests.exceptions.RequestException as e:
                last_error = str(e)
                logger.error(f"Request {request_id}: Request error - {e}")
                
                if attempt < self.max_retries - 1:
                    delay = self._calculate_retry_delay(attempt)
                    time.sleep(delay)
        
        # 所有重试都失败
        metrics.complete(success=False, error_message=last_error, timeout=metrics.timeout)
        self.metrics_collector.record(metrics)
        
        return {
            "success": False,
            "data": None,
            "error": last_error,
            "timeout": metrics.timeout,
            "data_source": APISource.TIMEOUT.value if metrics.timeout else APISource.ERROR.value,
            "metrics": metrics
        }
    
    def get(self, url: str, params: Dict = None, **kwargs) -> Dict[str, Any]:
        """GET请求快捷方法"""
        return self.request("GET", url, params=params, **kwargs)
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """获取指标摘要"""
        return self.metrics_collector.get_statistics()
    
    def get_recent_requests(self, count: int = 10) -> List[Dict]:
        """获取最近请求记录"""
        return self.metrics_collector.get_recent_metrics(count)
    
    def clear_cache(self):
        """清空缓存"""
        if self.cache:
            self.cache.clear()


# 全局API客户端实例
api_client = ReliableAPIClient(
    timeout_seconds=15.0,  # 15秒超时
    max_retries=3,         # 最多重试3次
    retry_delay_base=1.0,  # 基础延迟1秒
    enable_cache=True,     # 启用缓存
    cache_ttl_seconds=600  # 缓存10分钟
)
