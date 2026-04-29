import React, { useState, useMemo } from 'react';
import { View, Text, Image, ScrollView } from '@tarojs/components';
import styles from './index.module.scss';
import { gmvStats, trendData, categoryData, topProducts, tabs, subTabs } from '@/data/dashboard';

// 趋势图表组件
const TrendChart: React.FC = () => {
  const chartWidth = 600;
  const chartHeight = 200;
  const padding = { top: 20, right: 30, bottom: 40, left: 50 };

  const { path, areaPath, yLabels } = useMemo(() => {
    const values = trendData.map(d => d.value);
    const maxValue = Math.max(...values) * 1.1;
    const minValue = 0;

    const xScale = (index: number) => padding.left + (index / (trendData.length - 1)) * (chartWidth - padding.left - padding.right);
    const yScale = (value: number) => chartHeight - padding.bottom - ((value - minValue) / (maxValue - minValue)) * (chartHeight - padding.top - padding.bottom);

    // 生成平滑曲线路径
    let path = `M ${xScale(0)} ${yScale(values[0])}`;
    for (let i = 1; i < trendData.length; i++) {
      const x = xScale(i);
      const y = yScale(values[i]);
      const prevX = xScale(i - 1);
      const prevY = yScale(values[i - 1]);
      const cpX1 = prevX + (x - prevX) / 3;
      const cpX2 = prevX + 2 * (x - prevX) / 3;
      path += ` C ${cpX1} ${prevY}, ${cpX2} ${y}, ${x} ${y}`;
    }

    // 区域路径
    const areaPath = `${path} L ${xScale(trendData.length - 1)} ${chartHeight - padding.bottom} L ${xScale(0)} ${chartHeight - padding.bottom} Z`;

    // Y轴标签
    const yLabels = [0, 1, 2, 3, 4, 5].map(v => ({
      value: v,
      y: yScale(v)
    }));

    return { path, areaPath, yLabels };
  }, []);

  return (
    <View className={styles.chartContainer}>
      <svg className={styles.chartSvg} viewBox={`0 0 ${chartWidth} ${chartHeight}`}>
        {/* 渐变定义 */}
        <defs>
          <linearGradient id="areaGradient" x1="0%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%" stopColor="#8B5CF6" stopOpacity="0.3" />
            <stop offset="100%" stopColor="#8B5CF6" stopOpacity="0" />
          </linearGradient>
          <linearGradient id="lineGradient" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#8B5CF6" />
            <stop offset="100%" stopColor="#C084FC" />
          </linearGradient>
        </defs>

        {/* Y轴网格线 */}
        {yLabels.map((label, i) => (
          <g key={i}>
            <line
              x1={padding.left}
              y1={label.y}
              x2={chartWidth - padding.right}
              y2={