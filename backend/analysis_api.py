#!/usr/bin/env python3
"""
数据分析 API 服务
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import uuid
import json
from datetime import datetime
from data_analyzer import analyzer, AnalysisResult
import threading
import time

app = Flask(__name__)
CORS(app)

# 配置
UPLOAD_FOLDER = '/tmp/data_analysis_uploads'
RESULTS_FOLDER = '/tmp/data_analysis_results'
ALLOWED_EXTENSIONS = {'xlsx', 'xls', 'csv'}

# 确保目录存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)

# 分析任务存储
analysis_tasks = {}


def allowed_file(filename):
    """检查文件类型是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/api/analysis/upload', methods=['POST'])
def upload_files():
    """上传文件接口"""
    if 'files' not in request.files:
        return jsonify({'error': '没有文件被上传'}), 400
    
    files = request.files.getlist('files')
    uploaded_files = []
    
    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_id = str(uuid.uuid4())
            file_path = os.path.join(UPLOAD_FOLDER, f"{file_id}_{filename}")
            file.save(file_path)
            
            uploaded_files.append({
                'file_id': file_id,
                'original_name': filename,
                'saved_path': file_path,
                'size': os.path.getsize(file_path)
            })
    
    return jsonify({
        'success': True,
        'message': f'成功上传 {len(uploaded_files)} 个文件',
        'files': uploaded_files
    })


@app.route('/api/analysis/start', methods=['POST'])
def start_analysis():
    """开始分析任务"""
    data = request.json
    file_ids = data.get('file_ids', [])
    
    if not file_ids:
        return jsonify({'error': '未指定要分析的文件'}), 400
    
    # 创建分析任务
    task_id = str(uuid.uuid4())
    task = {
        'id': task_id,
        'status': 'pending',
        'progress': 0,
        'file_ids': file_ids,
        'results': None,
        'created_at': datetime.now().isoformat(),
        'completed_at': None
    }
    analysis_tasks[task_id] = task
    
    # 启动异步分析
    thread = threading.Thread(target=run_analysis, args=(task_id, file_ids))
    thread.start()
    
    return jsonify({
        'success': True,
        'task_id': task_id,
        'message': '分析任务已启动'
    })


def run_analysis(task_id, file_ids):
    """运行分析任务"""
    task = analysis_tasks[task_id]
    task['status'] = 'running'
    
    try:
        results = []
        total_files = len(file_ids)
        
        for i, file_info in enumerate(file_ids):
            # 更新进度
            task['progress'] = int((i / total_files) * 100)
            
            # 查找文件
            file_path = file_info.get('saved_path')
            file_name = file_info.get('original_name')
            
            if file_path and os.path.exists(file_path):
                # 执行分析
                result = analyzer.analyze_file(file_path, file_name)
                results.append(result)
        
        # 生成综合报告
        report = analyzer.generate_report(results)
        
        # 保存结果
        result_path = os.path.join(RESULTS_FOLDER, f"{task_id}.json")
        with open(result_path, 'w', encoding='utf-8') as f:
            # 转换结果为可序列化的格式
            serializable_report = convert_to_serializable(report)
            json.dump(serializable_report, f, ensure_ascii=False, indent=2)
        
        task['status'] = 'completed'
        task['progress'] = 100
        task['results'] = serializable_report
        task['completed_at'] = datetime.now().isoformat()
        
    except Exception as e:
        task['status'] = 'failed'
        task['error'] = str(e)


def convert_to_serializable(obj):
    """将对象转换为可序列化的格式"""
    if isinstance(obj, AnalysisResult):
        return {
            'file_name': obj.file_name,
            'file_type': obj.file_type,
            'row_count': obj.row_count,
            'column_count': obj.column_count,
            'columns': obj.columns,
            'summary': obj.summary,
            'insights': obj.insights,
            'trends': obj.trends,
            'anomalies': obj.anomalies,
            'recommendations': obj.recommendations
        }
    elif isinstance(obj, list):
        return [convert_to_serializable(item) for item in obj]
    elif isinstance(obj, dict):
        return {k: convert_to_serializable(v) for k, v in obj.items()}
    else:
        return obj


@app.route('/api/analysis/status/<task_id>', methods=['GET'])
def get_analysis_status(task_id):
    """获取分析任务状态"""
    if task_id not in analysis_tasks:
        return jsonify({'error': '任务不存在'}), 404
    
    task = analysis_tasks[task_id]
    return jsonify({
        'task_id': task_id,
        'status': task['status'],
        'progress': task['progress'],
        'created_at': task['created_at'],
        'completed_at': task.get('completed_at')
    })


@app.route('/api/analysis/results/<task_id>', methods=['GET'])
def get_analysis_results(task_id):
    """获取分析结果"""
    if task_id not in analysis_tasks:
        return jsonify({'error': '任务不存在'}), 404
    
    task = analysis_tasks[task_id]
    
    if task['status'] != 'completed':
        return jsonify({
            'status': task['status'],
            'progress': task['progress'],
            'message': '分析尚未完成'
        })
    
    return jsonify(task['results'])


@app.route('/api/analysis/report/<task_id>/download', methods=['GET'])
def download_report(task_id):
    """下载分析报告"""
    if task_id not in analysis_tasks:
        return jsonify({'error': '任务不存在'}), 404
    
    task = analysis_tasks[task_id]
    
    if task['status'] != 'completed':
        return jsonify({'error': '分析尚未完成'}), 400
    
    # 生成 HTML 报告
    report_html = generate_html_report(task['results'])
    
    # 保存临时文件
    report_path = os.path.join(RESULTS_FOLDER, f"{task_id}_report.html")
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report_html)
    
    return send_file(report_path, as_attachment=True, download_name=f"数据分析报告_{task_id[:8]}.html")


def generate_html_report(report_data):
    """生成 HTML 格式的分析报告"""
    html = f"""
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <title>数据分析报告</title>
        <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; max-width: 1200px; margin: 0 auto; padding: 20px; background: #f5f5f5; }}
            .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 10px; margin-bottom: 30px; }}
            .section {{ background: white; padding: 25px; border-radius: 10px; margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
            .metric {{ display: inline-block; background: #f0f0f0; padding: 10px 20px; border-radius: 5px; margin: 5px; }}
            .insight {{ background: #e8f5e9; border-left: 4px solid #4caf50; padding: 15px; margin: 10px 0; }}
            .anomaly {{ background: #ffebee; border-left: 4px solid #f44336; padding: 15px; margin: 10px 0; }}
            .recommendation {{ background: #e3f2fd; border-left: 4px solid #2196f3; padding: 15px; margin: 10px 0; }}
            table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
            th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
            th {{ background: #f5f5f5; font-weight: 600; }}
            .file-card {{ background: #fafafa; border: 1px solid #e0e0e0; border-radius: 8px; padding: 20px; margin: 15px 0; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>📊 数据分析报告</h1>
            <p>生成时间: {report_data.get('generated_at', 'N/A')}</p>
            <p>分析文件数: {report_data.get('file_count', 0)}</p>
        </div>
    """
    
    # 添加每个文件的分析结果
    for file_data in report_data.get('files', []):
        html += f"""
        <div class="section">
            <h2>📁 {file_data['name']}</h2>
            <div class="file-card">
                <p><strong>文件类型:</strong> {file_data['type']}</p>
                <p><strong>数据行数:</strong> {file_data['rows']:,}</p>
                <p><strong>数据列数:</strong> {file_data['columns']}</p>
            </div>
            
            <h3>💡 关键洞察</h3>
        """
        
        for insight in file_data.get('insights', []):
            html += f'<div class="insight">{insight}</div>'
        
        # 异常检测
        if file_data.get('anomalies'):
            html += '<h3>⚠️ 异常检测</h3>'
            for anomaly in file_data['anomalies']:
                html += f'<div class="anomaly">{anomaly["description"]}</div>'
        
        # 建议
        html += '<h3>📋 分析建议</h3>'
        for rec in file_data.get('recommendations', []):
            html += f'<div class="recommendation">{rec}</div>'
        
        html += '</div>'
    
    html += """
    </body>
    </html>
    """
    
    return html


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
