import os
import sys
import logging
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('log/ui_automation.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

from page.MD.commodity_page import CommodityPage

class TestProductCodeQuery:
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.commodity_page = None
    
    def setup_method(self):
        """测试初始化"""
        logging.info("开始产品代码查询自动化测试")
        
        # 创建Playwright浏览器实例
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(
            headless=False,
            slow_mo=100,
            args=['--remote-debugging-port=9222', '--no-sandbox', '--disable-dev-shm-usage']
        )
        self.context = self.browser.new_context(viewport={'width': 1920, 'height': 1080})
        self.page = self.context.new_page()
        
        # 初始化CommodityPage
        self.commodity_page = CommodityPage(self.page)
        # 初始化管理器
        self.commodity_page._init_managers()
        
    def teardown_method(self):
        """测试清理"""
        if self.page:
            self.page.close()
        if self.context:
            self.context.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        
        logging.info("产品代码查询自动化测试结束")
    
    def test_product_code_query_workflow(self):
        """测试产品代码查询完整流程"""
        try:
            # 步骤1: 登录系统
            self.commodity_page.start_step("登录系统")
            self.commodity_page.login()
            self.commodity_page.take_screenshot("登录系统")
            self.commodity_page.end_step("登录系统", "success")
            
            # 步骤2: 打开主数据菜单
            self.commodity_page.start_step("打开主数据菜单")
            self.commodity_page.open_main_data_menu()
            self.commodity_page.take_screenshot("打开主数据菜单")
            self.commodity_page.end_step("打开主数据菜单", "success")
            
            # 步骤3: 进入商品列表页面
            self.commodity_page.start_step("进入商品列表页面")
            self.commodity_page.navigate_to_commodity_list()
            self.commodity_page.take_screenshot("进入商品列表页面")
            self.commodity_page.end_step("进入商品列表页面", "success")
            
            # 步骤4: 输入货号查询
            self.commodity_page.start_step("输入货号查询")
            product_code_success = self.commodity_page.enter_product_code()
            self.commodity_page.take_screenshot("输入货号查询")
            self.commodity_page.end_step("输入货号查询", "success" if product_code_success else "failed")
            
            # 步骤5: 执行查询
            self.commodity_page.start_step("执行查询")
            self.commodity_page.execute_search()
            self.commodity_page.take_screenshot("执行查询")
            self.commodity_page.end_step("执行查询", "success")
            
            # 生成报告
            self.commodity_page.generate_simple_html_report()
            
            logging.info("产品代码查询自动化测试流程执行成功")
            return True
            
        except PlaywrightTimeoutError as e:
            logging.error(f"Playwright超时错误: {str(e)}")
            self.commodity_page.take_screenshot("timeout_error")
            # 标记当前步骤为失败
            for step in reversed(self.commodity_page.test_steps):
                if step['status'] == 'running':
                    self.commodity_page.end_step(step['name'], "failed")
                    break
            raise AssertionError(f"测试执行超时: {str(e)}")
            
        except AssertionError as e:
            logging.error(f"断言失败: {str(e)}")
            self.commodity_page.take_screenshot("assertion_error")
            # 标记当前步骤为失败
            for step in reversed(self.commodity_page.test_steps):
                if step['status'] == 'running':
                    self.commodity_page.end_step(step['name'], "failed")
                    break
            raise
            
        except Exception as e:
            logging.error(f"测试执行过程中发生未预期错误: {str(e)}")
            self.commodity_page.take_screenshot("unexpected_error")
            # 标记当前步骤为失败
            for step in reversed(self.commodity_page.test_steps):
                if step['status'] == 'running':
                    self.commodity_page.end_step(step['name'], "failed")
                    break
            raise AssertionError(f"测试失败: {str(e)}")

if __name__ == "__main__":
    # 运行测试
    test = TestProductCodeQuery()
    test.setup_method()
    try:
        test.test_product_code_query_workflow()
    finally:
        test.teardown_method()