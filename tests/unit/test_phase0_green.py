"""
TDD GREEN Phase Tests for Phase 0: 基盤構築
目的: GREEN Phase実装が正常に動作することを検証
"""
import pytest
import time
from src.core.feature_flags import FeatureFlags, FeatureFlagManager
from src.core.adaptive_logbuffer import AdaptiveLogBuffer
from src.adapters.serena_adapter import SerenaAdapter
from src.adapters.quality_gate import QualityGateAdapter
from src.monitoring.performance_monitor import PerformanceMonitor
from src.monitoring.quality_monitor import QualityMonitor
from src.monitoring.baseline_measurement import BaselineMeasurement


class TestFeatureFlagsGreen:
    """Feature Flags GREEN Phase Tests"""
    
    @pytest.mark.tdd_green
    def test_feature_flags_creation_success(self):
        """FeatureFlags作成テスト (GREEN: 正常動作)"""
        flags = FeatureFlags()
        expected_flags = {
            'adaptive_logbuffer': False,
            'lsp_hybrid': False,
            'serena_alternative': False,
        }
        assert flags.get_all_flags() == expected_flags
    
    @pytest.mark.tdd_green
    def test_dynamic_flag_switching_success(self):
        """動的フラグ切り替えテスト (GREEN: 正常動作)"""
        flags = FeatureFlags()
        original_state = flags.is_enabled('adaptive_logbuffer')
        flags.toggle('adaptive_logbuffer')
        assert flags.is_enabled('adaptive_logbuffer') != original_state
    
    @pytest.mark.tdd_green
    def test_feature_flag_manager_success(self):
        """FeatureFlagManager動作テスト"""
        manager = FeatureFlagManager()
        flags = manager.get_flags()
        assert flags is not None
        assert hasattr(flags, 'get_all_flags')
        
        manager.enable_phase(1)
        assert flags.is_enabled('adaptive_logbuffer') == True
        
        manager.disable_phase(1)
        assert flags.is_enabled('adaptive_logbuffer') == False


class TestAdaptiveLogBufferGreen:
    """AdaptiveLogBuffer GREEN Phase Tests"""
    
    @pytest.mark.tdd_green
    def test_adaptive_logbuffer_creation_success(self):
        """AdaptiveLogBuffer作成テスト (GREEN: 正常動作)"""
        buffer = AdaptiveLogBuffer()
        assert buffer.initial_size == 10000
        assert buffer.max_size == 100000
        assert buffer.current_size == 10000
    
    @pytest.mark.tdd_green
    def test_buffer_add_and_get_lines(self):
        """Buffer line操作テスト"""
        buffer = AdaptiveLogBuffer()
        test_lines = ["line 1", "line 2", "line 3"]
        
        for line in test_lines:
            buffer.add_line(line)
        
        retrieved_lines = buffer.get_lines()
        assert len(retrieved_lines) == 3
        assert retrieved_lines == test_lines
    
    @pytest.mark.tdd_green
    def test_buffer_resize_functionality(self):
        """Buffer resize機能テスト"""
        buffer = AdaptiveLogBuffer()
        original_size = buffer.current_size
        
        # Resize to smaller size
        success = buffer.resize_buffer(5000)
        assert success == True
        assert buffer.current_size == 5000
        
        # Resize beyond max should fail
        success = buffer.resize_buffer(200000)
        assert success == False


class TestPerformanceMonitorGreen:
    """PerformanceMonitor GREEN Phase Tests"""
    
    @pytest.mark.tdd_green
    def test_performance_monitor_creation_success(self):
        """PerformanceMonitor作成テスト (GREEN: 正常動作)"""
        monitor = PerformanceMonitor()
        metrics = monitor.get_current_metrics()
        expected_metrics = ['response_time', 'memory_usage', 'cpu_usage', 'success_rate', 'timestamp']
        assert all(metric in metrics for metric in expected_metrics)
    
    @pytest.mark.tdd_green
    def test_monitor_execution_context_manager(self):
        """Monitor execution context manager テスト"""
        monitor = PerformanceMonitor()
        
        with monitor.monitor_execution():
            time.sleep(0.01)  # Simulate work
        
        # Should record the execution
        summary = monitor.get_performance_summary()
        assert summary['total_operations'] > 0
    
    @pytest.mark.tdd_green
    def test_performance_metrics_with_feature_flags(self):
        """Feature Flag統合テスト"""
        flags = FeatureFlags()
        flags.set_flag('adaptive_logbuffer', True)
        
        monitor = PerformanceMonitor(feature_flags=flags)
        metrics = monitor.get_metrics_with_flags()
        
        assert 'active_features' in metrics
        assert 'adaptive_logbuffer' in metrics['active_features']


class TestQualityMonitorGreen:
    """QualityMonitor GREEN Phase Tests"""
    
    @pytest.mark.tdd_green
    def test_quality_monitor_creation_success(self):
        """QualityMonitor作成テスト (GREEN: 正常動作)"""
        monitor = QualityMonitor()
        quality_score = monitor.calculate_quality_score()
        assert isinstance(quality_score, float)
        assert 0.0 <= quality_score <= 100.0
    
    @pytest.mark.tdd_green
    def test_quality_metrics_comprehensive(self):
        """品質メトリクス包括テスト"""
        monitor = QualityMonitor()
        metrics = monitor.get_quality_metrics()
        
        expected_keys = [
            'overall_quality_score', 'code_coverage', 'test_pass_rate',
            'performance_quality', 'quality_trend', 'timestamp'
        ]
        assert all(key in metrics for key in expected_keys)
    
    @pytest.mark.tdd_green
    def test_quality_violations_detection(self):
        """品質違反検出テスト"""
        monitor = QualityMonitor()
        violations = monitor.get_quality_violations()
        assert isinstance(violations, list)
        # Some violations expected in minimal implementation


class TestBaselineMeasurementGreen:
    """BaselineMeasurement GREEN Phase Tests"""
    
    @pytest.mark.tdd_green
    def test_baseline_measurement_creation_success(self):
        """BaselineMeasurement作成テスト (GREEN: 正常動作)"""
        baseline = BaselineMeasurement()
        results = baseline.measure_current_performance()
        assert 'serena_response_time' in results
        assert 'memory_usage' in results
        assert 'success_rate' in results
    
    @pytest.mark.tdd_green
    def test_serena_performance_measurement(self):
        """Serenaパフォーマンス測定テスト"""
        baseline = BaselineMeasurement()
        results = baseline.measure_serena_performance()
        
        expected_keys = [
            'serena_response_time', 'memory_usage', 'cpu_usage', 'success_rate',
            'lsp_response_time', 'analysis_time', 'output_generation_time',
            'symbols_analyzed', 'files_processed'
        ]
        assert all(key in results for key in expected_keys)
    
    @pytest.mark.tdd_green
    def test_baseline_comparison_functionality(self):
        """ベースライン比較機能テスト"""
        baseline = BaselineMeasurement()
        baseline.set_baseline()
        
        comparison = baseline.get_baseline_comparison()
        assert comparison['comparison_available'] == True
        assert 'current_vs_baseline' in comparison


class TestSerenaAdapterGreen:
    """SerenaAdapter GREEN Phase Tests"""
    
    @pytest.mark.tdd_green
    def test_serena_adapter_creation_success(self):
        """SerenaAdapter作成テスト (GREEN: 正常動作)"""
        adapter = SerenaAdapter()
        result = adapter.execute_serena_command("analyze", {"target": "test_file.py"})
        assert 'status' in result
        assert 'data' in result
        assert result['status'] == 'success'
    
    @pytest.mark.tdd_green
    def test_serena_command_processing(self):
        """Serenaコマンド処理テスト"""
        adapter = SerenaAdapter()
        
        # Test different commands
        commands = ['analyze', 'search', 'refactor', 'symbols']
        for command in commands:
            result = adapter.execute_serena_command(command, {'test': 'data'})
            assert result['status'] == 'success'
            assert 'data' in result
    
    @pytest.mark.tdd_green
    def test_serena_adapter_with_feature_flags(self):
        """SerenaAdapter Feature Flag統合テスト"""
        flags = FeatureFlags()
        adapter = SerenaAdapter(feature_flags=flags)
        
        # Test adaptive mode
        assert adapter.enable_adaptive_mode() == True
        assert adapter.disable_adaptive_mode() == True
        
        # Test compatibility info
        info = adapter.get_compatibility_info()
        assert info['serena_compatible'] == True
        assert 'supported_commands' in info


class TestQualityGateAdapterGreen:
    """QualityGateAdapter GREEN Phase Tests"""
    
    @pytest.mark.tdd_green
    def test_quality_gate_adapter_creation_success(self):
        """QualityGateAdapter作成テスト (GREEN: 正常動作)"""
        quality_monitor = QualityMonitor()
        quality_gate = QualityGateAdapter(monitor=quality_monitor)
        
        gate_result = quality_gate.execute_quality_check()
        assert 'passed' in gate_result
        assert 'score' in gate_result
        assert 'violations' in gate_result
    
    @pytest.mark.tdd_green
    def test_quality_gate_threshold_management(self):
        """品質ゲート閾値管理テスト"""
        gate = QualityGateAdapter()
        
        # Test threshold setting
        assert gate.set_quality_threshold('code_coverage', 95.0) == True
        assert gate.set_quality_threshold('invalid_metric', 95.0) == False
        
        thresholds = gate.get_quality_thresholds()
        assert thresholds['code_coverage'] == 95.0
    
    @pytest.mark.tdd_green
    def test_quality_gate_status_tracking(self):
        """品質ゲート状態追跡テスト"""
        gate = QualityGateAdapter()
        
        # Execute a check to create history
        gate.execute_quality_check()
        
        status = gate.get_quality_gate_status()
        assert 'status' in status
        assert 'last_check' in status
        assert 'pass_rate' in status


class TestIntegrationGreen:
    """統合テスト GREEN Phase"""
    
    @pytest.mark.tdd_green
    def test_full_system_integration(self):
        """全システム統合テスト"""
        # Create all components
        flags = FeatureFlags()
        buffer = AdaptiveLogBuffer()
        perf_monitor = PerformanceMonitor(feature_flags=flags)
        quality_monitor = QualityMonitor(monitor=perf_monitor)
        baseline = BaselineMeasurement()
        serena_adapter = SerenaAdapter(feature_flags=flags)
        quality_gate = QualityGateAdapter(monitor=quality_monitor)
        
        # Test integration workflow
        flags.set_flag('adaptive_logbuffer', True)
        
        with perf_monitor.monitor_execution():
            result = serena_adapter.execute_serena_command('analyze', {'target': 'test.py'})
            buffer.add_line(f"Analysis result: {result['status']}")
        
        measurement = baseline.measure_current_performance()
        gate_result = quality_gate.execute_quality_check()
        
        # Verify integration
        assert result['status'] == 'success'
        assert len(buffer.get_lines()) > 0
        assert 'serena_response_time' in measurement
        assert 'passed' in gate_result
        
        # Verify feature flag integration
        metrics = perf_monitor.get_metrics_with_flags()
        assert 'adaptive_logbuffer' in metrics.get('active_features', [])