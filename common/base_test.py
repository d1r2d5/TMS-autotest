import os
import time
import logging
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from datetime import datetime
import sys

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.report_generator import ReportGenerator
from common.login_module import LoginManager
from common.screenshot_module import ScreenshotManager

# 配置日志
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

class BaseTest:
    """基础测试类，包含公共的测试方法"""
    
    def __init__(self, headless=False):
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.screenshot_manager = None
        self.login_manager = None
        self.test_steps = []
        self.test_passed = False
        self.start_time = None
        self.end_time = None
        self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.screenshots_dir = os.path.join(self.project_root, 'screenshots')
        os.makedirs(self.screenshots_dir, exist_ok=True)
    
    def setup_method(self):
        """初始化测试环境"""
        try:
            logger.info("初始化Playwright...")
            self.playwright = sync_playwright().start()
            
            # 启动浏览器
            logger.info(f"启动{'无头' if self.headless else '有头'}模式浏览器...")
            self.browser = self.playwright.chromium.launch(
                headless=self.headless,
                slow_mo=100,
                args=[
                    '--remote-debugging-port=9222',
                    '--no-sandbox',
                    '--disable-dev-shm-usage'
                ]
            )
            
            # 创建浏览器上下文
            self.context = self.browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                ignore_https_errors=True
            )
            
            # 创建页面
            self.page = self.context.new_page()
            
            # 初始化截图管理器和登录管理器
            self.screenshot_manager = ScreenshotManager(self.page, self.screenshots_dir)
            self.login_manager = LoginManager(self.page, self.screenshots_dir)
            
            logger.info("Playwright环境初始化完成")
            
        except Exception as e:
            logger.error(f"初始化Playwright环境失败: {str(e)}")
            raise
    
    def teardown_method(self):
        """清理测试环境，并为HTML报告准备数据"""
        try:
            if self.page:
                # 生成HTML报告
                self.generate_simple_html_report()
                
                # 关闭页面
                self.page.close()
                
            if self.context:
                self.context.close()
                
            if self.browser:
                self.browser.close()
                
            if self.playwright:
                self.playwright.stop()
                
            logger.info("Playwright环境清理完成")
            
        except Exception as e:
            logger.error(f"清理Playwright环境失败: {str(e)}")
    
    def start_step(self, step_name):
        """记录测试步骤开始"""
        logger.info(f"开始步骤: {step_name}")
        step_info = {
            'name': step_name,
            'start_time': datetime.now(),
            'status': 'running',
            'duration': 0,
            'output': []  # 存储步骤执行过程中的输出信息
        }
        self.test_steps.append(step_info)
    
    def end_step(self, step_name, status="success"):
        """记录测试步骤结束"""
        logger.info(f"结束步骤: {step_name}, 状态: {status}")
        # 查找对应的步骤并更新信息
        for step in self.test_steps:
            if step['name'] == step_name and step['status'] == 'running':
                step['end_time'] = datetime.now()
                step['duration'] = (step['end_time'] - step['start_time']).total_seconds() * 1000  # 毫秒
                step['status'] = status
                break
    
    def add_step_output(self, step_name, output_message):
        """为指定步骤添加输出信息"""
        for step in reversed(self.test_steps):
            if step['name'] == step_name and step['status'] == 'running':
                step['output'].append({
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
                    'message': output_message
                })
                break
    
    def generate_simple_html_report(self):
        """生成简单的HTML报告"""
        try:
            # 计算测试结果
            passed_steps = sum(1 for step in self.test_steps if step['status'] == 'success')
            failed_steps = sum(1 for step in self.test_steps if step['status'] == 'failed')
            
            # 生成报告文件名
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            report_filename = f"ui_automation_report_{timestamp}.html"
            report_path = os.path.join(self.project_root, 'report', report_filename)
            
            # 确保report目录存在
            report_dir = os.path.join(self.project_root, 'report')
            os.makedirs(report_dir, exist_ok=True)
            
            # 生成HTML报告，指定报告目录为项目根目录下的report文件夹
            report_generator = ReportGenerator(report_dir)
            report_generator.generate_html_report(
                self.test_steps, 
                self.screenshot_manager.screenshots, 
                self.test_passed, 
                self.start_time, 
                self.end_time
            )
            
            logger.info(f"HTML报告已生成: {report_path}")
            logger.info(f"测试报告已生成: {report_path}")
            
        except Exception as e:
            logger.error(f"生成HTML报告失败: {str(e)}")
    
    def take_screenshot(self, step_name):
        """截图当前页面，并将截图信息添加到当前测试步骤中"""
        # 执行截图
        screenshot_path = self.screenshot_manager.take_screenshot(step_name)
        
        # 将截图信息添加到当前测试步骤中
        for step in reversed(self.test_steps):
            if step['status'] == 'running':
                # 获取截图文件名
                screenshot_filename = os.path.basename(screenshot_path)
                step['screenshot'] = {'filename': screenshot_filename}
                break
        
        return screenshot_path
    
    def login(self):
        """登录系统"""
        return self.login_manager.login()
