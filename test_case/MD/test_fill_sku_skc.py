import os
import sys
import logging
from playwright.sync_api import sync_playwright
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('log/fill_sku_skc_automation.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

from page.MD.commodity_page import CommodityPage
from page.MD.sku_skc_page import SkuSkcPage

class TestFillSkuSkc:
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.page = None
        self.commodity_page = None
        self.sku_skc_page = None
    
    def setup_method(self):
        """测试初始化"""
        logging.info("开始SKU/SKC填充自动化测试")
        
        # 创建Playwright浏览器实例
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=False, slow_mo=100)
        self.page = self.browser.new_context(viewport={'width': 1920, 'height': 1080}).new_page()
        
        # 初始化页面类
        self.commodity_page = CommodityPage(self.page)
        self.sku_skc_page = SkuSkcPage(self.page)
        # 初始化管理器
        self.commodity_page._init_managers()
        self.sku_skc_page._init_managers()
        
    def teardown_method(self):
        """测试清理"""
        if self.page:
            self.page.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        
        logging.info("SKU/SKC填充自动化测试结束")
    
    def test_fill_sku_skc_workflow(self):
        """测试SKU/SKC填充完整流程"""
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
            
            # 步骤4: 从MD模块获取货号CODE
            self.sku_skc_page.start_step("获取MD模块货号CODE")
            self.sku_skc_page.get_commodity_code_from_md()
            self.sku_skc_page.take_screenshot("获取MD模块货号CODE")
            self.sku_skc_page.end_step("获取MD模块货号CODE", "success")
            
            # 步骤5: 输入货号查询
            self.commodity_page.start_step("输入货号查询")
            self.commodity_page.enter_product_code(self.sku_skc_page.commodity_code)
            self.commodity_page.take_screenshot("输入货号查询")
            self.commodity_page.end_step("输入货号查询", "success")
            
            # 步骤6: 执行查询
            self.commodity_page.start_step("执行查询")
            self.commodity_page.execute_search()
            self.commodity_page.take_screenshot("执行查询")
            self.commodity_page.end_step("执行查询", "success")
            
            # 步骤7: 点击操作按钮
            self.sku_skc_page.start_step("点击操作按钮")
            self.sku_skc_page.click_operation_button()
            self.sku_skc_page.take_screenshot("点击操作按钮")
            self.sku_skc_page.end_step("点击操作按钮", "success")
            
            # 步骤8: 点击编辑按钮
            self.sku_skc_page.start_step("点击编辑按钮")
            self.sku_skc_page.click_edit_button()
            self.sku_skc_page.take_screenshot("点击编辑按钮")
            self.sku_skc_page.end_step("点击编辑按钮", "success")
            
            # 步骤9: 生成产品流程
            self.sku_skc_page.start_step("生成产品流程")
            self.sku_skc_page.generate_product_process()
            self.sku_skc_page.take_screenshot("生成产品流程")
            self.sku_skc_page.end_step("生成产品流程", "success")
            
            # 生成报告
            self.sku_skc_page.generate_simple_html_report()
            
            return True
            
        except Exception as e:
            logging.error(f"测试流程执行失败: {str(e)}")
            return False

if __name__ == "__main__":
    # 运行测试
    test = TestFillSkuSkc()
    test.setup_method()
    try:
        test.test_fill_sku_skc_workflow()
    finally:
        test.teardown_method()