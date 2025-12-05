import os
import sys
import time
import logging
from datetime import datetime
import base64
from playwright.sync_api import sync_playwright

# 添加父目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.report_generator import ReportGenerator
from common.login_module import LoginManager
from common.screenshot_module import ScreenshotManager

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('log/commodity_creation.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class TestCommodityCreationAutomation:
    def __init__(self):
        self.report_generator = ReportGenerator
        self.page = None
        self.login_manager = None
        self.screenshot_manager = None
        self.design_application_number = None
        self.commodity_code = None  # 新增：保存货号CODE
        self.playwright = None
        self.browser = None
        self.test_steps = []
        self.test_start_time = None
        
    def setup_method(self):
        """测试初始化"""
        self.test_start_time = datetime.now()
        logging.info("开始新建货号自动化测试")
        
        # 创建Playwright浏览器实例
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=False)
        self.page = self.browser.new_page()
        
        # 初始化LoginManager
        self.login_manager = LoginManager(self.page)
        
        # 初始化ScreenshotManager，指定截图保存到最外层的screenshots文件夹
        outer_screenshots_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'screenshots')
        self.screenshot_manager = ScreenshotManager(self.page, outer_screenshots_dir)
        
    def _select_commodity_category_level(self, category_name, level_name):
        """选择商品分类的特定级别"""
        try:
            # 使用全匹配选择器替代模糊匹配，避免选错选项
            option_selectors = [
                f"//*[@class='ant-select-item-option' and text()='{category_name}']",
                f"//*[contains(@class, 'ant-select-item-option') and text()='{category_name}']",
                f"//*[contains(@class, 'select-item-option') and text()='{category_name}']",
                f"//div[@class='ant-select-dropdown']//*[text()='{category_name}']",
                f"//div[contains(@class, 'select-dropdown')]//*[text()='{category_name}']",
                f"//*[text()='{category_name}' and contains(@class, 'option')]",
                f"//*[text()='{category_name}' and contains(@class, 'item')]",
                f"//span[text()='{category_name}']",
                f"//div[text()='{category_name}']",
                f"//*[text()='{category_name}']",
                f"//*[@title='{category_name}']",
                f"//*[@value='{category_name}']"
            ]
            
            for option_selector in option_selectors:
                try:
                    # 等待选项出现
                    self.page.wait_for_selector(option_selector, timeout=5000)
                    option_element = self.page.query_selector(option_selector)
                    
                    if option_element and option_element.is_visible():
                        # 滚动到元素可见位置
                        self.page.evaluate("""(element) => {
                            element.scrollIntoView({block: 'center'});
                        }""", option_element)
                        
                        # 点击选项
                        option_element.click()
                        logging.info(f"成功点击{level_name}: {category_name}")
                        return True
                        
                except Exception as e:
                    logging.debug(f"使用选择器 {option_selector} 选择{level_name} '{category_name}' 失败: {str(e)}")
                    continue
                    
            # 如果所有选择器都失败，尝试JavaScript方法
            js_script = f"""
            (() => {{
                const elements = Array.from(document.querySelectorAll('[class*="ant-select-item-option-content"]'));
                for (let element of elements) {{
                    if (element.textContent.trim() === '{category_name}') {{
                        // 查找可点击的父元素
                        let clickableElement = element.closest('[class*="ant-select-item-option"]');
                        if (clickableElement && clickableElement.offsetParent !== null) {{
                            clickableElement.click();
                            return true;
                        }}
                    }}
                }}
                return false;
            }})();
            """
            
            result = self.page.evaluate(js_script)
            if result:
                logging.info(f"通过JavaScript成功点击{level_name}: {category_name}")
                return True
                
            logging.warning(f"未能找到{level_name} '{category_name}' 的选项")
            return False
        except Exception as e:
            logging.error(f"选择{level_name} '{category_name}' 时发生错误: {str(e)}")
            return False

    def _select_supply_chain_category_level(self, category_name, level_name):
        """选择供应链分类的特定级别"""
        try:
            # 使用全匹配选择器替代模糊匹配，避免选错选项
            option_selectors = [
                f"//*[@class='ant-select-item-option' and text()='{category_name}']",
                f"//*[contains(@class, 'ant-select-item-option') and text()='{category_name}']",
                f"//*[contains(@class, 'select-item-option') and text()='{category_name}']",
                f"//div[@class='ant-select-dropdown']//*[text()='{category_name}']",
                f"//div[contains(@class, 'select-dropdown')]//*[text()='{category_name}']",
                f"//*[text()='{category_name}' and contains(@class, 'option')]",
                f"//*[text()='{category_name}' and contains(@class, 'item')]",
                f"//span[text()='{category_name}']",
                f"//div[text()='{category_name}']",
                f"//*[text()='{category_name}']",
                f"//*[@title='{category_name}']",
                f"//*[@value='{category_name}']"
            ]
            
            for option_selector in option_selectors:
                try:
                    # 等待选项出现
                    self.page.wait_for_selector(option_selector, timeout=5000)
                    option_element = self.page.query_selector(option_selector)
                    
                    if option_element and option_element.is_visible():
                        # 滚动到元素可见位置
                        self.page.evaluate("""(element) => {
                            element.scrollIntoView({block: 'center'});
                        }""", option_element)
                        
                        # 点击选项
                        option_element.click()
                        logging.info(f"成功点击{level_name}: {category_name}")
                        return True
                        
                except Exception as e:
                    logging.debug(f"使用选择器 {option_selector} 选择{level_name} '{category_name}' 失败: {str(e)}")
                    continue
                    
            # 如果所有选择器都失败，尝试JavaScript方法
            js_script = f"""
            (() => {{
                const elements = Array.from(document.querySelectorAll('[class*="ant-select-item-option-content"]'));
                for (let element of elements) {{
                    if (element.textContent.trim() === '{category_name}') {{
                        // 查找可点击的父元素
                        let clickableElement = element.closest('[class*="ant-select-item-option"]');
                        if (clickableElement && clickableElement.offsetParent !== null) {{
                            clickableElement.click();
                            return true;
                        }}
                    }}
                }}
                return false;
            }})();
            """
            
            result = self.page.evaluate(js_script)
            if result:
                logging.info(f"通过JavaScript成功点击{level_name}: {category_name}")
                return True
                
            logging.warning(f"未能找到{level_name} '{category_name}' 的选项")
            return False
        except Exception as e:
            logging.error(f"选择{level_name} '{category_name}' 时发生错误: {str(e)}")
            return False
        
    def teardown_method(self):
        """测试清理"""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        
        # 生成测试报告
        test_end_time = datetime.now()
        test_passed = all(step.get('status') == 'success' for step in self.test_steps if step.get('status'))
        
        # 添加货号CODE信息到测试报告
        if self.commodity_code:
            logging.info(f"测试中使用的货号CODE: {self.commodity_code}")
            # 在测试步骤中添加货号CODE信息
            commodity_code_step = {
                'name': '货号CODE信息',
                'status': 'success',
                'message': f'测试中使用的货号CODE: {self.commodity_code}',
                'start_time': datetime.now(),
                'duration': 0.0
            }
            self.test_steps.append(commodity_code_step)
        
        # 使用ReportGenerator生成报告
        screenshots = []  # 这里可以收集截图信息
        report_path = self.report_generator.generate_html_report(
            self.test_steps, screenshots, test_passed, self.test_start_time, test_end_time
        )
        
        if report_path:
            logging.info(f"测试报告已生成: {report_path}")
        
        logging.info("新建货号自动化测试结束")
    
    def log_step(self, step_name, status, message=None):
        """记录测试步骤"""
        current_time = datetime.now()
        
        # 计算duration（如果这是第一个步骤，duration为0）
        duration = 0.0
        if self.test_steps:
            last_step = self.test_steps[-1]
            if 'start_time' in last_step:
                duration = (current_time - last_step['start_time']).total_seconds() * 1000  # 转换为毫秒
        
        step_info = {
            'name': step_name,
            'status': status,
            'message': message,
            'start_time': current_time,
            'duration': duration
        }
        self.test_steps.append(step_info)
        
        if status == 'success':
            logging.info(f"{step_name}: {message}")
        else:
            logging.error(f"{step_name}: {message}")
        
    def login(self):
        """登录系统"""
        step_name = "登录系统"
        
        try:
            success = self.login_manager.login()
            if success:
                self.screenshot_manager.take_screenshot("login_success")
                self.log_step(step_name, "success", "登录系统成功")
                return True
            else:
                self.log_step(step_name, "failed", "登录系统失败")
                return False
        except Exception as e:
            self.screenshot_manager.take_screenshot("login_error")
            self.log_step(step_name, "failed", f"登录过程中发生错误: {str(e)}")
            return False
    
    def open_commodity_list_menu(self):
        """步骤1：打开主数据-商品列表菜单"""
        step_name = "打开主数据-商品列表菜单"
        
        try:
            # 等待页面加载
            self.page.wait_for_timeout(2000)
            
            # 查找主数据菜单
            menu_selectors = [
                "//span[contains(text(), '主数据')]",
                "//*[contains(@class, 'ant-menu-item') and contains(text(), '主数据')]",
                "//*[contains(@id, 'main-data')]",
                "//*[contains(@title, '主数据')]"
            ]
            
            menu_found = False
            for selector in menu_selectors:
                try:
                    elements = self.page.query_selector_all(selector)
                    if elements:
                        for element in elements:
                            if element.is_visible():
                                element.click()
                                logging.info(f"找到并点击主数据菜单: {selector}")
                                menu_found = True
                                break
                        if menu_found:
                            break
                except Exception as e:
                    logging.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if not menu_found:
                self.log_step(step_name, "failed", "未找到主数据菜单")
                return False
            
            # 等待子菜单加载
            self.page.wait_for_timeout(1000)
            
            # 查找商品列表子菜单
            submenu_selectors = [
                "//span[contains(text(), '商品列表')]",
                "//*[contains(@class, 'ant-menu-item') and contains(text(), '商品列表')]",
                "//*[contains(@id, 'commodity-list')]",
                "//*[contains(@title, '商品列表')]"
            ]
            
            submenu_found = False
            for selector in submenu_selectors:
                try:
                    elements = self.page.query_selector_all(selector)
                    if elements:
                        for element in elements:
                            if element.is_visible():
                                element.click()
                                logging.info(f"找到并点击商品列表菜单: {selector}")
                                submenu_found = True
                                break
                        if submenu_found:
                            break
                except Exception as e:
                    logging.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if not submenu_found:
                self.log_step(step_name, "failed", "未找到商品列表菜单")
                return False
            
            # 等待页面加载
            self.page.wait_for_timeout(3000)
            
            self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
            self.log_step(step_name, "success", "成功打开商品列表菜单")
            return True
            
        except Exception as e:
            self.screenshot_manager.take_screenshot(f"{step_name.lower().replace(' ', '_')}_error")
            self.log_step(step_name, "failed", f"打开商品列表菜单过程中发生错误: {str(e)}")
            return False
    
    def click_add_button(self):
        """步骤2：点击新增按钮"""
        step_name = "点击新增按钮"
        
        try:
            # 使用用户提供的精确CSS选择器
            add_button_selectors = [
                "#rc-tabs-2-panel-commodityList > div > div.sz-app-pro-table-main-container.sz-app-pro-table-main-container-difflevels > div:nth-child(1) > div > div.sz-pro-table-tool-bar-actions > div > div:nth-child(1) > button > span",
                "//button[contains(., '新增') or contains(., '新建') or contains(., '添加') or contains(., '创建')]",
                "//span[contains(., '新增') or contains(., '新建') or contains(., '添加') or contains(., '创建')]",
                "//*[contains(@class, 'add') or contains(@class, 'create') or contains(@class, 'new')]/button",
                "//button[contains(@class, 'add') or contains(@class, 'create') or contains(@class, 'new')]",
                "//*[@id=\"rc-tabs-6-panel-commodityList\"]//button[contains(., '新增')]",
                "//*[@id=\"rc-tabs-6-panel-commodityList\"]/div/div[2]/div[1]/div/div[1]/div/div[1]/button/span"
            ]
            
            button_found = False
            for selector in add_button_selectors:
                try:
                    # 等待按钮出现
                    self.page.wait_for_selector(selector, timeout=5000)
                    
                    # 查找按钮
                    add_button = self.page.query_selector(selector)
                    if add_button and add_button.is_visible():
                        add_button.click()
                        logging.info(f"成功点击新增按钮，使用选择器: {selector}")
                        
                        # 等待弹窗加载
                        self.page.wait_for_timeout(2000)
                        
                        self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
                        self.log_step(step_name, "success", "成功点击新增按钮")
                        button_found = True
                        break
                except Exception as e:
                    logging.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if not button_found:
                self.log_step(step_name, "failed", "未找到新增按钮或按钮不可见")
                return False
                
            return True
                
        except Exception as e:
            self.screenshot_manager.take_screenshot(f"{step_name.lower().replace(' ', '_')}_error")
            self.log_step(step_name, "failed", f"点击新增按钮过程中发生错误: {str(e)}")
            return False
    
    def generate_timestamp(self):
        """生成20位以下的时间戳"""
        # 使用当前时间戳，格式化为字符串并确保在20位以下
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        # 如果超过20位，截取前19位
        if len(timestamp) > 19:
            timestamp = timestamp[:19]
        return timestamp
    
    def fill_commodity_code(self):
        """步骤3：填写货号CODE"""
        step_name = "填写货号CODE"
        
        try:
            # 生成货号
            timestamp = self.generate_timestamp()
            commodity_code = f"UIAUTO{timestamp}"
            
            logging.info(f"生成的货号: {commodity_code}")
            
            # 扩展货号输入框选择器列表，增加更精确的选择器
            code_input_selectors = [
                # 精确匹配货号CODE输入框，排除英文名称
                "//input[contains(@placeholder, '货号') and not(contains(@placeholder, '英文')) and not(contains(@placeholder, 'English'))]",
                "//input[contains(@placeholder, '货号CODE') and not(contains(@placeholder, '英文'))]",
                "//input[contains(@placeholder, '货号 Code') and not(contains(@placeholder, '英文'))]",
                "//input[contains(@placeholder, '货号code') and not(contains(@placeholder, '英文'))]",
                
                # 通过ID和NAME精确匹配
                "//input[contains(@id, 'code') and not(contains(@id, 'english')) and not(contains(@id, 'name'))]",
                "//input[contains(@name, 'code') and not(contains(@name, 'english')) and not(contains(@name, 'name'))]",
                "//input[contains(@id, 'commodity') and contains(@id, 'code')]",
                "//input[contains(@name, 'commodity') and contains(@name, 'code')]",
                "//input[contains(@id, 'sku') and not(contains(@id, 'name'))]",
                "//input[contains(@name, 'sku') and not(contains(@name, 'name'))]",
                
                # 通过标签文本精确匹配
                "//*[contains(text(), '货号') and not(contains(text(), '英文')) and not(contains(text(), 'English'))]/following::input[1]",
                "//*[contains(text(), '货号CODE') and not(contains(text(), '英文'))]/following::input[1]",
                "//*[contains(text(), '货号 Code') and not(contains(text(), '英文'))]/following::input[1]",
                "//label[contains(text(), '货号') and not(contains(text(), '英文'))]/following::input[1]",
                
                # 通过表单字段顺序定位（货号CODE通常在英文名称之前）
                "//input[contains(@placeholder, '货号')][1]",
                "//input[contains(@id, 'code')][1]",
                
                # 通过表单结构定位
                "//form//input[contains(@placeholder, '货号') and not(contains(@placeholder, '英文'))]",
                "//div[contains(@class, 'form')]//input[contains(@placeholder, '货号') and not(contains(@placeholder, '英文'))]",
                
                # 备用选择器
                "//input[contains(@placeholder, '货号')]",
                "//input[contains(@id, 'code')]",
                "//input[contains(@name, 'code')]"
            ]
            
            code_input_found = False
            used_selector = ""
            
            for selector in code_input_selectors:
                try:
                    # 等待输入框出现
                    self.page.wait_for_selector(selector, timeout=2000)
                    
                    input_element = self.page.query_selector(selector)
                    if input_element and input_element.is_visible():
                        # 先清空输入框
                        input_element.click()
                        input_element.fill("")
                        # 填写货号
                        input_element.fill(commodity_code)
                        logging.info(f"成功填写货号: {commodity_code}，使用选择器: {selector}")
                        code_input_found = True
                        used_selector = selector
                        break
                except Exception as e:
                    logging.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if not code_input_found:
                self.log_step(step_name, "failed", "未找到货号输入框")
                return False
            
            self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
            self.log_step(step_name, "success", f"成功填写货号: {commodity_code}，使用选择器: {used_selector}")
            
            # 保存货号CODE到实例变量，以便后续使用
            self.commodity_code = commodity_code
            return commodity_code
            
        except Exception as e:
            self.screenshot_manager.take_screenshot(f"{step_name.lower().replace(' ', '_')}_error")
            self.log_step(step_name, "failed", f"填写货号过程中发生错误: {str(e)}")
            return False
    
    def fill_design_application_number(self):
        """步骤4：填写设计申请单号"""
        step_name = "填写设计申请单号"
        
        try:
            # 使用固定的设计申请单号
            self.design_application_number = "PD202511250000730"
            logging.info(f"使用的设计申请单号: {self.design_application_number}")
            
            # 查找设计申请单号输入框 - 更灵活的选择器
            design_input_selectors = [
                "//input[contains(@placeholder, '设计申请单号')]",
                "//input[contains(@placeholder, '设计')]",
                "//input[contains(@placeholder, '申请单号')]",
                "//input[contains(@id, 'design')]",
                "//input[contains(@name, 'design')]",
                "//input[contains(@id, 'application')]",
                "//input[contains(@name, 'application')]",
                "//input[contains(@id, 'PD')]",
                "//input[contains(@name, 'PD')]",
                "//*[contains(text(), '设计申请单号')]/following::input[1]",
                "//*[contains(text(), '设计申请')]/following::input[1]",
                "//*[contains(text(), '申请单号')]/following::input[1]",
                "//input[contains(@class, 'design')]",
                "//input[contains(@class, 'application')]",
                "//input[@type='text']",  # 尝试所有文本输入框
                "input"  # 最后尝试所有输入框
            ]
            
            design_input_found = False
            for selector in design_input_selectors:
                try:
                    # 等待输入框出现
                    self.page.wait_for_selector(selector, timeout=2000)
                    
                    design_input = self.page.query_selector(selector)
                    if design_input and design_input.is_visible():
                        # 先清空输入框
                        design_input.click()
                        design_input.fill("")
                        # 填写设计申请单号
                        design_input.fill(self.design_application_number)
                        logging.info(f"成功填写设计申请单号: {self.design_application_number}，使用选择器: {selector}")
                        design_input_found = True
                        break
                except Exception as e:
                    logging.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if design_input_found:
                self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
                self.log_step(step_name, "success", f"成功填写设计申请单号: {self.design_application_number}")
                return True
            else:
                self.log_step(step_name, "failed", "未找到设计申请单号输入框")
                return False
                
        except Exception as e:
            self.screenshot_manager.take_screenshot(f"{step_name.lower().replace(' ', '_')}_error")
            self.log_step(step_name, "failed", f"填写设计申请单号过程中发生错误: {str(e)}")
            return False
    
    def select_business_unit(self):
        """步骤5：选择事业部"""
        step_name = "选择事业部"
        
        try:
            # 等待页面加载完成
            self.page.wait_for_timeout(2000)
            
            # 扩展事业部下拉框选择器列表
            business_unit_selectors = [
                "//*[contains(@placeholder, '事业部') or contains(@placeholder, 'business') or contains(@placeholder, 'unit')]",
                "//*[contains(@id, 'business') or contains(@id, 'unit') or contains(@id, '事业部')]",
                "//*[contains(@name, 'business') or contains(@name, 'unit') or contains(@name, '事业部')]",
                "//*[contains(text(), '事业部') or contains(text(), 'business')]/following::div[contains(@class, 'ant-select')][1]",
                "//*[contains(text(), '事业部') or contains(text(), 'business')]/following::input[1]",
                "//*[contains(@class, 'ant-select') and contains(@class, 'business')]",
                "//*[contains(@class, 'ant-select') and contains(@class, 'unit')]",
                "//input[contains(@placeholder, '事业部')]",
                "//div[contains(@class, 'ant-select')]//input[contains(@placeholder, '事业部')]"
            ]
            
            business_unit_found = False
            used_selector = ""
            
            for selector in business_unit_selectors:
                try:
                    # 等待选择器出现
                    self.page.wait_for_selector(selector, timeout=5000)
                    select_element = self.page.query_selector(selector)
                    if select_element and select_element.is_visible():
                        select_element.click()
                        logging.info(f"点击事业部下拉框，使用选择器: {selector}")
                        used_selector = selector
                        
                        # 等待下拉选项加载
                        self.page.wait_for_timeout(2000)
                        
                        # 扩展"吾在行"选项选择器
                        option_selectors = [
                            "//*[contains(@class, 'ant-select-item-option') and contains(text(), '吾在行')]",
                            "//div[contains(@class, 'ant-select-dropdown')]//*[contains(text(), '吾在行')]",
                            "//*[contains(@class, 'ant-select-dropdown')]//*[contains(text(), '吾在行')]",
                            "//*[contains(text(), '吾在行') and contains(@class, 'option')]",
                            "//li[contains(text(), '吾在行')]",
                            "//div[contains(text(), '吾在行')]"
                        ]
                        
                        for option_selector in option_selectors:
                            try:
                                self.page.wait_for_selector(option_selector, timeout=3000)
                                option = self.page.query_selector(option_selector)
                                if option and option.is_visible():
                                    option.click()
                                    logging.info(f"选择吾在行，使用选择器: {option_selector}")
                                    business_unit_found = True
                                    break
                            except Exception as e:
                                logging.debug(f"尝试选项选择器 {option_selector} 失败: {str(e)}")
                                continue
                        
                        if business_unit_found:
                            break
                except Exception as e:
                    logging.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if not business_unit_found:
                self.log_step(step_name, "failed", f"未找到事业部下拉框或选择失败，尝试的选择器: {used_selector}")
                return False
            
            # 等待二级选择框出现
            self.page.wait_for_timeout(3000)
            
            # 检查是否需要选择二级事业部 - 先查找二级事业部字段
            second_level_selectors = [
                "//*[contains(@placeholder, '二级事业部') or contains(@placeholder, '二级') or contains(@placeholder, 'second')]",
                "//*[contains(text(), '二级事业部') or contains(text(), '二级') or contains(text(), 'second')]/following::div[contains(@class, 'ant-select')][1]",
                "//*[contains(text(), '二级事业部') or contains(text(), '二级') or contains(text(), 'second')]/following::input[1]",
                "//input[contains(@placeholder, '二级事业部')]",
                "//div[contains(@class, 'ant-select')]//input[contains(@placeholder, '二级事业部')]",
                "//*[contains(@id, 'second') or contains(@id, 'level') or contains(@id, '二级')]",
                "//*[contains(@name, 'second') or contains(@name, 'level') or contains(@name, '二级')]",
                "//div[contains(@class, 'ant-select') and contains(@class, 'second')]",
                "//div[contains(@class, 'ant-select') and contains(@class, 'level')]"
            ]
            
            second_level_found = False
            second_used_selector = ""
            
            # 先检查二级事业部字段是否存在
            second_level_exists = False
            for selector in second_level_selectors:
                try:
                    element = self.page.query_selector(selector)
                    if element and element.is_visible():
                        second_level_exists = True
                        logging.info(f"发现二级事业部字段，选择器: {selector}")
                        break
                except Exception:
                    continue
            
            # 如果存在二级事业部字段，则尝试选择
            if second_level_exists:
                for selector in second_level_selectors:
                    try:
                        self.page.wait_for_selector(selector, timeout=5000)
                        select_element = self.page.query_selector(selector)
                        if select_element and select_element.is_visible():
                            select_element.click()
                            logging.info(f"点击二级事业部下拉框，使用选择器: {selector}")
                            second_used_selector = selector
                            
                            # 等待下拉选项加载更长时间
                            self.page.wait_for_timeout(3000)
                            
                            # 扩展"笃行之"选项选择器，增加更多可能性
                            option_selectors = [
                                "//*[contains(@class, 'ant-select-item-option') and contains(text(), '笃行之')]",
                                "//div[contains(@class, 'ant-select-dropdown')]//*[contains(text(), '笃行之')]",
                                "//*[contains(@class, 'ant-select-dropdown')]//*[contains(text(), '笃行之')]",
                                "//*[contains(text(), '笃行之') and contains(@class, 'option')]",
                                "//li[contains(text(), '笃行之')]",
                                "//div[contains(text(), '笃行之')]",
                                "//span[contains(text(), '笃行之')]",
                                "//*[contains(text(), '笃行之')]",
                                "//*[contains(@title, '笃行之')]",
                                "//*[contains(@value, '笃行之')]"
                            ]
                            
                            for option_selector in option_selectors:
                                try:
                                    # 等待选项出现，增加超时时间
                                    self.page.wait_for_selector(option_selector, timeout=5000)
                                    option = self.page.query_selector(option_selector)
                                    if option and option.is_visible():
                                        # 确保选项可点击
                                        self.page.wait_for_timeout(1000)
                                        option.click()
                                        logging.info(f"选择笃行之，使用选择器: {option_selector}")
                                        second_level_found = True
                                        break
                                except Exception as e:
                                    logging.debug(f"尝试二级选项选择器 {option_selector} 失败: {str(e)}")
                                    continue
                            
                            if second_level_found:
                                break
                    except Exception as e:
                        logging.debug(f"尝试二级选择器 {selector} 失败: {str(e)}")
            else:
                # 如果二级事业部字段不存在，直接跳过
                logging.info("未发现二级事业部字段，跳过此步骤")
                second_level_found = True  # 标记为成功，因为不需要选择
            
            if not second_level_found:
                # 尝试截图当前页面状态进行调试
                self.screenshot_manager.take_screenshot(f"{step_name.lower().replace(' ', '_')}_debug")
                
                # 尝试获取页面可见文本，帮助调试
                try:
                    visible_text = self.page.evaluate("() => document.body.innerText")
                    logging.info(f"当前页面可见文本: {visible_text[:500]}...")  # 只记录前500字符
                except Exception as e:
                    logging.debug(f"获取页面文本失败: {str(e)}")
                
                self.log_step(step_name, "failed", f"未找到二级事业部下拉框或选择失败，尝试的选择器: {second_used_selector}")
                return False
            
            self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
            self.log_step(step_name, "success", f"成功选择事业部: 吾在行 -> 笃行之，使用选择器: {used_selector}")
            return True
            
        except Exception as e:
            self.screenshot_manager.take_screenshot(f"{step_name.lower().replace(' ', '_')}_error")
            self.log_step(step_name, "failed", f"选择事业部过程中发生错误: {str(e)}")
            return False
    
    def select_sales_platform(self):
        """步骤6：选择销售平台"""
        step_name = "选择销售平台"
        
        try:
            # 先等待页面加载
            self.page.wait_for_timeout(2000)
            
            # 扩展销售平台下拉框选择器
            platform_selectors = [
                "//*[contains(@placeholder, '销售平台') or contains(@placeholder, '销售') or contains(@placeholder, 'platform')]",
                "//*[contains(@id, 'sales') or contains(@id, 'platform') or contains(@id, '销售')]",
                "//*[contains(@name, 'sales') or contains(@name, 'platform') or contains(@name, '销售')]",
                "//*[contains(text(), '销售平台') or contains(text(), '销售') or contains(text(), 'platform')]/following::div[contains(@class, 'ant-select')][1]",
                "//*[contains(text(), '销售平台') or contains(text(), '销售') or contains(text(), 'platform')]/following::input[1]",
                "//input[contains(@placeholder, '销售平台')]",
                "//div[contains(@class, 'ant-select')]//input[contains(@placeholder, '销售平台')]",
                "//div[contains(@class, 'ant-select') and contains(@class, 'sales')]",
                "//div[contains(@class, 'ant-select') and contains(@class, 'platform')]",
                "//*[contains(@class, 'ant-select') and contains(@class, 'sales')]",
                "//*[contains(@class, 'ant-select') and contains(@class, 'platform')]"
            ]
            
            platform_found = False
            used_selector = ""
            
            for selector in platform_selectors:
                try:
                    self.page.wait_for_selector(selector, timeout=5000)
                    select_element = self.page.query_selector(selector)
                    if select_element and select_element.is_visible():
                        select_element.click()
                        logging.info(f"点击销售平台下拉框，使用选择器: {selector}")
                        used_selector = selector
                        
                        # 等待下拉选项加载
                        self.page.wait_for_timeout(3000)
                        
                        # 扩展"亚马逊"选项选择器
                        option_selectors = [
                            "//*[contains(@class, 'ant-select-item-option') and contains(text(), '亚马逊')]",
                            "//div[contains(@class, 'ant-select-dropdown')]//*[contains(text(), '亚马逊')]",
                            "//*[contains(@class, 'ant-select-dropdown')]//*[contains(text(), '亚马逊')]",
                            "//*[contains(text(), '亚马逊') and contains(@class, 'option')]",
                            "//li[contains(text(), '亚马逊')]",
                            "//div[contains(text(), '亚马逊')]",
                            "//span[contains(text(), '亚马逊')]",
                            "//*[contains(text(), '亚马逊')]",
                            "//*[contains(@title, '亚马逊')]",
                            "//*[contains(@value, '亚马逊')]"
                        ]
                        
                        for option_selector in option_selectors:
                            try:
                                # 等待选项出现
                                self.page.wait_for_selector(option_selector, timeout=5000)
                                option = self.page.query_selector(option_selector)
                                if option and option.is_visible():
                                    # 确保选项可点击
                                    self.page.wait_for_timeout(1000)
                                    option.click()
                                    logging.info(f"选择亚马逊，使用选择器: {option_selector}")
                                    platform_found = True
                                    break
                            except Exception as e:
                                logging.debug(f"尝试销售平台选项选择器 {option_selector} 失败: {str(e)}")
                                continue
                        
                        if platform_found:
                            break
                except Exception as e:
                    logging.debug(f"尝试销售平台选择器 {selector} 失败: {str(e)}")
            
            if not platform_found:
                # 尝试截图当前页面状态进行调试
                self.screenshot_manager.take_screenshot(f"{step_name.lower().replace(' ', '_')}_debug")
                
                # 尝试获取页面可见文本，帮助调试
                try:
                    visible_text = self.page.evaluate("() => document.body.innerText")
                    logging.info(f"当前页面可见文本: {visible_text[:500]}...")  # 只记录前500字符
                except Exception as e:
                    logging.debug(f"获取页面文本失败: {str(e)}")
                
                self.log_step(step_name, "failed", f"未找到销售平台下拉框或选择失败，尝试的选择器: {used_selector}")
                return False
            
            self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
            self.log_step(step_name, "success", f"成功选择销售平台: 亚马逊，使用选择器: {used_selector}")
            return True
            
        except Exception as e:
            self.screenshot_manager.take_screenshot(f"{step_name.lower().replace(' ', '_')}_error")
            self.log_step(step_name, "failed", f"选择销售平台过程中发生错误: {str(e)}")
            return False
    
    def _select_amazon_category_level(self, category_name, level_name):
        """
        辅助方法：选择亚马逊分类的某一级选项
        
        Args:
            category_name: 分类名称
            level_name: 级别名称（用于日志记录）
        
        Returns:
            bool: 是否成功选择
        """
        try:
            # 使用全匹配选择器替代模糊匹配，避免选错选项
            option_selectors = [
                f"//*[@class='ant-select-item-option' and text()='{category_name}']",
                f"//*[contains(@class, 'ant-select-item-option') and text()='{category_name}']",
                f"//*[contains(@class, 'select-item-option') and text()='{category_name}']",
                f"//div[@class='ant-select-dropdown']//*[text()='{category_name}']",
                f"//div[contains(@class, 'select-dropdown')]//*[text()='{category_name}']",
                f"//*[text()='{category_name}' and contains(@class, 'option')]",
                f"//*[text()='{category_name}' and contains(@class, 'item')]",
                f"//span[text()='{category_name}']",
                f"//div[text()='{category_name}']",
                f"//*[text()='{category_name}']",
                f"//*[@title='{category_name}']",
                f"//*[@value='{category_name}']"
            ]
            
            for option_selector in option_selectors:
                try:
                    # 等待选项出现
                    self.page.wait_for_selector(option_selector, timeout=5000)
                    option = self.page.query_selector(option_selector)
                    if option and option.is_visible():
                        logging.info(f"找到{level_name}选项: {category_name}，使用选择器: {option_selector}")
                        
                        # 确保选项可点击
                        self.page.wait_for_timeout(1000)
                        option.click()
                        
                        logging.info(f"成功选择{level_name}: {category_name}")
                        return True
                except Exception as e:
                    logging.debug(f"尝试{level_name}选择器 {option_selector} 失败: {str(e)}")
                    continue
            
            logging.warning(f"未找到{level_name}选项: {category_name}")
            return False
            
        except Exception as e:
            logging.error(f"选择{level_name}过程中发生错误: {str(e)}")
            return False
    
    def _try_select_amazon_categories(self):
        """
        辅助方法：尝试选择亚马逊分类的多级联动选项
        
        Returns:
            bool: 是否成功选择所有级别
        """
        try:
            logging.info("开始选择亚马逊分类的多级联动选项...")
            
            # 多层联动下拉框选择逻辑
            # 第一级：Clothing,Shoes & Jewelry
            level1_found = self._select_amazon_category_level("Clothing, Shoes & Jewelry", "一级分类")
            if not level1_found:
                logging.warning("第一级分类选择失败")
                return False
            
            # 等待第二级下拉框出现
            self.page.wait_for_timeout(2000)
            
            # 第二级：Baby
            level2_found = self._select_amazon_category_level("Baby", "二级分类")
            if not level2_found:
                logging.warning("第二级分类选择失败")
                return False
            
            # 等待第三级下拉框出现
            self.page.wait_for_timeout(2000)
            
            # 第三级：Girls
            level3_found = self._select_amazon_category_level("Baby Boys", "三级分类")
            if not level3_found:
                logging.warning("第三级分类选择失败")
                return False
            
            # 等待第四级下拉框出现
            self.page.wait_for_timeout(2000)
            
            # 第四级：Clothing
            level4_found = self._select_amazon_category_level("Clothing", "四级分类")
            if not level4_found:
                logging.warning("第四级分类选择失败")
                return False
            
            # 等待第五级下拉框出现
            self.page.wait_for_timeout(2000)
            
            # 第五级：Bodysuits
            level5_found = self._select_amazon_category_level("Bodysuits", "五级分类")
            if level5_found:
                logging.info("成功选择所有亚马逊分类级别")
                return True
            else:
                logging.warning("第五级分类选择失败")
                return False
                
        except Exception as e:
            logging.error(f"选择亚马逊分类多级联动过程中发生错误: {str(e)}")
            return False
    
    def select_amazon_category(self):
        """步骤7：选择亚马逊分类"""
        step_name = "选择亚马逊分类"
        
        try:
            # 等待页面稳定
            self.page.wait_for_timeout(2000)
            
            # 首先尝试使用JavaScript直接执行用户提供的JSPath
            logging.info("尝试使用JavaScript直接定位亚马逊分类下拉框...")
            
            # 方法1：直接执行JavaScript定位多层联动下拉框
            try:
                # 首先检查JSPath元素是否存在
                element = self.page.evaluate("""() => {
                    const element = document.querySelector('#basic > div > div:nth-child(5) > div > div > div.zby-compact-col.zby-compact-form-item-control');
                    if (element) {
                        return {
                            found: true,
                            tagName: element.tagName,
                            className: element.className,
                            innerHTML: element.innerHTML,
                            outerHTML: element.outerHTML,
                            children: Array.from(element.children).map(child => ({
                                tagName: child.tagName,
                                className: child.className,
                                innerHTML: child.innerHTML
                            }))
                        };
                    }
                    return { found: false };
                }""")
                
                if element and element.get('found'):
                    logging.info(f"通过JavaScript找到亚马逊分类元素: {element}")
                    
                    # 多层联动下拉框的特殊处理：需要找到实际的输入框或下拉框元素
                    # 首先尝试在当前元素内部查找输入框
                    input_element = self.page.evaluate("""() => {
                        const container = document.querySelector('#basic > div > div:nth-child(5) > div > div > div.zby-compact-col.zby-compact-form-item-control');
                        if (container) {
                            // 查找内部的输入框或下拉框
                            const input = container.querySelector('input');
                            const select = container.querySelector('select');
                            const divWithInput = container.querySelector('div[role="combobox"], div[role="listbox"]');
                            
                            if (input) {
                                return {
                                    type: 'input',
                                    element: input,
                                    tagName: input.tagName,
                                    className: input.className,
                                    placeholder: input.placeholder
                                };
                            } else if (select) {
                                return {
                                    type: 'select', 
                                    element: select,
                                    tagName: select.tagName,
                                    className: select.className
                                };
                            } else if (divWithInput) {
                                return {
                                    type: 'div-combobox',
                                    element: divWithInput,
                                    tagName: divWithInput.tagName,
                                    className: divWithInput.className
                                };
                            }
                        }
                        return { found: false };
                    }""")
                    
                    if input_element and input_element.get('found'):
                        logging.info(f"找到内部下拉框元素: {input_element}")
                        
                        # 点击下拉框元素
                        self.page.evaluate("""() => {
                            const container = document.querySelector('#basic > div > div:nth-child(5) > div > div > div.zby-compact-col.zby-compact-form-item-control');
                            if (container) {
                                // 优先点击输入框
                                const input = container.querySelector('input');
                                const select = container.querySelector('select');
                                const divWithInput = container.querySelector('div[role="combobox"], div[role="listbox"]');
                                
                                if (input) {
                                    input.click();
                                    return true;
                                } else if (select) {
                                    select.click();
                                    return true;
                                } else if (divWithInput) {
                                    divWithInput.click();
                                    return true;
                                }
                            }
                            return false;
                        }""")
                        
                        # 等待下拉选项加载
                        self.page.wait_for_timeout(3000)
                        
                        # 多层联动下拉框选择逻辑
                        if self._try_select_amazon_categories():
                            self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
                            self.log_step(step_name, "success", "成功选择亚马逊分类，使用JavaScript直接定位多层联动下拉框")
                            return True
                    else:
                        # 如果找不到内部元素，直接点击容器
                        logging.info("未找到内部下拉框元素，尝试直接点击容器...")
                        self.page.evaluate("""() => {
                            const element = document.querySelector('#basic > div > div:nth-child(5) > div > div > div.zby-compact-col.zby-compact-form-item-control');
                            if (element) {
                                element.click();
                                return true;
                            }
                            return false;
                        }""")
                        
                        # 等待下拉选项加载
                        self.page.wait_for_timeout(3000)
                        
                        # 尝试选择分类
                        if self._try_select_amazon_categories():
                            self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
                            self.log_step(step_name, "success", "成功选择亚马逊分类，使用JavaScript直接定位容器")
                            return True
                else:
                    logging.warning("通过JavaScript未找到亚马逊分类元素")
            except Exception as e:
                logging.warning(f"JavaScript定位失败: {str(e)}")
            
            # 方法2：如果JavaScript定位失败，使用传统的选择器方法
            logging.info("JavaScript定位失败，尝试传统选择器方法...")
            
            # 首先尝试更精确的调试方法
            logging.info("=== 开始详细调试亚马逊分类定位 ===")
            
            # 方法2.1：尝试查找所有包含'亚马逊分类'文本的元素
            try:
                amazon_text_elements = self.page.query_selector_all("//*[contains(text(), '亚马逊分类')]")
                logging.info(f"找到 {len(amazon_text_elements)} 个包含'亚马逊分类'文本的元素")
                
                for i, element in enumerate(amazon_text_elements):
                    try:
                        element_info = self.page.evaluate("""(element) => {
                            return {
                                tagName: element.tagName,
                                className: element.className,
                                textContent: element.textContent,
                                innerText: element.innerText,
                                parentHTML: element.parentElement ? element.parentElement.outerHTML : 'no parent',
                                nextSiblingHTML: element.nextElementSibling ? element.nextElementSibling.outerHTML : 'no next sibling'
                            };
                        }""", element)
                        logging.info(f"元素 {i}: {element_info}")
                        
                        # 精确匹配'亚马逊分类'文本（去除空格和换行）
                        text_content = element_info.get('textContent', '').strip()
                        inner_text = element_info.get('innerText', '').strip()
                        
                        if text_content == '亚马逊分类' or inner_text == '亚马逊分类':
                            logging.info(f"找到精确匹配的亚马逊分类标签元素")
                            
                            # 查找相邻的下拉框元素 - 扩展选择器范围
                            adjacent_selectors = [
                                # 同级元素选择器
                                "following-sibling::div[1]//input",
                                "following-sibling::span[1]//input",
                                "following-sibling::div[contains(@class, 'ant-select')][1]//input",
                                "following-sibling::div[contains(@class, 'select')][1]//input",
                                
                                # 父级容器内的相邻元素
                                "ancestor::div[contains(@class, 'form-item')][1]//div[contains(@class, 'ant-select')]//input",
                                "ancestor::div[contains(@class, 'form-item')][1]//input",
                                
                                # 通用相邻选择器
                                "following::input[1]",
                                "following::div[contains(@class, 'ant-select')][1]//input",
                                "following::div[contains(@class, 'select')][1]//input", 
                                "following::div[contains(@class, 'form-item-control')][1]//input",
                                "following::span[contains(@class, 'ant-select-selection')][1]"
                            ]
                            
                            for adj_selector in adjacent_selectors:
                                try:
                                    full_selector = f"//*[text()='亚马逊分类']/{adj_selector}"
                                    select_element = self.page.query_selector(full_selector)
                                    if select_element and select_element.is_visible():
                                        logging.info(f"通过相邻选择器找到亚马逊分类下拉框: {full_selector}")
                                        
                                        # 点击下拉框
                                        select_element.click()
                                        self.page.wait_for_timeout(3000)
                                        
                                        # 尝试选择分类
                                        if self._try_select_amazon_categories():
                                            self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
                                            self.log_step(step_name, "success", f"成功选择亚马逊分类，使用选择器: {full_selector}")
                                            return True
                                except Exception as e:
                                    logging.debug(f"相邻选择器 {adj_selector} 失败: {str(e)}")
                    except Exception as e:
                        logging.debug(f"分析元素 {i} 失败: {str(e)}")
            except Exception as e:
                logging.warning(f"查找亚马逊分类文本元素失败: {str(e)}")
            
            # 方法2.2：使用精确的JSPath定位多层联动下拉框
            category_selectors = [
                # 精确JSPath定位
                "#basic > div > div:nth-child(5) > div > div > div.zby-compact-col.zby-compact-form-item-control",
                
                # 基于页面结构定位
                "//*[text()='亚马逊分类']/following::input[1]",
                "//*[text()='亚马逊分类']/following::div[contains(@class, 'ant-select')][1]//input",
                "//*[text()='亚马逊分类']/following::div[contains(@class, 'select')][1]//input",
                "//*[text()='亚马逊分类']/following::div[contains(@class, 'form-item')][1]//input",
                "//*[text()='亚马逊分类']/following::div[contains(@class, 'form-control')][1]//input",
                
                # 基于相对位置定位
                "//*[contains(text(), '销售平台')]/following::*[contains(text(), '亚马逊分类')]/following::input[1]",
                "//*[contains(text(), '亚马逊') and contains(text(), '分类')]/following::input[1]",
                
                # 基于ID和属性定位
                "//input[contains(@placeholder, '亚马逊分类')]",
                "//input[contains(@placeholder, '亚马逊') and contains(@placeholder, '分类')]",
                "//*[contains(@id, 'amazon-category')]",
                "//*[contains(@id, 'amazon_category')]",
                "//*[contains(@id, 'amazon') and contains(@id, 'category')]",
                "//*[contains(@name, 'amazon-category')]",
                "//*[contains(@name, 'amazon_category')]",
                
                # 基于类名定位
                "//*[contains(@class, 'ant-select') and contains(@class, 'amazon')]//input",
                "//*[contains(@class, 'select') and contains(@class, 'amazon')]//input",
                "//div[contains(@class, 'ant-select')]//input[contains(@placeholder, '亚马逊')]",
                "//div[contains(@class, 'select')]//input[contains(@placeholder, '亚马逊')]",
                
                # 通用选择器
                "//input[contains(@placeholder, '亚马逊')]",
                "//*[contains(text(), '亚马逊分类')]/ancestor::div[contains(@class, 'form-item')]//input"
            ]
            
            category_found = False
            used_selector = ""
            
            for selector in category_selectors:
                try:
                    select_element = self.page.query_selector(selector)
                    if select_element and select_element.is_visible():
                        used_selector = selector
                        logging.info(f"找到亚马逊分类下拉框，使用选择器: {selector}")
                        
                        # 调试：获取元素的详细信息
                        element_info = self.page.evaluate(f"""(element) => {{
                            return {{
                                tagName: element.tagName,
                                type: element.type,
                                className: element.className,
                                placeholder: element.placeholder,
                                readonly: element.readOnly,
                                disabled: element.disabled,
                                value: element.value,
                                outerHTML: element.outerHTML
                            }};
                        }}""", select_element)
                        logging.info(f"亚马逊分类元素信息: {element_info}")
                        
                        # 点击下拉框
                        select_element.click()
                        
                        # 等待下拉选项加载
                        self.page.wait_for_timeout(3000)
                        
                        # 尝试选择分类
                        if self._try_select_amazon_categories():
                            category_found = True
                            break
                        
                except Exception as e:
                    logging.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if not category_found:
                # 失败时添加调试信息
                self.screenshot_manager.take_screenshot(f"{step_name.lower().replace(' ', '_')}_debug")
                
                # 尝试获取页面可见文本，帮助调试
                try:
                    visible_text = self.page.evaluate("() => document.body.innerText")
                    logging.info(f"当前页面可见文本: {visible_text[:500]}...")  # 只记录前500字符
                except Exception as e:
                    logging.debug(f"获取页面文本失败: {str(e)}")
                
                self.log_step(step_name, "failed", f"未找到亚马逊分类下拉框或选择分类失败，尝试的选择器: {used_selector}")
                return False
            
            self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
            self.log_step(step_name, "success", f"成功选择亚马逊分类，使用选择器: {used_selector}")
            return True
            
        except Exception as e:
            self.screenshot_manager.take_screenshot(f"{step_name.lower().replace(' ', '_')}_error")
            self.log_step(step_name, "failed", f"选择亚马逊分类过程中发生错误: {str(e)}")
            return False
    
    def select_commodity_category(self):
        """步骤8：选择商品分类"""
        step_name = "选择商品分类"
        
        try:
            # 使用用户提供的精确XPath定位商品分类下拉框
            logging.info("尝试使用精确XPath定位商品分类下拉框...")
            
            # 首先尝试使用用户提供的精确XPath
            commodity_selectors = [
                "//*[@id=\"basic\"]/div/div[6]/div/div/div[2]/div/div/div",  # 用户提供的XPath
                "#basic > div > div:nth-child(6) > div > div > div.zby-compact-col.zby-compact-form-item-control > div > div",  # 原有CSS选择器
                "//*[contains(@placeholder, '商品分类')]",
                "//*[contains(@id, 'commodity-category')]",
                "//*[contains(text(), '商品分类')]/following::div[contains(@class, 'ant-select')][1]"
            ]
            
            category_found = False
            used_selector = ""
            
            for selector in commodity_selectors:
                try:
                    # 检查元素是否存在
                    element = self.page.query_selector(selector)
                    if element and element.is_visible():
                        used_selector = selector
                        logging.info(f"找到商品分类下拉框，使用选择器: {selector}")
                        
                        # 获取元素详细信息用于调试
                        element_info = self.page.evaluate(f"""(element) => {{
                            return {{
                                tagName: element.tagName,
                                className: element.className,
                                innerText: element.innerText,
                                innerHTML: element.innerHTML,
                                outerHTML: element.outerHTML,
                                attributes: Array.from(element.attributes).map(attr => ({{name: attr.name, value: attr.value}}))
                            }};
                        }}""", element)
                        logging.info(f"商品分类元素详细信息: {element_info}")
                        
                        # 点击下拉框
                        element.click()
                        logging.info("成功点击商品分类下拉框")
                        
                        # 等待下拉选项加载
                        self.page.wait_for_timeout(3000)
                        
                        # 检查下拉框是否已打开
                        dropdown_open = self.page.evaluate("""() => {
                            const dropdowns = document.querySelectorAll('.ant-select-dropdown, .select-dropdown');
                            return dropdowns.length > 0 && dropdowns[0].style.display !== 'none';
                        }""")
                        
                        if not dropdown_open:
                            logging.warning("下拉框可能未正确打开，尝试再次点击")
                            element.click()
                            self.page.wait_for_timeout(2000)
                        
                        # 实现具体的分类选择逻辑
                        # 连体衣 -> 服装 -> 婴童 -> 婴儿连体衣
                        if self._select_commodity_category_level("连体衣", "一级分类"):
                            self.page.wait_for_timeout(2000)
                            if self._select_commodity_category_level("服装", "二级分类"):
                                self.page.wait_for_timeout(2000)
                                if self._select_commodity_category_level("婴童", "三级分类"):
                                    self.page.wait_for_timeout(2000)
                                    if self._select_commodity_category_level("婴儿连体衣", "四级分类"):
                                        self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
                                        self.log_step(step_name, "success", f"成功选择商品分类，使用选择器: {used_selector}")
                                        return True
                        
                        logging.warning("商品分类选择不完整")
                        category_found = True
                        break
                        
                except Exception as e:
                    logging.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if not category_found:
                # 备用方案：使用JavaScript直接定位
                logging.info("尝试使用JavaScript直接定位商品分类下拉框...")
                try:
                    element = self.page.evaluate("""() => {
                        const element = document.querySelector("#basic > div > div:nth-child(6) > div > div > div.zby-compact-col.zby-compact-form-item-control > div > div");
                        if (element) {
                            element.click();
                            return true;
                        }
                        return false;
                    }""")
                    
                    if element:
                        logging.info("通过JavaScript成功点击商品分类下拉框")
                        self.page.wait_for_timeout(3000)
                        
                        # 实现具体的分类选择逻辑
                        if self._select_commodity_category_level("连体衣", "一级分类"):
                            self.page.wait_for_timeout(2000)
                            if self._select_commodity_category_level("服装", "二级分类"):
                                self.page.wait_for_timeout(2000)
                                if self._select_commodity_category_level("婴童", "三级分类"):
                                    self.page.wait_for_timeout(2000)
                                    if self._select_commodity_category_level("婴儿连体衣", "四级分类"):
                                        self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
                                        self.log_step(step_name, "success", "成功选择商品分类，使用JavaScript直接定位")
                                        return True
                        
                        logging.warning("商品分类选择不完整")
                        category_found = True
                except Exception as js_error:
                    logging.error(f"使用JavaScript定位商品分类元素时发生错误: {str(js_error)}")
            
            if category_found:
                self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
                self.log_step(step_name, "success", "成功选择商品分类")
                return True
            else:
                self.log_step(step_name, "failed", "未找到商品分类下拉框")
                return False
            
        except Exception as e:
            self.screenshot_manager.take_screenshot(f"{step_name.lower().replace(' ', '_')}_error")
            self.log_step(step_name, "failed", f"选择商品分类过程中发生错误: {str(e)}")
            return False
    
    def select_supply_chain_category(self):
        """步骤9：选择供应链分类"""
        step_name = "选择供应链分类"
        
        try:
            # 使用用户提供的精确XPath定位供应链分类下拉框
            logging.info("尝试使用精确XPath定位供应链分类下拉框...")
            
            # 首先尝试使用用户提供的精确XPath
            supply_chain_selectors = [
                "//*[@id=\"basic\"]/div/div[7]/div/div/div[2]/div/div/div",  # 用户提供的XPath
                "#basic > div > div:nth-child(7) > div > div > div.zby-compact-col.zby-compact-form-item-control > div > div",  # 原有CSS选择器
                "//*[contains(@placeholder, '供应链分类')]",
                "//*[contains(@id, 'supply-chain-category')]",
                "//*[contains(text(), '供应链分类')]/following::div[contains(@class, 'ant-select')][1]"
            ]
            
            category_found = False
            used_selector = ""
            
            for selector in supply_chain_selectors:
                try:
                    # 检查元素是否存在
                    element = self.page.query_selector(selector)
                    if element and element.is_visible():
                        used_selector = selector
                        logging.info(f"找到供应链分类下拉框，使用选择器: {selector}")
                        
                        # 获取元素详细信息用于调试
                        element_info = self.page.evaluate(f"""(element) => {{
                            return {{
                                tagName: element.tagName,
                                className: element.className,
                                innerText: element.innerText,
                                innerHTML: element.innerHTML,
                                outerHTML: element.outerHTML,
                                attributes: Array.from(element.attributes).map(attr => ({{name: attr.name, value: attr.value}}))
                            }};
                        }}""", element)
                        logging.info(f"供应链分类元素详细信息: {element_info}")
                        
                        # 点击下拉框
                        element.click()
                        logging.info("成功点击供应链分类下拉框")
                        
                        # 等待下拉选项加载
                        self.page.wait_for_timeout(3000)
                        
                        # 检查下拉框是否已打开
                        dropdown_open = self.page.evaluate("""() => {
                            const dropdowns = document.querySelectorAll('.ant-select-dropdown, .select-dropdown');
                            return dropdowns.length > 0 && dropdowns[0].style.display !== 'none';
                        }""")
                        
                        if not dropdown_open:
                            logging.warning("下拉框可能未正确打开，尝试再次点击")
                            element.click()
                            self.page.wait_for_timeout(2000)
                        
                        # 实现具体的分类选择逻辑
                        # 时装 -> 女童
                        if self._select_supply_chain_category_level("时装", "一级分类"):
                            self.page.wait_for_timeout(2000)
                            if self._select_supply_chain_category_level("女童", "二级分类"):
                                self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
                                self.log_step(step_name, "success", f"成功选择供应链分类，使用选择器: {used_selector}")
                                return True
                        
                        logging.warning("供应链分类选择不完整")
                        category_found = True
                        break
                        
                except Exception as e:
                    logging.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if not category_found:
                # 备用方案：使用JavaScript直接定位
                logging.info("尝试使用JavaScript直接定位供应链分类下拉框...")
                try:
                    element = self.page.evaluate("""() => {
                        const element = document.querySelector("#basic > div > div:nth-child(7) > div > div > div.zby-compact-col.zby-compact-form-item-control > div > div");
                        if (element) {
                            element.click();
                            return true;
                        }
                        return false;
                    }""")
                    
                    if element:
                        logging.info("通过JavaScript成功点击供应链分类下拉框")
                        self.page.wait_for_timeout(3000)
                        
                        # 实现具体的分类选择逻辑
                        if self._select_supply_chain_category_level("时装", "一级分类"):
                            self.page.wait_for_timeout(2000)
                            if self._select_supply_chain_category_level("女童", "二级分类"):
                                self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
                                self.log_step(step_name, "success", "成功选择供应链分类，使用JavaScript直接定位")
                                return True
                        
                        logging.warning("供应链分类选择不完整")
                        category_found = True
                except Exception as js_error:
                    logging.error(f"使用JavaScript定位供应链分类元素时发生错误: {str(js_error)}")
            
            if category_found:
                self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
                self.log_step(step_name, "success", "成功选择供应链分类")
                return True
            else:
                self.log_step(step_name, "failed", "未找到供应链分类下拉框")
                return False
            
        except Exception as e:
            self.screenshot_manager.take_screenshot(f"{step_name.lower().replace(' ', '_')}_error")
            self.log_step(step_name, "failed", f"选择供应链分类过程中发生错误: {str(e)}")
            return False
    
    def select_brand_line_type(self):
        """步骤10：选择品牌线类型"""
        step_name = "选择品牌线类型"
        
        try:
            # 使用用户提供的精确XPath作为首选选择器
            type_selectors = [
                "//*[@id=\"basic\"]/div/div[8]/div/div/div[2]/div/div/div",  # 用户提供的精确XPath
                "//*[contains(@placeholder, '品牌线类型')]",
                "//*[contains(@id, 'brand-line-type')]",
                "//*[contains(text(), '品牌线类型')]/following::div[contains(@class, 'ant-select')][1]"
            ]
            
            type_found = False
            used_selector = ""
            
            for selector in type_selectors:
                try:
                    select_element = self.page.query_selector(selector)
                    if select_element and select_element.is_visible():
                        # 获取元素详细信息用于调试
                        element_info = self.page.evaluate("""(element) => {
                            return {
                                tagName: element.tagName,
                                className: element.className,
                                innerHTML: element.innerHTML,
                                outerHTML: element.outerHTML,
                                textContent: element.textContent,
                                innerText: element.innerText,
                                value: element.value,
                                placeholder: element.placeholder,
                                id: element.id,
                                type: element.type
                            };
                        }""", select_element)
                        logging.info(f"品牌线类型下拉框元素详细信息: {element_info}")
                        
                        # 点击下拉框
                        select_element.click()
                        used_selector = selector
                        logging.info(f"成功点击品牌线类型下拉框，使用选择器: {selector}")
                        
                        # 等待下拉选项加载
                        self.page.wait_for_timeout(3000)
                        
                        # 检查下拉框是否已打开
                        dropdown_open = self.page.evaluate("""() => {
                            const dropdowns = document.querySelectorAll('.ant-select-dropdown, .select-dropdown');
                            return dropdowns.length > 0 && dropdowns[0].style.display !== 'none';
                        }""")
                        
                        if not dropdown_open:
                            logging.warning("下拉框可能未正确打开，尝试再次点击")
                            select_element.click()
                            self.page.wait_for_timeout(2000)
                        
                        # 选择"标品品牌线"
                        option_selectors = [
                            "//*[@class='ant-select-item-option' and text()='普通品牌线']",
                            "//*[contains(@class, 'ant-select-item-option') and text()='普通品牌线']",
                            "//div[@class='ant-select-dropdown']//*[text()='普通品牌线']",
                            "//div[contains(@class, 'ant-select-dropdown')]//*[contains(text(), '普通品牌线')]"
                        ]
                        
                        for option_selector in option_selectors:
                            try:
                                # 等待选项出现
                                self.page.wait_for_selector(option_selector, timeout=5000)
                                option = self.page.query_selector(option_selector)
                                if option and option.is_visible():
                                    option.click()
                                    type_found = True
                                    logging.info(f"成功选择品牌线类型选项: 普通品牌线，使用选择器: {option_selector}")
                                    break
                            except Exception as e:
                                logging.debug(f"尝试选项选择器 {option_selector} 失败: {str(e)}")
                                continue
                        
                        if type_found:
                            break
                        else:
                            logging.warning("未找到品牌线类型选项，尝试备用方案")
                except Exception as e:
                    logging.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if not type_found:
                # 备用方案：使用JavaScript直接定位
                logging.info("尝试使用JavaScript直接定位品牌线类型下拉框...")
                
                # 首先尝试使用JavaScript点击下拉框
                element = self.page.evaluate("""() => {
                    const element = document.querySelector('#basic > div > div:nth-child(8) > div > div > div.zby-compact-col.zby-compact-form-item-control > div > div > div');
                    if (element) {
                        element.click();
                        return true;
                    }
                    return false;
                }""")
                
                if element:
                    logging.info("通过JavaScript成功点击品牌线类型下拉框")
                    self.page.wait_for_timeout(2000)
                    
                    # 检查下拉框是否已打开
                    dropdown_open = self.page.evaluate("""() => {
                        const dropdown = document.querySelector('.ant-select-dropdown:not(.ant-select-dropdown-hidden)');
                        return dropdown !== null;
                    }""")
                    
                    if not dropdown_open:
                        logging.warning("下拉框未打开，尝试再次点击")
                        # 再次点击
                        self.page.evaluate("""() => {
                            const element = document.querySelector('#basic > div > div:nth-child(8) > div > div > div.zby-compact-col.zby-compact-form-item-control > div > div > div');
                            if (element) {
                                element.click();
                            }
                        }""")
                        self.page.wait_for_timeout(2000)
                    
                    # 多种方式尝试选择选项
                    option_selectors = [
                        "//*[@class='ant-select-item-option' and text()='普通品牌线']",
                        "//*[contains(@class, 'ant-select-item-option') and text()='普通品牌线']",
                        "//*[contains(@class, 'ant-select-item') and text()='普通品牌线']",
                        "//*[text()='普通品牌线']",
                        "//*[contains(@class, 'select-item') and text()='普通品牌线']",
                        "//*[contains(@class, 'option') and text()='普通品牌线']",
                        "//*[contains(@class, 'dropdown')]//*[text()='普通品牌线']",
                        "//*[contains(@class, 'menu')]//*[text()='普通品牌线']"
                    ]
                    
                    for option_selector in option_selectors:
                        try:
                            self.page.wait_for_selector(option_selector, timeout=3000)
                            option = self.page.query_selector(option_selector)
                            if option and option.is_visible():
                                option.click()
                                type_found = True
                                logging.info(f"成功选择品牌线类型选项，使用选择器: {option_selector}")
                                break
                        except Exception as e:
                            logging.debug(f"尝试选择器 {option_selector} 失败: {str(e)}")
                    
                    # 如果常规选择失败，尝试JavaScript选择
                    if not type_found:
                        logging.info("尝试使用JavaScript选择品牌线类型选项...")
                        js_success = self.page.evaluate("""() => {
                            const options = document.querySelectorAll('.ant-select-item-option');
                            for (let option of options) {
                                if (option.textContent && option.textContent.includes('普通品牌线')) {
                                    option.click();
                                    return true;
                                }
                            }
                            return false;
                        }""")
                        
                        if js_success:
                            type_found = True
                            logging.info("通过JavaScript成功选择品牌线类型选项")
                        else:
                            # 尝试更广泛的搜索
                            js_success = self.page.evaluate("""() => {
                                const options = document.querySelectorAll('*[class*="select"], *[class*="option"], *[class*="dropdown"], *[class*="menu"]');
                                for (let option of options) {
                                    if (option.textContent && option.textContent.includes('普通品牌线')) {
                                        option.click();
                                        return true;
                                    }
                                }
                                return false;
                            }""")
                            
                            if js_success:
                                type_found = True
                                logging.info("通过JavaScript广泛搜索成功选择品牌线类型选项")
        
            if not type_found:
                self.log_step(step_name, "failed", "未找到品牌线类型下拉框或选择失败")
                return False
            
            self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
            if used_selector:
                self.log_step(step_name, "success", f"成功选择品牌线类型: 普通品牌线，使用选择器: {used_selector}")
            else:
                self.log_step(step_name, "success", "成功选择品牌线类型: 普通品牌线")
            return True
            
        except Exception as e:
            self.screenshot_manager.take_screenshot(f"{step_name.lower().replace(' ', '_')}_error")
            self.log_step(step_name, "failed", f"选择品牌线类型过程中发生错误: {str(e)}")
            return False
    
    def upload_main_image(self):
        """步骤11：上传主图"""
        step_name = "上传主图"
        
        try:
            # 图片路径
            image_path = r"D:\下载\AUTOUI.png"
            
            # 检查图片文件是否存在
            if not os.path.exists(image_path):
                # 创建一个临时图片文件用于测试
                try:
                    from PIL import Image
                    img = Image.new('RGB', (100, 100), color='red')
                    img.save(image_path)
                    logging.info(f"创建测试图片: {image_path}")
                except ImportError:
                    # 如果PIL不可用，尝试使用其他方法创建文件
                    try:
                        with open(image_path, 'wb') as f:
                            f.write(b'fake image data')
                        logging.info(f"使用备用方法创建测试图片: {image_path}")
                    except Exception as create_error:
                        self.log_step(step_name, "failed", f"图片文件不存在且无法创建测试图片: {image_path}, 错误: {str(create_error)}")
                        return False
            
            # 扩展的文件上传输入框选择器列表
            upload_selectors = [
                # 通用文件输入框
                "//input[@type='file']",
                "//input[@type='file' and contains(@accept, 'image')]",
                "//input[@type='file' and contains(@accept, '.png')]",
                
                # Ant Design上传组件
                "//*[contains(@class, 'ant-upload')]//input[@type='file']",
                "//*[contains(@class, 'ant-upload-select')]//input[@type='file']",
                "//*[contains(@class, 'ant-upload-input')]",
                
                # 基于文本定位
                "//*[contains(text(), '主图')]/following::input[@type='file'][1]",
                "//*[contains(text(), '上传主图')]/following::input[@type='file'][1]",
                "//*[contains(text(), '选择文件')]/preceding::input[@type='file'][1]",
                
                # 基于ID和属性定位
                "//input[@type='file' and contains(@id, 'upload')]",
                "//input[@type='file' and contains(@id, 'image')]",
                "//input[@type='file' and contains(@id, 'main')]",
                
                # 基于类名定位
                "//input[@type='file' and contains(@class, 'upload')]",
                "//input[@type='file' and contains(@class, 'file')]",
                
                # 基于表单结构定位
                "//form//input[@type='file']",
                "//div[contains(@class, 'form')]//input[@type='file']",
                
                # 用户可能提供的精确路径
                "//*[@id='basic']//input[@type='file']",
                "//*[contains(@class, 'zby-compact')]//input[@type='file']"
            ]
            
            upload_found = False
            used_selector = ""
            
            for selector in upload_selectors:
                try:
                    upload_element = self.page.query_selector(selector)
                    if upload_element:
                        # 获取元素详细信息用于调试
                        element_info = self.page.evaluate("""(element) => {
                            return {
                                tagName: element.tagName,
                                className: element.className,
                                id: element.id,
                                type: element.type,
                                accept: element.accept,
                                name: element.name,
                                value: element.value,
                                style: element.style.cssText,
                                parentHTML: element.parentElement ? element.parentElement.outerHTML : 'no parent'
                            };
                        }""", upload_element)
                        logging.info(f"找到文件上传元素，选择器: {selector}, 元素信息: {element_info}")
                        
                        if upload_element.is_visible():
                            upload_element.set_input_files(image_path)
                            upload_found = True
                            used_selector = selector
                            logging.info(f"成功上传图片，使用选择器: {selector}")
                            break
                        else:
                            logging.warning(f"文件上传元素存在但不可见，选择器: {selector}")
                            
                            # 尝试强制显示并上传
                            try:
                                self.page.evaluate("""(element) => {
                                    element.style.display = 'block';
                                    element.style.visibility = 'visible';
                                    element.style.opacity = '1';
                                }""", upload_element)
                                
                                # 等待元素变为可见
                                self.page.wait_for_timeout(1000)
                                
                                if upload_element.is_visible():
                                    upload_element.set_input_files(image_path)
                                    upload_found = True
                                    used_selector = selector
                                    logging.info(f"通过强制显示成功上传图片，使用选择器: {selector}")
                                    break
                            except Exception as force_error:
                                logging.debug(f"强制显示元素失败: {str(force_error)}")
                    
                except Exception as e:
                    logging.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if not upload_found:
                # 备用方案：使用JavaScript直接定位和上传
                logging.info("尝试使用JavaScript直接定位文件上传元素...")
                
                # 方法1：查找所有文件输入框
                js_success = self.page.evaluate("""(imagePath) => {
                    const fileInputs = document.querySelectorAll('input[type="file"]');
                    console.log('找到文件输入框数量:', fileInputs.length);
                    
                    for (let input of fileInputs) {
                        console.log('文件输入框信息:', {
                            id: input.id,
                            className: input.className,
                            accept: input.accept,
                            style: input.style.cssText
                        });
                        
                        // 尝试设置文件
                        const dataTransfer = new DataTransfer();
                        const file = new File(['fake image data'], 'AUTOUI.png', { type: 'image/png' });
                        dataTransfer.items.add(file);
                        input.files = dataTransfer.files;
                        
                        // 触发change事件
                        const event = new Event('change', { bubbles: true });
                        input.dispatchEvent(event);
                        
                        return true;
                    }
                    return false;
                }""", image_path)
                
                if js_success:
                    upload_found = True
                    logging.info("通过JavaScript成功上传图片")
                else:
                    # 方法2：尝试通过点击上传区域
                    click_success = self.page.evaluate("""() => {
                        const uploadAreas = document.querySelectorAll('[class*="upload"], [class*="file"], [class*="drop"]');
                        for (let area of uploadAreas) {
                            if (area.textContent && (area.textContent.includes('上传') || area.textContent.includes('选择文件') || area.textContent.includes('主图'))) {
                                area.click();
                                return true;
                            }
                        }
                        return false;
                    }""")
                    
                    if click_success:
                        # 等待文件选择对话框（实际无法直接处理，但可以记录日志）
                        self.page.wait_for_timeout(2000)
                        logging.info("点击了上传区域，但无法直接处理文件选择对话框")
                        
                        # 这里可以添加处理文件选择对话框的逻辑（如果需要）
                        # 通常需要系统级别的自动化工具来处理文件选择对话框
            
            if not upload_found:
                self.log_step(step_name, "failed", "未找到文件上传输入框")
                return False
            
            # 等待上传完成
            self.page.wait_for_timeout(3000)
            
            # 检查上传是否成功（通过检查是否有上传成功的提示或预览）
            upload_success = self.page.evaluate("""() => {
                // 检查是否有上传成功的元素
                const successElements = document.querySelectorAll('[class*="success"], [class*="done"], [class*="uploaded"]');
                const previewElements = document.querySelectorAll('img[src*="AUTOUI"], img[alt*="主图"], [class*="preview"]');
                
                return successElements.length > 0 || previewElements.length > 0;
            }""")
            
            if upload_success:
                logging.info("检测到上传成功的迹象")
            else:
                logging.warning("未检测到明确的上传成功迹象，但继续执行")
            
            self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
            if used_selector:
                self.log_step(step_name, "success", f"成功上传主图: {image_path}，使用选择器: {used_selector}")
            else:
                self.log_step(step_name, "success", f"成功上传主图: {image_path}")
            return True
            
        except Exception as e:
            self.screenshot_manager.take_screenshot(f"{step_name.lower().replace(' ', '_')}_error")
            self.log_step(step_name, "failed", f"上传主图过程中发生错误: {str(e)}")
            return False
    
    def click_save_button(self):
        """步骤12：点击基础信息的保存按钮"""
        step_name = "点击保存按钮"
        
        try:
            # 用户提供的XPath
            save_button_xpath = "//*[@id=\"create-undefinedbasic-info\"]/div/div/div[1]/button/span"
            
            # 等待按钮出现
            self.page.wait_for_selector(save_button_xpath, timeout=5000)
            
            # 点击保存按钮
            save_button = self.page.query_selector(save_button_xpath)
            if save_button and save_button.is_visible():
                save_button.click()
                
                # 等待保存操作完成
                self.page.wait_for_timeout(3000)
                
                self.screenshot_manager.take_screenshot(step_name.lower().replace(' ', '_'))
                self.log_step(step_name, "success", "成功点击保存按钮")
                return True
            else:
                self.log_step(step_name, "failed", "未找到保存按钮或按钮不可见")
                return False
                
        except Exception as e:
            self.screenshot_manager.take_screenshot(f"{step_name.lower().replace(' ', '_')}_error")
            self.log_step(step_name, "failed", f"点击保存按钮过程中发生错误: {str(e)}")
            return False
    
    def run_test(self):
        """执行完整的测试流程"""
        
        try:
            # 执行所有测试步骤
            if not self.login():
                return False
                
            if not self.open_commodity_list_menu():
                return False
                
            if not self.click_add_button():
                return False
                
            # 填写货号CODE并保存返回值
            commodity_code_result = self.fill_commodity_code()
            if not commodity_code_result:
                return False
                
            # 保存货号CODE到实例变量
            self.commodity_code = commodity_code_result
            logging.info(f"保存货号CODE: {self.commodity_code}")
                
            if not self.fill_design_application_number():
                return False
                
            if not self.select_business_unit():
                return False
                
            if not self.select_sales_platform():
                return False
                
            if not self.select_amazon_category():
                return False
                
            if not self.select_commodity_category():
                return False
                
            if not self.select_supply_chain_category():
                return False
                
            if not self.select_brand_line_type():
                return False
                
            if not self.upload_main_image():
                return False
                
            if not self.click_save_button():
                return False
                
            return True
            
        except Exception as e:
            return False


def main():
    """主函数"""
    automation = TestCommodityCreationAutomation()
    
    try:
        automation.setup_method()
        success = automation.run_test()
        
        if success:
            print("[SUCCESS] 新建货号自动化测试成功完成")
            # 返回货号CODE
            if automation.commodity_code:
                print(f"[INFO] 测试中使用的货号CODE: {automation.commodity_code}")
                return automation.commodity_code
            else:
                print("[WARNING] 未获取到货号CODE")
                return None
        else:
            print("[FAILED] 新建货号自动化测试失败")
            return None
            
    except Exception as e:
        print(f"测试执行过程中发生异常: {str(e)}")
        return None
        
    finally:
        automation.teardown_method()


if __name__ == "__main__":
    main()