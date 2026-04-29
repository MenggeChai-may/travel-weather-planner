#!/usr/bin/env python3
"""
API客户端单元测试和集成测试
"""

import unittest
import time
import threading
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta

from api_client import (
    ReliableAPIClient,
    APICache,
    APIMetricsCollector,
    APIRequestMetrics,
    APISource,
    api_client
)


class TestAPICache(unittest.TestCase):
    """API缓存测试"""
    
    def setUp(self):
        self.cache = APICache(default_ttl_seconds=2)
    
    def test_cache_set_and_get(self):
        """测试缓存设置和获取"""
        endpoint = "https://api.example.com/test"
        params = {"key": "value"}
        data = {"result": "success"}
        
        # 设置缓存
        self.cache.set(endpoint, params, data)
        
        # 获取缓存
        cached = self.cache.get(endpoint, params)
        self.assertEqual(cached, data)
    
    def test_cache_expiration(self):
        """测试缓存过期"""
        endpoint = "https://api.example.com/test"
        params = {"key": "value"}
        data = {"result": "success"}
        
        # 设置缓存（2秒过期）
        self.cache.set(endpoint, params, data, ttl_seconds=1)
        
        # 立即获取应该存在
        self.assertIsNotNone(self.cache.get(endpoint, params))
        
        # 等待过期
        time.sleep(1.5)
        
        # 过期后应该返回None
        self.assertIsNone(self.cache.get(endpoint, params))
    
    def test_cache_stats(self):
        """测试缓存统计"""
        self.cache.set("url1", {"a": 1}, "data1")
        self.cache.set("url2", {"b": 2}, "data2")
        
        stats = self.cache.get_stats()
        self.assertEqual(stats["total_entries"], 2)
        self.assertEqual(stats["valid_entries"], 2)
        self.assertEqual(stats["expired_entries"], 0)


class TestAPIMetricsCollector(unittest.TestCase):
    """API指标收集器测试"""
    
    def setUp(self):
        self.collector = APIMetricsCollector()
        self.collector._metrics = []  # 清空已有数据
    
    def test_record_and_get_statistics(self):
        """测试记录和获取统计信息"""
        # 创建成功请求指标
        success_metric = APIRequestMetrics(
            request_id="test1",
            endpoint="https://api.example.com",
            start_time=datetime.now()
        )
        success_metric.complete(success=True, duration_ms=100)
        success_metric.data_source = APISource.REAL
        self.collector.record(success_metric)
        
        # 创建超时请求指标
        timeout_metric = APIRequestMetrics(
            request_id="test2",
            endpoint="https://api.example.com",
            start_time=datetime.now()
        )
        timeout_metric.complete(success=False, timeout=True, duration_ms=10000)
        timeout_metric.data_source = APISource.TIMEOUT
        self.collector.record(timeout_metric)
        
        # 获取统计
        stats = self.collector.get_statistics(window_minutes=60)
        
        self.assertEqual(stats["total_requests"], 2)
        self.assertEqual(stats["success_rate"], 50.0)
        self.assertEqual(stats["timeout_rate"], 50.0)
    
    def test_get_recent_metrics(self):
        """测试获取最近指标"""
        for i in range(15):
            metric = APIRequestMetrics(
                request_id=f"test{i}",
                endpoint="https://api.example.com",
                start_time=datetime.now()
            )
            metric.complete(success=True)
            self.collector.record(metric)
        
        # 获取最近10条
        recent = self.collector.get_recent_metrics(10)
        self.assertEqual(len(recent), 10)


class TestReliableAPIClient(unittest.TestCase):
    """可靠API客户端测试"""
    
    def setUp(self):
        self.client = ReliableAPIClient(
            timeout_seconds=5.0,
            max_retries=2,
            retry_delay_base=0.1,
            enable_cache=False  # 禁用缓存以便测试
        )
    
    @patch('api_client.requests.request')
    def test_successful_request(self, mock_request):
        """测试成功请求"""
        # 模拟成功响应
        mock_response = Mock()
        mock_response.json.return_value = {"data": "test"}
        mock_response.content = b'{"data": "test"}'
        mock_response.raise_for_status = Mock()
        mock_request.return_value = mock_response
        
        result = self.client.get("https://api.example.com/test")
        
        self.assertTrue(result["success"])
        self.assertEqual(result["data"], {"data": "test"})
        self.assertEqual(result["data_source"], APISource.REAL.value)
        self.assertIsNotNone(result["metrics"])
    
    @patch('api_client.requests.request')
    def test_timeout_with_retry(self, mock_request):
        """测试超时重试"""
        import requests
        
        # 模拟超时异常
        mock_request.side_effect = requests.exceptions.Timeout("Connection timeout")
        
        result = self.client.get("https://api.example.com/test")
        
        self.assertFalse(result["success"])
        self.assertTrue(result["timeout"])
        self.assertEqual(result["data_source"], APISource.TIMEOUT.value)
        # 验证重试了2次
        self.assertEqual(mock_request.call_count, 2)
    
    @patch('api_client.requests.request')
    def test_retry_with_eventual_success(self, mock_request):
        """测试最终成功的重试"""
        import requests
        
        # 第一次失败，第二次成功
        mock_response = Mock()
        mock_response.json.return_value = {"data": "success"}
        mock_response.content = b'{"data": "success"}'
        mock_response.raise_for_status = Mock()
        
        mock_request.side_effect = [
            requests.exceptions.Timeout("Timeout"),
            mock_response
        ]
        
        result = self.client.get("https://api.example.com/test")
        
        self.assertTrue(result["success"])
        self.assertEqual(result["data"], {"data": "success"})
        self.assertEqual(mock_request.call_count, 2)
    
    def test_calculate_retry_delay(self):
        """测试重试延迟计算"""
        # 测试指数退避
        delay0 = self.client._calculate_retry_delay(0)
        delay1 = self.client._calculate_retry_delay(1)
        delay2 = self.client._calculate_retry_delay(2)
        
        # 延迟应该递增（考虑随机抖动）
        self.assertGreater(delay1, delay0)
        self.assertGreater(delay2, delay1)
        
        # 延迟应该在合理范围内
        self.assertGreaterEqual(delay0, 0.1)  # 基础延迟
        self.assertLess(delay2, 1.0)  # 最大延迟应该小于1秒（基础0.1 * 2^2 + 抖动）


class TestIntegration(unittest.TestCase):
    """集成测试"""
    
    def test_end_to_end_with_cache(self):
        """测试端到端流程（带缓存）"""
        client = ReliableAPIClient(
            timeout_seconds=5.0,
            max_retries=1,
            enable_cache=True,
            cache_ttl_seconds=60
        )
        
        with patch('api_client.requests.request') as mock_request:
            # 模拟成功响应
            mock_response = Mock()
            mock_response.json.return_value = {"weather": "sunny"}
            mock_response.content = b'{"weather": "sunny"}'
            mock_response.raise_for_status = Mock()
            mock_request.return_value = mock_response
            
            # 第一次请求
            result1 = client.get("https://api.example.com/weather")
            self.assertTrue(result1["success"])
            self.assertEqual(result1["data_source"], APISource.REAL.value)
            
            # 第二次请求（应该从缓存获取）
            result2 = client.get("https://api.example.com/weather")
            self.assertTrue(result2["success"])
            self.assertEqual(result2["data_source"], APISource.CACHE.value)
            
            # 验证只发起了一次实际请求
            self.assertEqual(mock_request.call_count, 1)
    
    def test_metrics_collection(self):
        """测试指标收集集成"""
        client = ReliableAPIClient(enable_cache=False)
        
        with patch('api_client.requests.request') as mock_request:
            # 模拟成功响应
            mock_response = Mock()
            mock_response.json.return_value = {"data": "test"}
            mock_response.content = b'{"data": "test"}'
            mock_response.raise_for_status = Mock()
            mock_request.return_value = mock_response
            
            # 发起多个请求
            for _ in range(5):
                client.get("https://api.example.com/test")
            
            # 获取指标摘要
            summary = client.get_metrics_summary()
            
            self.assertEqual(summary["total_requests"], 5)
            self.assertEqual(summary["success_rate"], 100.0)
            self.assertEqual(summary["timeout_rate"], 0.0)


class TestThreadSafety(unittest.TestCase):
    """线程安全测试"""
    
    def test_concurrent_cache_access(self):
        """测试并发缓存访问"""
        cache = APICache()
        errors = []
        
        def writer():
            try:
                for i in range(100):
                    cache.set(f"key{i}", {"id": i}, f"data{i}")
            except Exception as e:
                errors.append(e)
        
        def reader():
            try:
                for i in range(100):
                    cache.get(f"key{i}", {"id": i})
            except Exception as e:
                errors.append(e)
        
        # 创建多个读写线程
        threads = []
        for _ in range(5):
            threads.append(threading.Thread(target=writer))
            threads.append(threading.Thread(target=reader))
        
        # 启动所有线程
        for t in threads:
            t.start()
        
        # 等待所有线程完成
        for t in threads:
            t.join()
        
        # 验证没有错误
        self.assertEqual(len(errors), 0)


class TestErrorHandling(unittest.TestCase):
    """错误处理测试"""
    
    @patch('api_client.requests.request')
    def test_network_error_handling(self, mock_request):
        """测试网络错误处理"""
        import requests
        
        mock_request.side_effect = requests.exceptions.ConnectionError("Network error")
        
        client = ReliableAPIClient(max_retries=1, enable_cache=False)
        result = client.get("https://api.example.com/test")
        
        self.assertFalse(result["success"])
        self.assertFalse(result["timeout"])
        self.assertEqual(result["data_source"], APISource.ERROR.value)
    
    @patch('api_client.requests.request')
    def test_http_error_handling(self, mock_request):
        """测试HTTP错误处理"""
        import requests
        
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("500 Error")
        mock_request.return_value = mock_response
        
        client = ReliableAPIClient(max_retries=1, enable_cache=False)
        result = client.get("https://api.example.com/test")
        
        self.assertFalse(result["success"])


def run_tests():
    """运行所有测试"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # 添加所有测试类
    suite.addTests(loader.loadTestsFromTestCase(TestAPICache))
    suite.addTests(loader.loadTestsFromTestCase(TestAPIMetricsCollector))
    suite.addTests(loader.loadTestsFromTestCase(TestReliableAPIClient))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestThreadSafety))
    suite.addTests(loader.loadTestsFromTestCase(TestErrorHandling))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    exit(0 if success else 1)
