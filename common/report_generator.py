import os
import logging
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("ui_automation.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ReportGenerator:
    """HTML测试报告生成器类"""
    
    @staticmethod
    def generate_html_report(test_steps, screenshots, test_passed, start_time=None, end_time=None):
        """
        生成符合要求格式的HTML测试报告：包含测试步骤、测试结果、测试截图、执行时间
        
        参数:
            test_steps: 测试步骤列表
            screenshots: 截图列表
            test_passed: 测试是否通过
            start_time: 测试开始时间
            end_time: 测试结束时间
        
        返回:
            报告文件路径
        """
        # 确保报告目录存在
        report_dir = os.path.join(os.getcwd(), 'reports')
        os.makedirs(report_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_path = os.path.join(report_dir, f'ui_automation_report_{timestamp}.html')
        
        # 计算总执行时间
        total_duration = 0
        if start_time and end_time:
            total_duration = (end_time - start_time).total_seconds() * 1000  # 毫秒
        
        # 生成HTML内容
        html_content = f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>UI自动化测试报告</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }}
                h1, h2 {{ color: #333; }}
                .header {{ background-color: #fff; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 20px; }}
                .summary {{ background-color: #fff; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 20px; }}
                .summary-item {{ margin-bottom: 10px; }}
                .summary-label {{ font-weight: bold; color: #666; display: inline-block; width: 100px; }}
                .status-passed {{ color: #4CAF50; font-weight: bold; }}
                .status-failed {{ color: #F44336; font-weight: bold; }}
                .steps-container {{ background-color: #fff; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
                .step-table {{ width: 100%; border-collapse: collapse; }}
                .step-table th, .step-table td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
                .step-table th {{ background-color: #f2f2f2; font-weight: bold; color: #333; }}
                .step-table tr:hover {{ background-color: #f9f9f9; }}
                .screenshot-cell img {{ max-width: 200px; max-height: 150px; border: 1px solid #ddd; border-radius: 4px; cursor: pointer; transition: transform 0.3s; }}
                .screenshot-cell img:hover {{ transform: scale(1.2); position: relative; z-index: 10; }}
                .output-container {{ max-height: 100px; overflow-y: auto; font-size: 0.9em; }}
                .output-item {{ margin-bottom: 5px; padding: 3px; background-color: #f9f9f9; border-left: 3px solid #4CAF50; }}
                .output-item .timestamp {{ color: #888; font-size: 0.8em; }}
                
                /* 图片放大查看模态框样式 */
                .modal {{ display: none; position: fixed; z-index: 1000; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.9); overflow: auto; }}
                .modal-content {{ margin: auto; display: block; max-width: 90%; max-height: 90%; }}
                .close {{ position: absolute; top: 15px; right: 35px; color: white; font-size: 40px; font-weight: bold; cursor: pointer; transition: 0.3s; }}
                .close:hover {{ color: #bbb; }}
                .duration {{ color: #666; }}
                .timestamp {{ color: #888; font-size: 0.9em; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>UI自动化测试报告</h1>
                <p class="timestamp">生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}</p>
            </div>
            
            <div class="summary">
                <h2>测试摘要</h2>
                <div class="summary-item">
                    <span class="summary-label">测试状态:</span>
                    <span class="{'status-passed' if test_passed else 'status-failed'}">
                        {'通过' if test_passed else '失败'}
                    </span>
                </div>
                <div class="summary-item">
                    <span class="summary-label">步骤总数:</span>
                    <span>{len(test_steps)}</span>
                </div>
                <div class="summary-item">
                    <span class="summary-label">成功步骤:</span>
                    <span>{sum(1 for step in test_steps if step.get('status') == 'success')}</span>
                </div>
                <div class="summary-item">
                    <span class="summary-label">失败步骤:</span>
                    <span>{sum(1 for step in test_steps if step.get('status') == 'failed')}</span>
                </div>
                <div class="summary-item">
                    <span class="summary-label">总执行时间:</span>
                    <span class="duration">{total_duration:.2f} 毫秒</span>
                </div>
            </div>
            
            <div class="steps-container">
                <h2>测试步骤详情</h2>
                <table class="step-table">
                    <thead>
                        <tr>
                            <th>序号</th>
                            <th>测试步骤</th>
                            <th>测试结果</th>
                            <th>执行时间 (毫秒)</th>
                            <th>输出信息</th>
                            <th>截图</th>
                        </tr>
                    </thead>
                    <tbody>
        '''
        
        # 添加每个测试步骤的详细信息
        for idx, step in enumerate(test_steps, 1):
            # 查找对应的截图
            screenshot_info = step.get('screenshot', None)
            screenshot_html = ''
            
            if screenshot_info:
                relative_screenshot_path = os.path.join('..', 'screenshots', screenshot_info['filename'])
                screenshot_html = f'''
                <td class="screenshot-cell">
                    <img src="{relative_screenshot_path}" alt="{step['name']}" title="{step['name']}">
                </td>'''
            else:
                screenshot_html = '<td>-</td>'
            
            # 生成输出信息HTML
            output_html = '<td>-</td>'
            if step.get('output'):
                output_items = []
                for output in step['output']:
                    output_items.append(f"<div class='output-item'><span class='timestamp'>{output['timestamp']}</span>: {output['message']}</div>")
                output_html = f"<td><div class='output-container'>{''.join(output_items)}</div></td>"
            
            status_class = 'status-passed' if step.get('status') == 'success' else 'status-failed'
            status_text = '通过' if step.get('status') == 'success' else '失败'
            
            html_content += f'''
                <tr>
                    <td>{idx}</td>
                    <td>
                        <div><strong>{step['name']}</strong></div>
                        <div class="timestamp">
                            {step['start_time'].strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}
                        </div>
                    </td>
                    <td class="{status_class}">{status_text}</td>
                    <td class="duration">{step['duration']:.2f}</td>
                    {output_html}
                    {screenshot_html}
                </tr>
            '''
        
        # 如果没有测试步骤，显示截图信息
        if not test_steps and screenshots:
            for idx, screenshot in enumerate(screenshots, 1):
                relative_screenshot_path = os.path.join('..', 'screenshots', screenshot['filename'])
                html_content += f'''
                <tr>
                    <td>{idx}</td>
                    <td>
                        <div><strong>{screenshot['step_name']}</strong></div>
                        <div class="timestamp">{screenshot.get('datetime', screenshot['timestamp'])}</div>
                    </td>
                    <td class="status-passed">通过</td>
                    <td class="duration">N/A</td>
                    <td class="screenshot-cell">
                        <img src="{relative_screenshot_path}" alt="{screenshot['step_name']}">
                    </td>
                </tr>
                '''
        
        html_content += '''
                    </tbody>
                </table>
            </div>
            
            <!-- 图片放大查看功能 -->
            <script>
            // 创建模态框元素
            document.addEventListener('DOMContentLoaded', function() {{
                // 创建模态框
                var modal = document.createElement('div');
                modal.className = 'modal';
                modal.id = 'imageModal';
                
                // 创建关闭按钮
                var closeBtn = document.createElement('span');
                closeBtn.className = 'close';
                closeBtn.textContent = '×';
                
                // 创建图片容器
                var modalImg = document.createElement('img');
                modalImg.className = 'modal-content';
                
                // 组装模态框
                modal.appendChild(closeBtn);
                modal.appendChild(modalImg);
                document.body.appendChild(modal);
                
                // 获取所有截图
                var images = document.querySelectorAll('.screenshot-cell img');
                
                // 为每个截图添加点击事件
                images.forEach(function(img) {{
                    img.addEventListener('click', function() {{
                        modal.style.display = 'flex';
                        modalImg.src = this.src;
                    }});
                }});
                
                // 关闭模态框
                closeBtn.addEventListener('click', function() {{
                    modal.style.display = 'none';
                }});
                
                // 点击模态框背景关闭
                modal.addEventListener('click', function(event) {{
                    if (event.target === modal) {{
                        modal.style.display = 'none';
                    }}
                }});
                
                // 按ESC键关闭
                document.addEventListener('keydown', function(event) {{
                    if (event.key === 'Escape' && modal.style.display === 'flex') {{
                        modal.style.display = 'none';
                    }}
                }});
            }});
            </script>
        </body>
        </html>
        '''
        
        # 写入HTML文件
        try:
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            logger.info(f"HTML报告已生成: {report_path}")
            return report_path
        except Exception as e:
            logger.error(f"生成HTML报告失败: {str(e)}")
            return None