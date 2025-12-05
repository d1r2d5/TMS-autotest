import os
import sys
import logging
import csv
from playwright.sync_api import sync_playwright
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('log/commodity_creation.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

from page.MD.commodity_page import CommodityPage

class TestCreateCommodity:
    def setup_method(self):
        """测试初始化"""
        logging.info("开始新建货号自动化测试")
        
        # 初始化实例变量
        self.playwright = None
        self.browser = None
        self.page = None
        self.commodity_page = None
        
        # 创建Playwright浏览器实例
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=False)
        self.page = self.browser.new_page()
        
        # 初始化CommodityPage
        self.commodity_page = CommodityPage(self.page)
        # 初始化管理器
        self.commodity_page._init_managers()
        
    def teardown_method(self):
        """测试清理"""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        
        logging.info("新建货号自动化测试结束")
    
    def test_create_commodity_workflow(self):
        """测试新建货号完整流程"""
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
            
            # 步骤4: 点击新增按钮
            self.commodity_page.start_step("点击新增按钮")
            self.commodity_page.click_add_button()
            self.commodity_page.take_screenshot("点击新增按钮")
            self.commodity_page.end_step("点击新增按钮", "success")
            
            # 步骤5: 填写货号CODE
            self.commodity_page.start_step("填写货号CODE")
            commodity_code = self.commodity_page.fill_commodity_code()
            self.commodity_page.take_screenshot("填写货号CODE")
            self.commodity_page.end_step("填写货号CODE", "success")
            
            # 步骤6: 填写设计申请单号
            self.commodity_page.start_step("填写设计申请单号")
            self.commodity_page.fill_design_application_number()
            self.commodity_page.take_screenshot("填写设计申请单号")
            self.commodity_page.end_step("填写设计申请单号", "success")
            
            # 步骤7: 选择事业部
            self.commodity_page.start_step("选择事业部")
            self.commodity_page.select_business_unit()
            self.commodity_page.take_screenshot("选择事业部")
            self.commodity_page.end_step("选择事业部", "success")
            
            # 步骤6: 选择销售平台
            self.commodity_page.start_step("选择销售平台")
            self.commodity_page.select_sales_platform()
            self.commodity_page.take_screenshot("选择销售平台")
            self.commodity_page.end_step("选择销售平台", "success")
            
            # 步骤7: 亚马逊分类下拉选择
            self.commodity_page.start_step("选择亚马逊分类")
            self.commodity_page.select_amazon_category()
            self.commodity_page.take_screenshot("选择亚马逊分类")
            self.commodity_page.end_step("选择亚马逊分类", "success")
            
            # 步骤8: 商品分类下拉选择
            self.commodity_page.start_step("选择商品分类")
            self.commodity_page.select_commodity_category()
            self.commodity_page.take_screenshot("选择商品分类")
            self.commodity_page.end_step("选择商品分类", "success")
            
            # 步骤9: 供应链分类下拉选择
            self.commodity_page.start_step("选择供应链分类")
            self.commodity_page.select_supply_chain_category()
            self.commodity_page.take_screenshot("选择供应链分类")
            self.commodity_page.end_step("选择供应链分类", "success")
            
            # 步骤10: 品牌下拉选择
            self.commodity_page.start_step("选择品牌")
            self.commodity_page.select_brand()
            self.commodity_page.take_screenshot("选择品牌")
            self.commodity_page.end_step("选择品牌", "success")
            
            # 步骤11: 品牌线类型下拉选择
            self.commodity_page.start_step("选择品牌线类型")
            self.commodity_page.select_brand_line_type()
            self.commodity_page.take_screenshot("选择品牌线类型")
            self.commodity_page.end_step("选择品牌线类型", "success")
            
            # 步骤11: 上传主图
            self.commodity_page.start_step("上传主图")
            self.commodity_page.upload_main_image()
            self.commodity_page.take_screenshot("上传主图")
            self.commodity_page.end_step("上传主图", "success")
            
            # 步骤12: 点击基础信息的保存
            self.commodity_page.start_step("保存基础信息")
            self.commodity_page.click_save_basic_info()
            self.commodity_page.take_screenshot("保存基础信息")
            self.commodity_page.end_step("保存基础信息", "success")
            
            # 生成报告
            self.commodity_page.generate_simple_html_report()
            
            # 保存货号到CSV文件
            if hasattr(self.commodity_page, 'commodity_code') and self.commodity_page.commodity_code:
                commodity_code = self.commodity_page.commodity_code
                csv_file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'data', 'processed_commodity_codes.csv')
                
                # 检查文件是否存在
                file_exists = os.path.isfile(csv_file_path)
                
                # 读取现有内容
                existing_rows = []
                has_header = False
                
                if file_exists:
                    with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                        reader = csv.reader(csvfile)
                        existing_rows = list(reader)
                    
                    # 检查是否有标题行
                    if existing_rows and len(existing_rows) > 0:
                        # 检查当前列数
                        if len(existing_rows[0]) == 1:
                            # 如果只有一列，检查列名
                            if existing_rows[0][0] == '有sku的货号' or existing_rows[0][0] == '新增的货号':
                                has_header = True
                        elif len(existing_rows[0]) >= 2:
                            # 如果已有两列或更多，检查是否包含所需列
                            if '有sku的货号' in existing_rows[0] and '新增的货号' in existing_rows[0]:
                                has_header = True
                
                # 处理现有数据，确保格式正确
                processed_rows = []
                if has_header:
                    # 已有标题行
                    if len(existing_rows[0]) == 1:
                        # 只有一列，需要转换为两列
                        old_header = existing_rows[0][0]
                        processed_rows.append(['有sku的货号', '新增的货号'])
                        
                        # 处理数据行
                        for row in existing_rows[1:]:
                            if row:
                                # 如果原列是"有sku的货号"，则将数据放在第一列，第二列为空
                                if old_header == '有sku的货号':
                                    processed_rows.append([row[0], ''])
                                # 如果原列是"新增的货号"，则将数据放在第二列，第一列为空
                                elif old_header == '新增的货号':
                                    processed_rows.append(['', row[0]])
                    else:
                        # 已有两列或更多，直接使用
                        processed_rows = existing_rows
                else:
                    # 没有标题行，创建新的两列表头
                    processed_rows.append(['有sku的货号', '新增的货号'])
                    
                    # 如果有现有数据，将其放在"有sku的货号"列
                    for row in existing_rows:
                        if row:
                            processed_rows.append([row[0], ''])
                
                # 打开CSV文件，写入模式
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    
                    # 写入处理后的数据
                    for row in processed_rows:
                        writer.writerow(row)
                    
                    # 写入新货号到"新增的货号"列
                    writer.writerow(['', commodity_code])
                
                logging.info(f"货号 {commodity_code} 已成功保存到 {csv_file_path} 的'新增的货号'列")
            
            return True
            
        except Exception as e:
            logging.error(f"测试流程执行失败: {str(e)}")
            return False

if __name__ == "__main__":
    # 运行测试
    test = TestCreateCommodity()
    test.setup_method()
    try:
        test.test_create_commodity_workflow()
    finally:
        test.teardown_method()