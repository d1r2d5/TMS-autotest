import os
import sys
import logging
from playwright.sync_api import sync_playwright
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# 配置日志
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# 创建文件处理器
file_handler = logging.FileHandler('main_data_pages.log', encoding='utf-8')
file_handler.setLevel(logging.DEBUG)

# 创建控制台处理器
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)

# 设置日志格式
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
file_handler.setFormatter(formatter)
console_handler.setFormatter(formatter)

# 添加处理器到logger
logger.addHandler(file_handler)
logger.addHandler(console_handler)

# 防止日志重复
logger.propagate = False

from page.MD.commodity_page import CommodityPage
from page.MD.sku_skc_page import SkuSkcPage

class TestMainDataPages:
    def setup_method(self):
        """测试初始化"""
        logger.info("开始主数据页面测试")
        
        # 初始化实例变量
        self.playwright = None
        self.browser = None
        self.page = None
        self.commodity_page = None
        self.sku_skc_page = None
        
        # 创建Playwright浏览器实例
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=False)
        self.page = self.browser.new_page()
        
        # 初始化页面对象
        self.commodity_page = CommodityPage(self.page)
        self.sku_skc_page = SkuSkcPage(self.page)
        
        # 初始化管理器
        self.commodity_page._init_managers()
        self.sku_skc_page._init_managers()
    
    def teardown_method(self):
        """测试清理"""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        
        logger.info("主数据页面测试结束")
    
    def handle_date_picker(self, page_object):
        """处理时间选择器，设置时间范围为2025-10-10到2026-10-10"""
        try:
            logger.info("开始处理时间选择器")
            
            # 查找时间选择器元素
            date_picker_selectors = [
                "//*[contains(@placeholder, '开始日期') or contains(@placeholder, '开始时间') or contains(@placeholder, 'start')]",
                "//*[contains(@placeholder, '结束日期') or contains(@placeholder, '结束时间') or contains(@placeholder, 'end')]",
                "//*[contains(@class, 'date-picker') or contains(@class, 'datepicker')]",
                "//*[contains(@id, 'date') or contains(@id, 'time')]",
                "//*[contains(@name, 'date') or contains(@name, 'time')]",
                "//input[@type='date']",
                "//input[@type='datetime-local']",
                "//*[contains(text(), '日期') or contains(text(), '时间')]/following::input[1]",
                "//*[contains(text(), '开始')]/following::input[1]",
                "//*[contains(text(), '结束')]/following::input[1]"
            ]
            
            date_pickers = []
            for selector in date_picker_selectors:
                try:
                    elements = page_object.page.query_selector_all(selector)
                    for element in elements:
                        if element.is_visible():
                            date_pickers.append(element)
                except Exception as e:
                    logger.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if not date_pickers:
                logger.info("未找到时间选择器")
                return False
            
            logger.info(f"找到 {len(date_pickers)} 个时间选择器")
            
            # 处理时间选择器
            start_date = "2025-10-10"
            end_date = "2026-10-10"
            
            # 假设前两个可见的时间选择器分别是开始时间和结束时间
            if len(date_pickers) >= 2:
                # 处理开始时间
                start_picker = date_pickers[0]
                logger.info("处理开始时间选择器")
                start_picker.click()
                page_object.page.wait_for_timeout(1000)
                start_picker.fill(start_date)
                page_object.page.wait_for_timeout(500)
                
                # 处理结束时间
                end_picker = date_pickers[1]
                logger.info("处理结束时间选择器")
                end_picker.click()
                page_object.page.wait_for_timeout(1000)
                end_picker.fill(end_date)
                page_object.page.wait_for_timeout(500)
            else:
                logger.info("时间选择器数量不足，无法设置完整的时间范围")
            
            logger.info("时间选择器处理完成")
            return True
            
        except Exception as e:
            logger.error(f"处理时间选择器失败: {str(e)}")
            return False
    
    def get_main_data_submenu_items(self):
        """获取主数据菜单下的所有子菜单项"""
        try:
            logger.info("开始获取主数据菜单下的子菜单项")
            
            # 存储主数据下的子菜单项
            main_data_menu_items = []
            
            # 1. 首先查找特定的子菜单容器
            submenu_container_selector = "//div[@class='zby-compact-drawer-body']"
            submenu_container = self.page.query_selector(submenu_container_selector)
            
            if not submenu_container:
                logger.warning("未找到子菜单容器，尝试使用其他选择器")
                submenu_container_selector = "//div[@style='padding: 0px; display: flex; align-content: flex-start; flex-wrap: wrap; height: 100%; writing-mode: vertical-lr; width: 720px; overflow-x: hidden;']"
                submenu_container = self.page.query_selector(submenu_container_selector)
            
            if not submenu_container:
                logger.warning("未找到特定的子菜单容器，尝试查找所有菜单项")
                # 如果找不到特定容器，使用原来的逻辑
                menu_item_selectors = [
                    "//*[contains(@class, 'ant-menu-item')]",
                    "//*[contains(@class, 'menu-item')]",
                    "//span[contains(@class, 'ant-menu-title-content')]",
                    "//a[contains(@class, 'ant-menu-item')]"
                ]
                
                for selector in menu_item_selectors:
                    try:
                        elements = self.page.query_selector_all(selector)
                        for element in elements:
                            if element.is_visible():
                                text = element.text_content().strip()
                                if text and text not in [item['text'] for item in main_data_menu_items]:
                                    main_data_menu_items.append({
                                        'element': element,
                                        'text': text
                                    })
                    except Exception as e:
                        logger.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            else:
                # 2. 在特定容器中查找所有子菜单项
                logger.info("在特定子菜单容器中查找子菜单项")
                
                # 查找容器内的所有可点击元素
                container_element_selectors = [
                    ".//*[contains(@class, 'ant-menu-item')]",
                    ".//*[contains(@class, 'menu-item')]",
                    ".//*[contains(@class, 'ant-menu-title-content')]",
                    ".//a[contains(@class, 'ant-menu-item')]",
                    ".//*[contains(@class, 'ant-btn')]",
                    ".//button",
                    ".//span[contains(text(), '')]",
                    ".//*[contains(@class, 'item')]",
                    ".//div[contains(@class, 'item')]",
                    ".//span[contains(@class, 'title')]",
                    ".//*[text()]",
                    ".//*[contains(text(), '')]"
                ]
                
                for selector in container_element_selectors:
                    try:
                        elements = submenu_container.query_selector_all(selector)
                        for element in elements:
                            if element.is_visible():
                                text = element.text_content().strip()
                                if text and text not in [item['text'] for item in main_data_menu_items] and len(text) > 1:
                                    # 确保元素可点击
                                    if element.is_enabled():
                                        main_data_menu_items.append({
                                            'element': element,
                                            'text': text
                                        })
                                        logger.info(f"找到主数据子菜单项: {text}")
                    except Exception as e:
                        logger.debug(f"尝试容器内选择器 {selector} 失败: {str(e)}")
            
            # 3. 如果在容器中没有找到足够的菜单项，尝试直接在页面中查找
            if len(main_data_menu_items) < 5:
                logger.info("在容器中找到的菜单项不足，尝试直接在页面中查找主数据子菜单")
                # 直接查找主数据子菜单的特定选择器
                direct_submenu_selectors = [
                    "//span[contains(text(), '商品列表')]",
                    "//span[contains(text(), 'SKU/SKC')]",
                    "//span[contains(text(), '国家和地区')]",
                    "//span[contains(text(), '品牌管理')]",
                    "//span[contains(text(), '供应商管理')]",
                    "//a[contains(text(), '商品列表')]",
                    "//a[contains(text(), 'SKU/SKC')]",
                    "//a[contains(text(), '国家和地区')]",
                    "//a[contains(text(), '品牌管理')]",
                    "//a[contains(text(), '供应商管理')]",
                    "//*[contains(@class, 'ant-menu-item') and contains(text(), '商品列表')]",
                    "//*[contains(@class, 'ant-menu-item') and contains(text(), 'SKU/SKC')]",
                    "//*[contains(@class, 'ant-menu-item') and contains(text(), '国家和地区')]",
                    "//*[contains(@class, 'ant-menu-item') and contains(text(), '品牌管理')]",
                    "//*[contains(@class, 'ant-menu-item') and contains(text(), '供应商管理')]"
                ]
                
                for selector in direct_submenu_selectors:
                    try:
                        elements = self.page.query_selector_all(selector)
                        for element in elements:
                            if element.is_visible():
                                text = element.text_content().strip()
                                if text and text not in [item['text'] for item in main_data_menu_items]:
                                    main_data_menu_items.append({
                                        'element': element,
                                        'text': text
                                    })
                                    logger.info(f"直接找到主数据子菜单项: {text}")
                    except Exception as e:
                        logger.debug(f"尝试直接选择器 {selector} 失败: {str(e)}")
            
            # 4. 过滤掉非主数据的菜单项，只保留主数据下的子菜单
            # 常见的主数据子菜单名称
            main_data_submenu_names = [
                "商品列表", "SKU/SKC", "国家和地区", "品牌管理", "供应商管理",
                "采购组织", "采购组", "物料组", "计量单位", "币种", "商品分类",
                "属性管理", "特性管理", "包装类型", "物料类型", "销售组织",
                "销售组", "仓库管理", "物流中心", "运输方式", "支付方式",
                "银行信息", "成本中心", "利润中心", "公司代码", "工厂",
                "库存地点", "存储单元", "批次管理", "序列号管理"
            ]
            
            filtered_menu_items = []
            for item in main_data_menu_items:
                if item['text'] in main_data_submenu_names or any(keyword in item['text'] for keyword in ["商品", "SKU", "SKC", "国家", "地区", "品牌", "供应商", "采购", "物料", "计量", "币种", "分类", "属性", "特性", "包装", "销售", "仓库", "物流", "运输", "支付", "银行", "成本", "利润", "公司", "工厂", "库存", "存储", "批次", "序列号"]):
                    filtered_menu_items.append(item)
            
            # 如果过滤后没有找到足够的菜单项，使用原始列表
            if len(filtered_menu_items) < 5:
                filtered_menu_items = main_data_menu_items
            
            logger.info(f"找到主数据下的 {len(filtered_menu_items)} 个子菜单项")
            for item in filtered_menu_items:
                logger.info(f"主数据子菜单项: {item['text']}")
            
            return filtered_menu_items
            
        except Exception as e:
            logger.error(f"获取主数据子菜单项失败: {str(e)}")
            return []
    
    def test_main_data_pages_workflow(self):
        """测试主数据菜单下的所有页面"""
        try:
            # 步骤1: 登录系统
            logger.info("步骤1: 登录系统")
            self.commodity_page.start_step("登录系统")
            login_success = self.commodity_page.login()
            assert login_success, "登录失败"
            self.commodity_page.take_screenshot("登录系统")
            self.commodity_page.end_step("登录系统", "success")
            
            # 步骤2: 打开主数据菜单
            logger.info("步骤2: 打开主数据菜单")
            self.commodity_page.start_step("打开主数据菜单")
            menu_success = self.commodity_page.open_main_data_menu()
            assert menu_success, "打开主数据菜单失败"
            self.page.wait_for_timeout(3000)  # 等待菜单完全展开
            self.commodity_page.take_screenshot("打开主数据菜单")
            self.commodity_page.end_step("打开主数据菜单", "success")
            
            # 步骤3: 获取主数据菜单下的所有子菜单项
            logger.info("步骤3: 获取主数据菜单下的子菜单项")
            main_data_menu_items = self.get_main_data_submenu_items()
            
            if not main_data_menu_items:
                logger.error("未找到主数据下的任何子菜单项")
                return
            
            # 步骤4: 依次打开每个主数据子菜单项并执行查询
            for i, menu_item in enumerate(main_data_menu_items):
                try:
                    menu_text = menu_item['text']
                    logger.info(f"=== 测试主数据子菜单项 {i+1}/{len(main_data_menu_items)}: {menu_text} ===")
                    
                    # 进入子菜单页面
                    self.commodity_page.start_step(f"进入{menu_text}页面")
                    
                    # 确保菜单项可见
                    if not menu_item['element'].is_visible():
                        logger.warning(f"菜单项 {menu_text} 不可见，尝试重新打开主数据菜单")
                        self.commodity_page.open_main_data_menu()
                        self.page.wait_for_timeout(2000)
                        # 重新获取子菜单项
                        main_data_menu_items = self.get_main_data_submenu_items()
                        if i < len(main_data_menu_items):
                            menu_item = main_data_menu_items[i]
                        else:
                            continue
                    
                    # 点击菜单项
                    menu_item['element'].click()
                    self.page.wait_for_timeout(3000)  # 等待页面加载
                    
                    self.commodity_page.take_screenshot(f"进入{menu_text}页面")
                    
                    # 步骤5: 处理时间选择器
                    has_date_picker = self.handle_date_picker(self.commodity_page)
                    
                    # 步骤6: 执行查询
                    self.commodity_page.start_step(f"执行{menu_text}查询")
                    search_success = self.commodity_page.execute_search()
                    if search_success:
                        self.commodity_page.take_screenshot(f"{menu_text}查询结果")
                        self.commodity_page.end_step(f"执行{menu_text}查询", "success")
                    else:
                        self.commodity_page.end_step(f"执行{menu_text}查询", "failed")
                    
                    self.commodity_page.end_step(f"进入{menu_text}页面", "success")
                    
                    # 步骤7: 返回主数据菜单
                    logger.info("返回主数据菜单页面")
                    self.commodity_page.start_step("返回主数据菜单页面")
                    
                    # 重新打开主数据菜单
                    menu_success = self.commodity_page.open_main_data_menu()
                    if menu_success:
                        self.page.wait_for_timeout(2000)  # 等待菜单展开
                        self.commodity_page.take_screenshot("返回主数据菜单页面")
                        self.commodity_page.end_step("返回主数据菜单页面", "success")
                    else:
                        self.commodity_page.end_step("返回主数据菜单页面", "failed")
                    
                    # 等待菜单稳定
                    self.page.wait_for_timeout(2000)
                    
                except Exception as e:
                    logger.error(f"测试菜单项 {menu_item['text']} 失败: {str(e)}")
                    self.commodity_page.take_screenshot(f"{menu_item['text']}_error")
                    # 发生错误后，尝试重新打开主数据菜单，确保后续测试能继续
                    self.commodity_page.open_main_data_menu()
                    self.page.wait_for_timeout(2000)
                    continue
            
            # 步骤8: 生成测试报告
            logger.info("生成测试报告")
            self.commodity_page.generate_simple_html_report()
            
            logger.info("主数据页面测试完成")
            
        except Exception as e:
            logger.error(f"测试流程执行失败: {str(e)}")
            self.commodity_page.take_screenshot("test_workflow_error")
            raise

if __name__ == "__main__":
    # 运行测试
    test = TestMainDataPages()
    test.setup_method()
    try:
        test.test_main_data_pages_workflow()
    finally:
        test.teardown_method()
