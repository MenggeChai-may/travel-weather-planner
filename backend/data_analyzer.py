#!/usr/bin/env python3
"""
数据分析引擎 - 支持Excel/CSV文件分析
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import json

@dataclass
class AnalysisResult:
    """分析结果数据结构"""
    file_name: str
    file_type: str
    row_count: int
    column_count: int
    columns: List[Dict[str, Any]]
    summary: Dict[str, Any]
    insights: List[str]
    trends: List[Dict[str, Any]]
    anomalies: List[Dict[str, Any]]
    recommendations: List[str]
    raw_data: Optional[pd.DataFrame] = None

class DataAnalyzer:
    """数据分析引擎"""
    
    def __init__(self):
        self.analysis_results = []
    
    def analyze_file(self, file_path: str, file_name: str) -> AnalysisResult:
        """分析单个文件"""
        # 读取文件
        if file_name.endswith('.csv'):
            df = pd.read_csv(file_path)
            file_type = 'CSV'
        elif file_name.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(file_path)
            file_type = 'Excel'
        else:
            raise ValueError(f"不支持的文件格式: {file_name}")
        
        # 基础信息
        row_count = len(df)
        column_count = len(df.columns)
        
        # 列信息分析
        columns = self._analyze_columns(df)
        
        # 数据摘要
        summary = self._generate_summary(df, columns)
        
        # 洞察发现
        insights = self._generate_insights(df, columns)
        
        # 趋势分析
        trends = self._analyze_trends(df, columns)
        
        # 异常检测
        anomalies = self._detect_anomalies(df, columns)
        
        # 建议
        recommendations = self._generate_recommendations(df, columns, insights, anomalies)
        
        return AnalysisResult(
            file_name=file_name,
            file_type=file_type,
            row_count=row_count,
            column_count=column_count,
            columns=columns,
            summary=summary,
            insights=insights,
            trends=trends,
            anomalies=anomalies,
            recommendations=recommendations,
            raw_data=df
        )
    
    def _analyze_columns(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """分析每列的数据特征"""
        columns = []
        
        for col in df.columns:
            col_info = {
                'name': col,
                'type': str(df[col].dtype),
                'null_count': int(df[col].isnull().sum()),
                'null_percentage': round(df[col].isnull().sum() / len(df) * 100, 2),
                'unique_count': int(df[col].nunique()),
            }
            
            # 数值型列统计
            if pd.api.types.is_numeric_dtype(df[col]):
                col_info.update({
                    'min': float(df[col].min()) if not pd.isna(df[col].min()) else None,
                    'max': float(df[col].max()) if not pd.isna(df[col].max()) else None,
                    'mean': float(df[col].mean()) if not pd.isna(df[col].mean()) else None,
                    'median': float(df[col].median()) if not pd.isna(df[col].median()) else None,
                    'std': float(df[col].std()) if not pd.isna(df[col].std()) else None,
                })
            
            # 分类型列统计
            elif pd.api.types.is_string_dtype(df[col]) or pd.api.types.is_categorical_dtype(df[col]):
                top_values = df[col].value_counts().head(5).to_dict()
                col_info['top_values'] = {str(k): int(v) for k, v in top_values.items()}
            
            columns.append(col_info)
        
        return columns
    
    def _generate_summary(self, df: pd.DataFrame, columns: List[Dict]) -> Dict[str, Any]:
        """生成数据摘要"""
        numeric_cols = [c for c in columns if 'mean' in c]
        categorical_cols = [c for c in columns if 'top_values' in c]
        
        summary = {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'numeric_columns': len(numeric_cols),
            'categorical_columns': len(categorical_cols),
            'completeness': round((1 - df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100, 2),
            'data_quality_score': self._calculate_quality_score(df, columns),
        }
        
        # 关键指标（假设有常见的业务指标列）
        key_metrics = self._extract_key_metrics(df, columns)
        if key_metrics:
            summary['key_metrics'] = key_metrics
        
        return summary
    
    def _calculate_quality_score(self, df: pd.DataFrame, columns: List[Dict]) -> int:
        """计算数据质量评分"""
        score = 100
        
        # 缺失值扣分
        for col in columns:
            if col['null_percentage'] > 0:
                score -= min(col['null_percentage'] * 0.5, 20)
        
        # 重复值扣分
        duplicate_ratio = df.duplicated().sum() / len(df) * 100
        score -= min(duplicate_ratio * 2, 15)
        
        return max(int(score), 0)
    
    def _extract_key_metrics(self, df: pd.DataFrame, columns: List[Dict]) -> Dict[str, Any]:
        """提取关键业务指标"""
        metrics = {}
        
        # 自动识别常见的指标列
        metric_patterns = {
            'gmv': ['gmv', 'GMV', '成交额', '销售额', 'revenue', 'sales'],
            'aac': ['aac', 'AAC', '月活', '买家', 'buyers', 'users'],
            'mac': ['mac', 'MAC', '消费者', 'customers'],
            'dac': ['dac', 'DAC', '日活', 'dau', 'DAU'],
            'conversion': ['conversion', '转化率', 'rate', '复购'],
        }
        
        for metric_type, patterns in metric_patterns.items():
            for col in columns:
                if any(pattern in col['name'].lower() for pattern in patterns):
                    if 'mean' in col:
                        metrics[metric_type] = {
                            'column': col['name'],
                            'value': col['mean'],
                            'total': float(df[col['name']].sum()) if not pd.isna(df[col['name']].sum()) else 0
                        }
                    break
        
        return metrics
    
    def _generate_insights(self, df: pd.DataFrame, columns: List[Dict]) -> List[str]:
        """生成数据洞察"""
        insights = []
        
        # 数据规模洞察
        insights.append(f"数据集包含 {len(df)} 行数据，{len(df.columns)} 个维度")
        
        # 数据质量洞察
        quality_score = self._calculate_quality_score(df, columns)
        if quality_score >= 90:
            insights.append(f"数据质量优秀 (评分: {quality_score}/100)，可直接用于分析")
        elif quality_score >= 70:
            insights.append(f"数据质量良好 (评分: {quality_score}/100)，建议清洗后使用")
        else:
            insights.append(f"数据质量需改进 (评分: {quality_score}/100)，存在较多缺失或异常值")
        
        # 数值型列洞察
        numeric_cols = [c for c in columns if 'mean' in c]
        if numeric_cols:
            insights.append(f"发现 {len(numeric_cols)} 个数值型指标，可用于量化分析")
            
            # 找出波动最大的指标
            max_std_col = max(numeric_cols, key=lambda x: x.get('std', 0) or 0)
            if max_std_col.get('std', 0) > 0:
                cv = max_std_col['std'] / max_std_col['mean'] if max_std_col['mean'] != 0 else 0
                insights.append(f"'{max_std_col['name']}' 波动最大 (变异系数: {cv:.2f})，建议重点关注")
        
        # 分类型列洞察
        categorical_cols = [c for c in columns if 'top_values' in c]
        if categorical_cols:
            insights.append(f"发现 {len(categorical_cols)} 个分类型维度，可用于分组对比")
        
        # 识别可能的地区/时间列
        region_cols = [c for c in columns if any(kw in c['name'].lower() for kw in ['region', '地区', 'country', '国家', 'city', '城市'])]
        if region_cols:
            insights.append(f"检测到地区维度: {', '.join([c['name'] for c in region_cols])}，可进行区域对比分析")
        
        time_cols = [c for c in columns if any(kw in c['name'].lower() for kw in ['time', '时间', 'date', '日期', 'month', '月', 'year', '年'])]
        if time_cols:
            insights.append(f"检测到时间维度: {', '.join([c['name'] for c in time_cols])}，可进行趋势分析")
        
        return insights
    
    def _analyze_trends(self, df: pd.DataFrame, columns: List[Dict]) -> List[Dict[str, Any]]:
        """分析趋势"""
        trends = []
        
        # 查找时间列
        time_cols = [c for c in columns if any(kw in c['name'].lower() for kw in ['time', '时间', 'date', '日期', 'month', '月'])]
        numeric_cols = [c for c in columns if 'mean' in c]
        
        if time_cols and numeric_cols:
            time_col = time_cols[0]['name']
            
            for num_col in numeric_cols[:3]:  # 只分析前3个数值列
                try:
                    # 按时间聚合
                    df[time_col] = pd.to_datetime(df[time_col], errors='coerce')
                    trend_data = df.groupby(df[time_col].dt.to_period('M'))[num_col['name']].mean().reset_index()
                    
                    if len(trend_data) > 1:
                        # 计算趋势
                        first_val = trend_data[num_col['name']].iloc[0]
                        last_val = trend_data[num_col['name']].iloc[-1]
                        change_pct = ((last_val - first_val) / first_val * 100) if first_val != 0 else 0
                        
                        trend_direction = '上升' if change_pct > 5 else ('下降' if change_pct < -5 else '平稳')
                        
                        trends.append({
                            'metric': num_col['name'],
                            'time_dimension': time_col,
                            'trend': trend_direction,
                            'change_percentage': round(change_pct, 2),
                            'periods': len(trend_data),
                            'start_value': round(first_val, 2),
                            'end_value': round(last_val, 2),
                        })
                except:
                    continue
        
        return trends
    
    def _detect_anomalies(self, df: pd.DataFrame, columns: List[Dict]) -> List[Dict[str, Any]]:
        """检测异常值"""
        anomalies = []
        
        numeric_cols = [c for c in columns if 'mean' in c]
        
        for col in numeric_cols:
            col_name = col['name']
            col_data = df[col_name].dropna()
            
            if len(col_data) > 0:
                # 使用IQR方法检测异常值
                Q1 = col_data.quantile(0.25)
                Q3 = col_data.quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outliers = col_data[(col_data < lower_bound) | (col_data > upper_bound)]
                
                if len(outliers) > 0:
                    outlier_pct = len(outliers) / len(col_data) * 100
                    
                    if outlier_pct > 5:
                        severity = 'high'
                    elif outlier_pct > 1:
                        severity = 'medium'
                    else:
                        severity = 'low'
                    
                    anomalies.append({
                        'column': col_name,
                        'anomaly_count': int(len(outliers)),
                        'anomaly_percentage': round(outlier_pct, 2),
                        'severity': severity,
                        'description': f"'{col_name}' 存在 {len(outliers)} 个异常值 ({outlier_pct:.1f}%)"
                    })
        
        return anomalies
    
    def _generate_recommendations(self, df: pd.DataFrame, columns: List[Dict], 
                                   insights: List[str], anomalies: List[Dict]) -> List[str]:
        """生成建议"""
        recommendations = []
        
        # 基于数据质量的建议
        quality_score = self._calculate_quality_score(df, columns)
        if quality_score < 80:
            recommendations.append("建议进行数据清洗，处理缺失值和异常值后再进行深入分析")
        
        # 基于异常值的建议
        high_severity_anomalies = [a for a in anomalies if a['severity'] == 'high']
        if high_severity_anomalies:
            recommendations.append(f"发现 {len(high_severity_anomalies)} 个高严重度异常，建议核查数据准确性")
        
        # 基于列类型的建议
        numeric_cols = [c for c in columns if 'mean' in c]
        if len(numeric_cols) >= 2:
            recommendations.append("建议进行相关性分析，探索指标间的关联关系")
        
        # 基于地区/时间的建议
        region_cols = [c for c in columns if any(kw in c['name'].lower() for kw in ['region', '地区', 'country'])]
        if region_cols:
            recommendations.append("建议进行区域对比分析，识别表现优异和待改进的地区")
        
        # 通用建议
        recommendations.append("建议定期监控核心指标变化，建立数据驱动的决策机制")
        
        return recommendations
    
    def generate_report(self, results: List[AnalysisResult]) -> Dict[str, Any]:
        """生成综合分析报告"""
        report = {
            'generated_at': datetime.now().isoformat(),
            'file_count': len(results),
            'files': [],
            'overall_summary': {},
            'cross_file_insights': [],
            'recommendations': []
        }
        
        for result in results:
            report['files'].append({
                'name': result.file_name,
                'type': result.file_type,
                'rows': result.row_count,
                'columns': result.column_count,
                'insights': result.insights,
                'key_metrics': result.summary.get('key_metrics', {}),
                'trends': result.trends,
                'anomalies': result.anomalies,
                'recommendations': result.recommendations
            })
        
        # 跨文件洞察
        if len(results) > 1:
            report['cross_file_insights'] = self._generate_cross_file_insights(results)
        
        return report
    
    def _generate_cross_file_insights(self, results: List[AnalysisResult]) -> List[str]:
        """生成跨文件洞察"""
        insights = []
        
        total_rows = sum(r.row_count for r in results)
        insights.append(f"共分析 {len(results)} 个文件，总计 {total_rows} 条数据记录")
        
        # 对比文件间的指标
        metrics_by_file = {}
        for result in results:
            if 'key_metrics' in result.summary:
                metrics_by_file[result.file_name] = result.summary['key_metrics']
        
        if len(metrics_by_file) > 1:
            insights.append("检测到多个文件包含业务指标，建议进行横向对比分析")
        
        return insights

# 单例模式
analyzer = DataAnalyzer()
