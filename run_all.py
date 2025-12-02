import os
import sys
import logging
import time
from datetime import datetime
import traceback

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("log/run_all.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class TestRunner:
    """测试运行器类，用于批量执行测试用例"""
    
    def __init__(self):
        # 获取当前目录
        self.base_dir = os.getcwd()
        # 测试用例目录
        self.test_case_dir = os.path.join(self.base_dir, 'test_case')
        # 报告目录
        self.report_dir = os.path.join(self.base_dir, 'report')
        # 日志目录
        self.log_dir = os.path.join(self.base_dir, 'log')
        
        # 确保目录存在
        os.makedirs(self.test_case_dir, exist_ok=True)
        os.makedirs(self.report_dir, exist_ok=True)
        os.makedirs(self.log_dir, exist_ok=True)
        
        # 测试结果
        self.test_results = {
            'total': 0,
            'passed': 0,
            'failed': 0,
            'error': 0,
            'start_time': None,
            'end_time': None,
            'test_cases': []
        }
    
    def discover_test_cases(self):
        """发现所有测试用例"""
        test_cases = []
        
        # 遍历test_case目录下的所有.py文件
        for root, dirs, files in os.walk(self.test_case_dir):
            for file in files:
                if file.startswith('test_') and file.endswith('.py'):
                    # 获取测试用例文件的绝对路径
                    test_file_path = os.path.join(root, file)
                    # 获取相对路径（相对于base_dir）
                    relative_path = os.path.relpath(test_file_path, self.base_dir)
                    # 添加到测试用例列表
                    test_cases.append(relative_path)
        
        # 遍历PLM和MD目录下的测试文件
        for dir_name in ['PLM', 'MD']:
            dir_path = os.path.join(self.base_dir, dir_name)
            if os.path.exists(dir_path):
                for root, dirs, files in os.walk(dir_path):
                    for file in files:
                        if file.startswith('test_') and file.endswith('.py'):
                            # 获取测试用例文件的绝对路径
                            test_file_path = os.path.join(root, file)
                            # 获取相对路径（相对于base_dir）
                            relative_path = os.path.relpath(test_file_path, self.base_dir)
                            # 添加到测试用例列表
                            test_cases.append(relative_path)
        
        return test_cases
    
    def run_test_case(self, test_file):
        """运行单个测试用例"""
        logger.info(f"开始运行测试用例: {test_file}")
        
        # 记录测试开始时间
        start_time = datetime.now()
        
        # 构建测试命令
        test_command = f"python {test_file}"
        
        # 执行测试命令
        result = {
            'test_file': test_file,
            'start_time': start_time,
            'end_time': None,
            'status': 'unknown',
            'output': ''
        }
        
        try:
            # 执行测试命令
            import subprocess
            output = subprocess.check_output(
                test_command,
                shell=True,
                cwd=self.base_dir,
                stderr=subprocess.STDOUT,
                universal_newlines=True
            )
            result['output'] = output
            result['status'] = 'passed'
            logger.info(f"测试用例 {test_file} 执行成功")
        except subprocess.CalledProcessError as e:
            result['output'] = e.output
            result['status'] = 'failed'
            logger.error(f"测试用例 {test_file} 执行失败: {e.output}")
        except Exception as e:
            result['output'] = str(e) + '\n' + traceback.format_exc()
            result['status'] = 'error'
            logger.error(f"测试用例 {test_file} 执行出错: {str(e)}")
        
        # 记录测试结束时间
        result['end_time'] = datetime.now()
        
        return result
    
    def run_all_tests(self):
        """运行所有测试用例"""
        logger.info("开始执行所有测试用例")
        
        # 记录总开始时间
        self.test_results['start_time'] = datetime.now()
        
        # 发现所有测试用例
        test_cases = self.discover_test_cases()
        self.test_results['total'] = len(test_cases)
        
        logger.info(f"共发现 {len(test_cases)} 个测试用例")
        
        # 运行每个测试用例
        for test_case in test_cases:
            result = self.run_test_case(test_case)
            self.test_results['test_cases'].append(result)
            
            # 更新统计信息
            if result['status'] == 'passed':
                self.test_results['passed'] += 1
            elif result['status'] == 'failed':
                self.test_results['failed'] += 1
            else:
                self.test_results['error'] += 1
        
        # 记录总结束时间
        self.test_results['end_time'] = datetime.now()
        
        # 生成测试报告
        self.generate_summary_report()
        
        logger.info("所有测试用例执行完成")
        logger.info(f"测试结果: 总用例数={self.test_results['total']}, 成功={self.test_results['passed']}, 失败={self.test_results['failed']}, 错误={self.test_results['error']}")
        
        return self.test_results
    
    def generate_summary_report(self):
        """生成测试总结报告"""
        # 生成报告文件名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_path = os.path.join(self.report_dir, f'test_summary_report_{timestamp}.html')
        
        # 计算总执行时间
        total_duration = 0
        if self.test_results['start_time'] and self.test_results['end_time']:
            total_duration = (self.test_results['end_time'] - self.test_results['start_time']).total_seconds() * 1000  # 毫秒
        
        # 生成HTML内容
        html_content = f'''<!DOCTYPE html>
<html>
<head>
    <title>测试总结报告</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }}
        h1, h2 {{ color: #333; }}
        .header {{ background-color: #fff; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 20px; }}
        .summary {{ background-color: #fff; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 20px; }}
        .summary-item {{ margin-bottom: 10px; }}
        .summary-label {{ font-weight: bold; color: #666; display: inline-block; width: 150px; }}
        .status-passed {{ color: #4CAF50; font-weight: bold; }}
        .status-failed {{ color: #F44336; font-weight: bold; }}
        .status-error {{ color: #FF9800; font-weight: bold; }}
        .test-cases {{ background-color: #fff; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 20px; }}
        .test-case-item {{ margin-bottom: 15px; padding: 15px; border: 1px solid #ddd; border-radius: 4px; }}
        .test-case-header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }}
        .test-case-name {{ font-weight: bold; }}
        .test-case-status {{ font-weight: bold; }}
        .test-case-duration {{ color: #666; font-size: 0.9em; }}
        .test-case-output {{ max-height: 200px; overflow-y: auto; background-color: #f9f9f9; padding: 10px; border-radius: 4px; font-family: monospace; font-size: 0.9em; }}
        .timestamp {{ color: #888; font-size: 0.9em; }}
        .duration {{ color: #666; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>测试总结报告</h1>
        <p class="timestamp">生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}</p>
    </div>
    
    <div class="summary">
        <h2>测试摘要</h2>
        <div class="summary-item">
            <span class="summary-label">测试开始时间:</span>
            <span>{self.test_results['start_time'].strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">测试结束时间:</span>
            <span>{self.test_results['end_time'].strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">总执行时间:</span>
            <span class="duration">{total_duration:.2f} 毫秒</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">总用例数:</span>
            <span>{self.test_results['total']}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">成功用例数:</span>
            <span class="status-passed">{self.test_results['passed']}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">失败用例数:</span>
            <span class="status-failed">{self.test_results['failed']}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">错误用例数:</span>
            <span class="status-error">{self.test_results['error']}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">通过率:</span>
            <span class="{'status-passed' if self.test_results['total'] > 0 else ''}">
                {self.test_results['passed'] / self.test_results['total'] * 100:.2f}% 
                {'(所有用例通过)' if self.test_results['passed'] == self.test_results['total'] and self.test_results['total'] > 0 else ''}
            </span>
        </div>
    </div>
    
    <div class="test-cases">
        <h2>测试用例详情</h2>
        
        {''.join([self._generate_test_case_html(case) for case in self.test_results['test_cases']])}
    </div>
</body>
</html>'''
        
        # 写入HTML文件
        try:
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            logger.info(f"测试总结报告已生成: {report_path}")
        except Exception as e:
            logger.error(f"生成测试总结报告失败: {str(e)}")
    
    def _generate_test_case_html(self, test_case_result):
        """生成单个测试用例的HTML内容"""
        # 计算测试用例执行时间
        duration = 0
        if test_case_result['start_time'] and test_case_result['end_time']:
            duration = (test_case_result['end_time'] - test_case_result['start_time']).total_seconds() * 1000  # 毫秒
        
        # 状态样式
        status_class = ''
        if test_case_result['status'] == 'passed':
            status_class = 'status-passed'
        elif test_case_result['status'] == 'failed':
            status_class = 'status-failed'
        else:
            status_class = 'status-error'
        
        # 生成HTML
        html = f'''<div class="test-case-item">
    <div class="test-case-header">
        <div class="test-case-name">{test_case_result['test_file']}</div>
        <div class="test-case-status {status_class}">{test_case_result['status']}</div>
    </div>
    <div class="test-case-duration">执行时间: {duration:.2f} 毫秒</div>
    <div class="test-case-output">{test_case_result['output'].replace('\n', '<br>').replace(' ', '&nbsp;')}</div>
</div>'''
        
        return html

if __name__ == "__main__":
    # 创建测试运行器
    runner = TestRunner()
    
    # 运行所有测试用例
    results = runner.run_all_tests()
    
    # 输出测试结果
    print(f"\n测试结果总结:")
    print(f"总用例数: {results['total']}")
    print(f"成功: {results['passed']}")
    print(f"失败: {results['failed']}")
    print(f"错误: {results['error']}")
    print(f"通过率: {results['passed'] / results['total'] * 100:.2f}%" if results['total'] > 0 else "通过率: 0%")
    print(f"总执行时间: {(results['end_time'] - results['start_time']).total_seconds():.2f} 秒")
    
    # 如果有失败或错误的测试用例，返回非零退出码
    if results['failed'] > 0 or results['error'] > 0:
        sys.exit(1)
    else:
        sys.exit(0)