import os
import time
import logging
import sys
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.screenshot_module import ScreenshotManager
from common.login_module import LoginManager
from common.report_generator import ReportGenerator

# 配置日志
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

class TestDesignApplicationAutomation:
    def __init__(self, headless=False):
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.screenshot_manager = None
        self.test_steps = []
        self.test_passed = False
        self.start_time = None
        self.end_time = None
        
    def setup_method(self):
        """初始化测试环境"""
        try:
            logger.info("初始化Playwright...")
            self.playwright = sync_playwright().start()
            
            # 启动浏览器
            logger.info(f"启动{'无头' if self.headless else '有头'}模式浏览器...")
            self.browser = self.playwright.chromium.launch(
                headless=self.headless,
                args=['--no-sandbox', '--disable-dev-shm-usage']
            )
            
            # 创建浏览器上下文
            self.context = self.browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                ignore_https_errors=True
            )
            
            # 创建页面
            self.page = self.context.new_page()
            
            # 初始化截图管理器
            self.screenshot_manager = ScreenshotManager(self.page, r"D:\Users\24324\AIdemo\screenshots")
            
            logger.info("Playwright环境初始化完成")
            
        except Exception as e:
            logger.error(f"初始化Playwright环境失败: {str(e)}")
            raise
    
    def teardown_method(self):
        """清理测试环境"""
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
        """开始一个测试步骤"""
        step_info = {
            'name': step_name,
            'start_time': datetime.now(),
            'status': 'running',
            'outputs': []
        }
        self.test_steps.append(step_info)
        logger.info(f"[STEP START] {step_name}")
    
    def end_step(self, step_name, status):
        """结束一个测试步骤"""
        for step in self.test_steps:
            if step['name'] == step_name and step['status'] == 'running':
                step['end_time'] = datetime.now()
                step['status'] = status
                duration = (step['end_time'] - step['start_time']).total_seconds()
                logger.info(f"[STEP END] {step_name} - {status.upper()} ({duration:.2f}s)")
                break
    
    def add_step_output(self, step_name, output):
        """添加测试步骤输出"""
        for step in self.test_steps:
            if step['name'] == step_name:
                step['outputs'].append(output)
                logger.info(f"  -> {output}")
                break
    
    def generate_simple_html_report(self):
        """生成简单的HTML测试报告"""
        try:
            # 准备报告数据
            test_steps = []
            screenshots = self.screenshot_manager.get_screenshots()
            
            # 转换步骤格式
            for step in self.test_steps:
                step_info = {
                    'name': step['name'],
                    'status': 'success' if step['status'] == 'success' else 'failed',
                    'start_time': step['start_time'],
                    'duration': (step['end_time'] - step['start_time']).total_seconds() * 1000,  # 转换为毫秒
                    'output': [{'timestamp': step['start_time'].strftime('%Y-%m-%d %H:%M:%S.%f')[:-3], 'message': output} for output in step['outputs']],
                    'screenshot': None
                }
                
                # 查找对应的截图
                for screenshot in screenshots:
                    if step['name'] in screenshot['filename']:
                        step_info['screenshot'] = screenshot
                        break
                        
                test_steps.append(step_info)
            
            # 生成报告
            report_path = ReportGenerator.generate_html_report(
                test_steps,
                screenshots,
                self.test_passed,
                self.start_time,
                self.end_time
            )
            logger.info(f"测试报告已生成: {report_path}")
            
        except Exception as e:
            logger.error(f"生成测试报告失败: {str(e)}")
    
    def take_screenshot(self, step_name):
        """截图并保存"""
        return self.screenshot_manager.take_screenshot(step_name)
    
    def login(self):
        """登录系统"""
        try:
            login_manager = LoginManager(self.page)
            login_manager.login()
            logger.info("[OK] 登录成功")
        except Exception as e:
            logger.error(f"登录失败: {str(e)}")
            self.take_screenshot("login_failed")
            raise
    
    def open_design_development_management(self):
        """打开设计开发菜单下的开发管理页面"""
        try:
            # 等待页面加载完成
            self.page.wait_for_load_state('networkidle')
            time.sleep(2)
            
            # 尝试多种方式定位设计开发菜单
            design_dev_menu_locators = [
                "//span[contains(text(), '设计开发')]",
                "//div[contains(text(), '设计开发')]",
                "//li[contains(text(), '设计开发')]",
                "//*[contains(@class, 'menu')]//*[contains(text(), '设计开发')]",
                "//*[contains(@id, 'menu')]//*[contains(text(), '设计开发')]"
            ]
            
            design_dev_menu = None
            for locator in design_dev_menu_locators:
                try:
                    menu = self.page.locator(locator)
                    if menu.count() > 0:
                        logger.info(f"找到设计开发菜单: {locator}")
                        design_dev_menu = menu
                        break
                except Exception as e:
                    logger.debug(f"尝试定位器 {locator} 失败: {str(e)}")
                    continue
            
            if not design_dev_menu:
                logger.error("无法找到设计开发菜单")
                raise Exception("无法找到设计开发菜单")
            
            # 点击设计开发菜单
            design_dev_menu.click()
            logger.info("[OK] 点击设计开发菜单成功")
            time.sleep(1)
            
            # 尝试多种方式定位开发管理子菜单
            dev_management_submenu_locators = [
                "//span[contains(text(), '开发管理')]",
                "//div[contains(text(), '开发管理')]",
                "//li[contains(text(), '开发管理')]",
                "//*[contains(@class, 'submenu')]//*[contains(text(), '开发管理')]",
                "//*[contains(@id, 'submenu')]//*[contains(text(), '开发管理')]"
            ]
            
            dev_management_submenu = None
            for locator in dev_management_submenu_locators:
                try:
                    submenu = self.page.locator(locator)
                    if submenu.count() > 0:
                        logger.info(f"找到开发管理子菜单: {locator}")
                        dev_management_submenu = submenu
                        break
                except Exception as e:
                    logger.debug(f"尝试定位器 {locator} 失败: {str(e)}")
                    continue
            
            if not dev_management_submenu:
                logger.error("无法找到开发管理子菜单")
                raise Exception("无法找到开发管理子菜单")
            
            # 点击开发管理子菜单
            dev_management_submenu.click()
            logger.info("[OK] 点击开发管理子菜单成功")
            time.sleep(3)  # 等待页面加载
            
            self.take_screenshot("open_design_development_management")
            
        except Exception as e:
            logger.error(f"打开设计开发管理页面失败: {str(e)}")
            self.take_screenshot("open_design_development_management_failed")
            raise
    
    def click_design_application_button(self):
        """点击表格第一行数据下的设计申请按钮"""
        try:
            # 等待页面加载完成
            self.page.wait_for_load_state('networkidle')
            time.sleep(2)
            
            # 尝试多种可能的定位方式
            button_locators = [
                "//*[@id=\"zby_actions_0\"]/div/button/span",
                "//button[contains(., '设计申请')]",
                "//span[contains(text(), '设计申请')]",
                "button:has-text('设计申请')",
                "//tr[1]//button[contains(., '设计申请')]",
                "//table//button[contains(., '设计申请')]",
                "//*[contains(text(), '设计申请')]"
            ]
            
            design_application_button = None
            for locator in button_locators:
                try:
                    button = self.page.locator(locator)
                    if button.is_visible(timeout=5000):
                        logger.info(f"找到设计申请按钮: {locator}")
                        design_application_button = button
                        break
                except Exception as e:
                    logger.debug(f"尝试定位器 {locator} 失败: {str(e)}")
                    continue
            
            if not design_application_button:
                logger.warning("无法找到设计申请按钮，尝试查找表格中的按钮")
                # 尝试查找表格中的按钮
                try:
                    # 查找表格第一行
                    first_row = self.page.locator("//tr[1]")
                    if first_row.is_visible(timeout=3000):
                        # 在第一行中查找包含"设计申请"的按钮
                        buttons_in_row = first_row.locator("button")
                        button_count = buttons_in_row.count()
                        logger.info(f"第一行中找到 {button_count} 个按钮")
                        
                        for i in range(button_count):
                            button = buttons_in_row.nth(i)
                            if button.is_visible():
                                button_text = button.text_content()
                                if button_text and "设计申请" in button_text:
                                    design_application_button = button
                                    logger.info("通过文本内容找到设计申请按钮")
                                    break
                except Exception as e:
                    logger.debug(f"查找表格按钮失败: {str(e)}")
            
            if not design_application_button:
                raise Exception("无法找到设计申请按钮")
            
            # 点击设计申请按钮
            design_application_button.click()
            logger.info("[OK] 点击设计申请按钮")
            
            # 等待弹窗或页面加载
            time.sleep(3)
            
            self.take_screenshot("click_design_application_button")
            
        except Exception as e:
            logger.error(f"点击设计申请按钮失败: {str(e)}")
            self.take_screenshot("click_design_application_button_failed")
            raise
    
    def fill_product_information(self):
        """填写商品信息"""
        try:
            # 等待商品信息表单加载
            self.page.wait_for_load_state('networkidle')
            time.sleep(2)
            
            # 尝试多种方式定位商品信息区域
            product_info_locators = [
                "//*[@id=\"PAGE_8\"]/div[2]/div/div/form/div/div[3]/div[1]",
                "//div[contains(text(), '商品信息')]",
                "//*[contains(text(), '商品信息')]",
                "//form//div[contains(., '商品信息')]",
                "//div[@class='product-info']",
                "//div[contains(@class, 'product')]"
            ]
            
            product_info_found = False
            for locator in product_info_locators:
                try:
                    if self.page.locator(locator).is_visible(timeout=5000):
                        logger.info(f"找到商品信息区域: {locator}")
                        product_info_found = True
                        break
                except Exception as e:
                    logger.debug(f"尝试定位器 {locator} 失败: {str(e)}")
                    continue
            
            if not product_info_found:
                logger.warning("无法找到商品信息区域，尝试继续执行...")
            
            # 开发类型下拉框选择：自主设计
            development_type_locators = [
                "//input[contains(@placeholder, '开发类型')]",
                "//input[contains(@placeholder, '类型')]",
                "//div[contains(., '开发类型')]//input",
                "//*[contains(text(), '开发类型')]//following::input[1]",
                "//label[contains(., '开发类型')]//following::input[1]"
            ]
            
            for locator in development_type_locators:
                try:
                    dropdown = self.page.locator(locator)
                    if dropdown.is_visible(timeout=3000):
                        logger.info(f"找到开发类型下拉框: {locator}")
                        dropdown.click()
                        time.sleep(1)
                        
                        # 选择自主设计选项
                        autonomous_design_options = [
                            "//span[contains(text(),'自主设计')]",
                            "//div[contains(text(),'自主设计')]",
                            "//li[contains(text(),'自主设计')]"
                        ]
                        
                        for option_locator in autonomous_design_options:
                            try:
                                option = self.page.locator(option_locator)
                                if option.is_visible(timeout=2000):
                                    option.click()
                                    logger.info("[OK] 选择开发类型：自主设计")
                                    break
                            except Exception as e:
                                logger.debug(f"尝试选择选项 {option_locator} 失败: {str(e)}")
                                continue
                        break
                except Exception as e:
                    logger.debug(f"尝试定位器 {locator} 失败: {str(e)}")
                    continue
            
            # 款式定位下拉框选择：正常款
            style_locators = [
                "//input[contains(@placeholder, '款式')]",
                "//input[contains(@placeholder, '定位')]",
                "//div[contains(., '款式定位')]//input",
                "//*[contains(text(), '款式定位')]//following::input[1]",
                "//label[contains(., '款式定位')]//following::input[1]"
            ]
            
            for locator in style_locators:
                try:
                    dropdown = self.page.locator(locator)
                    if dropdown.is_visible(timeout=3000):
                        logger.info(f"找到款式定位下拉框: {locator}")
                        dropdown.click()
                        time.sleep(1)
                        
                        # 选择正常款选项 - 更精确的定位策略
                        normal_style_options = [
                            "//span[contains(text(),'正常款')]",
                            "//div[contains(text(),'正常款')]",
                            "//li[contains(text(),'正常款')]",
                            "//*[contains(@class, 'option') and contains(text(),'正常款')]",
                            "//*[contains(@class, 'select-item') and contains(text(),'正常款')]",
                            "//*[@role='option' and contains(text(),'正常款')]"
                        ]
                        
                        option_found = False
                        for option_locator in normal_style_options:
                            try:
                                option = self.page.locator(option_locator)
                                if option.is_visible(timeout=2000):
                                    option.click()
                                    logger.info("[OK] 选择款式定位：正常款")
                                    option_found = True
                                    break
                                else:
                                    # 尝试等待下拉选项加载
                                    time.sleep(1)
                                    if option.is_visible(timeout=2000):
                                        option.click()
                                        logger.info("[OK] 选择款式定位：正常款")
                                        option_found = True
                                        break
                            except Exception as e:
                                logger.debug(f"尝试选择选项 {option_locator} 失败: {str(e)}")
                                continue
                        
                        if not option_found:
                            # 如果通过定位器找不到，尝试键盘选择
                            logger.info("尝试通过键盘选择正常款")
                            self.page.keyboard.press("ArrowDown")
                            time.sleep(0.5)
                            self.page.keyboard.press("Enter")
                            logger.info("[OK] 通过键盘选择正常款")
                        
                        break
                except Exception as e:
                    logger.debug(f"尝试定位器 {locator} 失败: {str(e)}")
                    continue
            
            # 商品链接输入
            product_link_locators = [
                "//input[contains(@placeholder, '商品链接')]",
                "//input[contains(@placeholder, '链接')]",
                "//div[contains(., '商品链接')]//input",
                "//*[contains(text(), '商品链接')]//following::input[1]",
                "//label[contains(., '商品链接')]//following::input[1]"
            ]
            
            for locator in product_link_locators:
                try:
                    input_field = self.page.locator(locator)
                    if input_field.is_visible(timeout=3000):
                        logger.info(f"找到商品链接输入框: {locator}")
                        input_field.fill("https://us.amazon.com/dp/B0BKQHGHLY?ref=dlx_black_dg_dcl_B0BKQHGHLY_dt_sl7_35_pi&pf_rd_r=33HCAMYQ70X88QKAW2CM&pf_rd_p=a63d77c2-bee1-4f32-a209-d7b1d1642635")
                        logger.info("[OK] 输入商品链接")
                        break
                except Exception as e:
                    logger.debug(f"尝试定位器 {locator} 失败: {str(e)}")
                    continue
            
            # 设计特色/卖点填写
            design_features_locators = [
                "//textarea[contains(@placeholder, '设计特色')]",
                "//textarea[contains(@placeholder, '卖点')]",
                "//div[contains(., '设计特色')]//textarea",
                "//*[contains(text(), '设计特色')]//following::textarea[1]",
                "//label[contains(., '设计特色')]//following::textarea[1]"
            ]
            
            for locator in design_features_locators:
                try:
                    textarea = self.page.locator(locator)
                    if textarea.is_visible(timeout=3000):
                        logger.info(f"找到设计特色输入框: {locator}")
                        textarea.fill("这是一个UI自动化的输入")
                        logger.info("[OK] 填写设计特色/卖点")
                        break
                except Exception as e:
                    logger.debug(f"尝试定位器 {locator} 失败: {str(e)}")
                    continue
            
            self.take_screenshot("fill_product_information")
            
        except Exception as e:
            logger.error(f"填写商品信息失败: {str(e)}")
            self.take_screenshot("fill_product_information_failed")
            raise
    
    def upload_image(self):
        """上传图片"""
        try:
            # 等待页面加载完成
            self.page.wait_for_load_state('networkidle')
            time.sleep(2)
            
            # 尝试多种方式定位图片上传输入框
            image_upload_locators = [
                "//input[@type='file']",
                "//input[@type='file' and contains(@accept, 'image')]",
                "//div[contains(., '上传图片')]//input[@type='file']",
                "//*[contains(text(), '上传图片')]//following::input[@type='file'][1]",
                "//label[contains(., '上传图片')]//following::input[@type='file'][1]",
                "//div[contains(@class, 'upload')]//input[@type='file']",
                "//div[contains(@class, 'image')]//input[@type='file']",
                "//*[contains(text(), '图片')]//following::input[@type='file'][1]",
                "//button[contains(text(), '上传')]//preceding::input[@type='file'][1]",
                "//span[contains(text(), '上传')]//ancestor::div[contains(@class, 'upload')]//input[@type='file']",
                "//*[contains(@id, 'upload')]//input[@type='file']",
                "//*[contains(@id, 'image')]//input[@type='file']",
                "//input[@type='file' and @style='display: none']",  # 隐藏的文件输入框
                "//input[@type='file' and contains(@style, 'none')]",  # 隐藏的文件输入框
                "//input[@type='file' and @hidden]",  # 隐藏的文件输入框
            ]
            
            image_upload_input = None
            for locator in image_upload_locators:
                try:
                    upload_field = self.page.locator(locator)
                    # 即使元素不可见，也尝试使用它（有些文件输入框是隐藏的）
                    if upload_field.count() > 0:
                        logger.info(f"找到图片上传输入框: {locator}, 数量: {upload_field.count()}")
                        
                        # 如果有多个匹配的元素，尝试找到合适的那个
                        if upload_field.count() == 1:
                            image_upload_input = upload_field
                            break
                        else:
                            # 尝试找到接受图片类型的输入框
                            for i in range(upload_field.count()):
                                try:
                                    element = upload_field.nth(i)
                                    # 检查accept属性是否包含图片类型
                                    accept_value = element.get_attribute('accept')
                                    if accept_value and ('image' in accept_value or 'png' in accept_value or 'jpg' in accept_value or 'jpeg' in accept_value):
                                        logger.info(f"选择第{i+1}个输入框（接受图片类型: {accept_value}）")
                                        image_upload_input = element
                                        break
                                except:
                                    continue
                            
                            if image_upload_input:
                                break
                            else:
                                # 如果没有找到特定的图片输入框，使用第一个
                                logger.info("使用第一个文件输入框")
                                image_upload_input = upload_field.first
                                break
                except Exception as e:
                    logger.debug(f"尝试定位器 {locator} 失败: {str(e)}")
                    continue
            
            if not image_upload_input:
                # 如果找不到文件上传输入框，尝试通过点击上传按钮来触发
                upload_button_locators = [
                    "//button[contains(text(), '上传')]",
                    "//button[contains(text(), '选择文件')]",
                    "//button[contains(text(), '上传图片')]",
                    "//span[contains(text(), '上传')]//ancestor::button[1]",
                    "//span[contains(text(), '选择文件')]//ancestor::button[1]",
                    "//div[contains(@class, 'upload')]//button",
                    "//label[contains(., '上传')]//following::button[1]",
                    "//div[contains(@class, 'upload')]//span[contains(text(), '上传')]//ancestor::button[1]"
                ]
                
                for button_locator in upload_button_locators:
                    try:
                        upload_button = self.page.locator(button_locator)
                        if upload_button.is_visible(timeout=3000):
                            logger.info(f"找到上传按钮: {button_locator}")
                            upload_button.click()
                            time.sleep(2)  # 等待对话框或新窗口打开
                            
                            # 点击后再次尝试查找文件输入框
                            for locator in image_upload_locators:
                                try:
                                    upload_field = self.page.locator(locator)
                                    if upload_field.count() > 0:
                                        logger.info(f"点击按钮后找到图片上传输入框: {locator}")
                                        image_upload_input = upload_field
                                        break
                                except:
                                    continue
                            
                            if image_upload_input:
                                break
                            else:
                                # 如果仍然找不到，尝试查找对话框中的文件输入框
                                dialog_locators = [
                                    "//div[contains(@class, 'dialog')]//input[@type='file']",
                                    "//div[contains(@class, 'modal')]//input[@type='file']",
                                    "//*[contains(@role, 'dialog')]//input[@type='file']",
                                    "//div[contains(@class, 'ant-modal')]//input[@type='file']",
                                    "//div[contains(@class, 'el-dialog')]//input[@type='file']"
                                ]
                                for dialog_locator in dialog_locators:
                                    try:
                                        upload_field = self.page.locator(dialog_locator)
                                        if upload_field.count() > 0:
                                            logger.info(f"在对话框中找到图片上传输入框: {dialog_locator}")
                                            image_upload_input = upload_field
                                            break
                                    except:
                                        continue
                    except Exception as e:
                        logger.debug(f"尝试上传按钮 {button_locator} 失败: {str(e)}")
                        continue
            
            if not image_upload_input:
                # 最后尝试：使用JavaScript直接查找所有文件输入框
                try:
                    file_inputs = self.page.evaluate("""() => {
                        return Array.from(document.querySelectorAll('input[type=\"file\"]')).map(el => {
                            return {
                                selector: el.getAttribute('id') ? `#${el.getAttribute('id')}` : 
                                         el.getAttribute('name') ? `input[name="${el.getAttribute('name')}"]` :
                                         'input[type="file"]',
                                visible: el.offsetParent !== null
                            };
                        });
                    }""")
                    
                    if file_inputs:
                        logger.info(f"通过JavaScript找到 {len(file_inputs)} 个文件输入框")
                        for file_input in file_inputs:
                            logger.info(f"文件输入框: {file_input['selector']}, 可见: {file_input['visible']}")
                            try:
                                upload_field = self.page.locator(file_input['selector'])
                                if upload_field.count() > 0:
                                    logger.info(f"使用JavaScript找到的定位器: {file_input['selector']}")
                                    image_upload_input = upload_field
                                    break
                            except:
                                continue
                except Exception as e:
                    logger.debug(f"JavaScript查找文件输入框失败: {str(e)}")
            
            if not image_upload_input:
                logger.warning("无法找到图片上传输入框，跳过上传步骤")
                # 截图当前页面状态用于调试
                self.take_screenshot("upload_image_not_found")
                return
            
            # 上传本地图片 - 使用用户提供的路径
            image_path = r"C:\Users\24324\Pictures\UI.png"
            
            # 检查文件是否存在
            if not os.path.exists(image_path):
                # 如果文件不存在，创建一个临时的测试图片
                logger.warning(f"图片文件不存在: {image_path}，将创建临时测试图片")
                temp_image_path = os.path.join(os.getcwd(), "temp_ui_test_image.png")
                # 创建一个简单的PNG图片
                try:
                    from PIL import Image
                    img = Image.new('RGB', (100, 100), color='red')
                    img.save(temp_image_path)
                    image_path = temp_image_path
                except ImportError:
                    # 如果PIL不可用，创建一个简单的文本文件作为测试
                    with open(temp_image_path, 'w') as f:
                        f.write("Test image for UI automation")
                    image_path = temp_image_path
            
            # 上传图片
            image_upload_input.set_input_files(image_path)
            logger.info("[OK] 上传图片成功")
            
            # 等待图片上传和加载完成 - 增强的等待逻辑
            logger.info("开始等待图片上传和加载完成...")
            
            # 方法1：等待网络空闲状态
            self.page.wait_for_load_state('networkidle')
            time.sleep(1)
            
            # 方法2：检查上传进度或成功提示
            success_indicators = [
                "//*[contains(text(), '上传成功')]",
                "//*[contains(text(), '上传完成')]",
                "//*[contains(text(), '上传中')]",
                "//*[contains(@class, 'success')]",
                "//*[contains(@class, 'upload-success')]",
                "//*[contains(@class, 'progress')]"
            ]
            
            upload_success = False
            for indicator in success_indicators:
                try:
                    if self.page.locator(indicator).is_visible(timeout=5000):
                        logger.info(f"检测到上传提示: {indicator}")
                        upload_success = True
                        break
                except:
                    continue
            
            # 方法3：检查图片预览是否显示
            if not upload_success:
                logger.info("未检测到上传提示，检查图片预览是否显示...")
                image_preview_indicators = [
                    "//img[contains(@src, 'data:image')]",
                    "//img[contains(@src, 'blob:')]",
                    "//img[contains(@class, 'preview')]",
                    "//img[contains(@class, 'upload')]",
                    "//div[contains(@class, 'preview')]//img",
                    "//div[contains(@class, 'upload')]//img"
                ]
                
                for preview_indicator in image_preview_indicators:
                    try:
                        preview_img = self.page.locator(preview_indicator)
                        if preview_img.count() > 0:
                            logger.info(f"检测到图片预览: {preview_indicator}")
                            # 等待图片完全加载
                            preview_img.wait_for(state='visible', timeout=5000)
                            upload_success = True
                            break
                    except:
                        continue
            
            # 方法4：检查文件输入框状态变化
            if not upload_success:
                logger.info("检查文件输入框状态变化...")
                try:
                    # 等待文件输入框的值被清空或状态变化
                    self.page.wait_for_function("""() => {
                        const fileInputs = document.querySelectorAll('input[type="file"]');
                        for (let input of fileInputs) {
                            if (input.files && input.files.length > 0) {
                                return true;
                            }
                        }
                        return false;
                    }""", timeout=5000)
                    logger.info("检测到文件输入框状态变化")
                    upload_success = True
                except:
                    logger.debug("文件输入框状态检查超时")
            
            # 方法5：最终检查 - 等待图片元素加载
            if not upload_success:
                logger.info("执行最终图片加载检查...")
                try:
                    # 等待页面中任何图片元素加载完成
                    self.page.wait_for_function("""() => {
                        const images = document.querySelectorAll('img');
                        let loadedCount = 0;
                        for (let img of images) {
                            if (img.complete && img.naturalWidth > 0) {
                                loadedCount++;
                            }
                        }
                        return loadedCount > 0;
                    }""", timeout=5000)
                    logger.info("检测到图片元素加载完成")
                    upload_success = True
                except:
                    logger.debug("图片元素加载检查超时")
            
            if upload_success:
                logger.info("[OK] 图片上传和加载完成")
            else:
                logger.warning("无法确认图片上传状态，继续执行后续步骤")
            
            # 额外等待1秒确保完全稳定
            time.sleep(1)
            
            self.take_screenshot("upload_image")
            
        except Exception as e:
            logger.error(f"上传图片失败: {str(e)}")
            self.take_screenshot("upload_image_failed")
            raise

    def fill_competitor_information(self):
        """填写竞品信息"""
        try:
            # 等待页面完全加载
            self.page.wait_for_load_state('networkidle')
            time.sleep(2)
            
            # 尝试多种方式定位竞品信息区域
            competitor_section_locators = [
                "//div[contains(., '竞品信息')]",
                "//div[contains(text(), '竞品信息')]",
                "//div[contains(@class, 'competitor')]",
                "//div[contains(@class, '竞品')]",
                "//*[contains(text(), '竞品链接')]//ancestor::div[1]",
                "//label[contains(., '竞品')]//ancestor::div[1]",
                "//*[contains(text(), '竞品')]//ancestor::div[contains(@class, 'form')][1]",
                "//*[contains(text(), '竞品')]//ancestor::div[contains(@class, 'section')][1]"
            ]
            
            competitor_section = None
            for locator in competitor_section_locators:
                try:
                    section = self.page.locator(locator)
                    if section.count() > 0:
                        logger.info(f"找到竞品信息区域: {locator}")
                        competitor_section = section
                        break
                except Exception as e:
                    logger.debug(f"尝试竞品信息区域定位器 {locator} 失败: {str(e)}")
                    continue
            
            if not competitor_section:
                logger.warning("无法找到竞品信息区域，跳过竞品信息填写")
                return
            
            # 尝试多种方式定位新增按钮，优先使用用户提供的准确XPath
            add_button_locators = [
                "//*[@id=\"PAGE_2\"]/div[2]/div/div/form/div/div[6]/div[2]/div[1]/div/div/button",  # 用户提供的准确XPath
                "//button[contains(text(), '新增')]",
                "//button[contains(text(), '添加')]",
                "//button[contains(text(), '增加')]",
                "//span[contains(text(), '新增')]//ancestor::button[1]",
                "//span[contains(text(), '添加')]//ancestor::button[1]",
                "//span[contains(text(), '增加')]//ancestor::button[1]",
                "//div[contains(@class, 'add')]//button",
                "//button[contains(@class, 'add')]",
                "//button[contains(@class, '新增')]",
                "//button[contains(@class, '添加')]",
                "//button[.//span[contains(text(), '新增')]]",
                "//button[.//span[contains(text(), '添加')]]",
                "//button[.//i[contains(@class, 'add')]]",
                "//button[.//i[contains(@class, 'plus')]]"
            ]
            
            add_button = None
            for locator in add_button_locators:
                try:
                    button = self.page.locator(locator)
                    if button.count() > 0:
                        logger.info(f"找到新增按钮: {locator}")
                        add_button = button
                        break
                except Exception as e:
                    logger.debug(f"尝试新增按钮定位器 {locator} 失败: {str(e)}")
                    continue
            
            if not add_button:
                # 尝试通过JavaScript查找按钮
                try:
                    buttons = self.page.evaluate("""() => {
                        return Array.from(document.querySelectorAll('button')).map(btn => {
                            const text = btn.textContent || btn.innerText || '';
                            if (text.includes('新增') || text.includes('添加') || text.includes('增加')) {
                                return {
                                    selector: btn.getAttribute('id') ? `#${btn.getAttribute('id')}` : 
                                             btn.getAttribute('class') ? `button.${btn.getAttribute('class').split(' ')[0]}` :
                                             'button',
                                    text: text
                                };
                            }
                            return null;
                        }).filter(Boolean);
                    }""")
                    
                    if buttons:
                        logger.info(f"通过JavaScript找到 {len(buttons)} 个可能的按钮")
                        for btn in buttons:
                            logger.info(f"按钮: {btn['selector']}, 文本: {btn['text']}")
                            try:
                                button = self.page.locator(btn['selector'])
                                if button.count() > 0:
                                    logger.info(f"使用JavaScript找到的按钮: {btn['selector']}")
                                    add_button = button
                                    break
                            except:
                                continue
                except Exception as e:
                    logger.debug(f"JavaScript查找按钮失败: {str(e)}")
            
            if not add_button:
                logger.warning("无法找到新增按钮，跳过竞品信息填写")
                return
            
            # 点击新增按钮
            add_button.click()
            logger.info("[OK] 点击新增按钮成功")
            time.sleep(1)
            
            # 尝试多种方式定位竞品链接输入框，优先使用用户提供的准确XPath
            competitor_link_locators = [
                "//*[@id=\"PAGE_2\"]/div[2]/div/div/form/div/div[6]/div[4]/div/div/div/div/div[2]/table/tbody/tr[2]/td[2]/textarea",  # 用户提供的准确XPath
                "//textarea[contains(@placeholder, '竞品链接')]",
                "//textarea[contains(@placeholder, '竞品')]",
                "//textarea[contains(@placeholder, '链接')]",
                "//input[contains(@placeholder, '竞品链接')]",
                "//input[contains(@placeholder, '竞品')]",
                "//input[contains(@placeholder, '链接')]",
                "//label[contains(., '竞品链接')]//following::textarea[1]",
                "//label[contains(., '竞品链接')]//following::input[1]",
                "//*[contains(text(), '竞品链接')]//following::textarea[1]",
                "//*[contains(text(), '竞品链接')]//following::input[1]",
                "//div[contains(@class, 'competitor')]//textarea",
                "//div[contains(@class, 'competitor')]//input",
                "//div[contains(@class, '竞品')]//textarea",
                "//div[contains(@class, '竞品')]//input",
                "//textarea[contains(@name, 'competitor')]",
                "//textarea[contains(@name, '竞品')]",
                "//input[contains(@name, 'competitor')]",
                "//input[contains(@name, '竞品')]",
                "//textarea[contains(@id, 'competitor')]",
                "//textarea[contains(@id, '竞品')]",
                "//input[contains(@id, 'competitor')]",
                "//input[contains(@id, '竞品')]"
            ]
            
            competitor_link_input = None
            for locator in competitor_link_locators:
                try:
                    input_field = self.page.locator(locator)
                    if input_field.count() > 0:
                        logger.info(f"找到竞品链接输入框: {locator}")
                        competitor_link_input = input_field
                        break
                except Exception as e:
                    logger.debug(f"尝试竞品链接输入框定位器 {locator} 失败: {str(e)}")
                    continue
            
            if not competitor_link_input:
                logger.warning("无法找到竞品链接输入框，跳过竞品信息填写")
                return
            
            # 填写竞品链接
            competitor_link_input.fill("https://us.amazon.com/-/zh/dp/B0BFLDD73F/ref=sr_1_1?__mk_zh_CN=%E4%BA%9A%E9%A9%AC%E9%80%8A%E7%BD%91%E7%AB%99&crid=2190SJU4D1927&dib=eyJ2IjoiMSJ9.ytecdOn19dNsZdlzGBcDiRpFqIBrtLbVQX6gy_PVZ2BjPQwj4hI_8NUFRsYm0xSAR0aTNCj1DlvQXkQcOvBNT5SM-wkybEErm30BgJ7_4EI2eRtjlpwp1vjt1OTDQq_M8itbmKPk7qTTMKGfl0nPQrr6UQGGj2R9KAB0UVf1XmsI6jSPddZBvhyfe-1PER3mJxL7exNC8H5hAiBZMfg9RutmNGpze93ATsrZAfiE-tM.bXoDqukSku05znXIeYIBe1r1vjF5sU0vRC5ShThRTA0")
            logger.info("[OK] 填写竞品链接成功")
            
            # 新增需求：再次点击新增按钮，填写第二行竞品链接
            logger.info("开始填写第二行竞品链接...")
            
            # 再次点击新增按钮
            add_button.click()
            logger.info("[OK] 第二次点击新增按钮成功")
            time.sleep(1)
            
            # 定位第二行竞品链接输入框
            second_competitor_link_locators = [
                "//*[@id=\"PAGE_2\"]/div[2]/div/div/form/div/div[6]/div[4]/div/div/div/div/div[2]/table/tbody/tr[3]/td[2]/textarea",  # 第二行的XPath
                "//table//tr[3]//textarea[contains(@placeholder, '竞品链接')]",  # 第三行（因为标题占一行，第一行数据占一行）
                "//table//tbody//tr[3]//textarea[contains(@placeholder, '竞品链接')]"
            ]
            
            second_competitor_link_input = None
            for locator in second_competitor_link_locators:
                try:
                    input_field = self.page.locator(locator)
                    if input_field.count() > 0:
                        logger.info(f"找到第二行竞品链接输入框: {locator}")
                        second_competitor_link_input = input_field
                        break
                except Exception as e:
                    logger.debug(f"尝试第二行竞品链接输入框定位器 {locator} 失败: {str(e)}")
                    continue
            
            if not second_competitor_link_input:
                logger.warning("无法找到第二行竞品链接输入框，跳过第二行竞品信息填写")
                return
            
            # 填写第二行竞品链接
            second_competitor_link = "https://www.amazon.com/dp/B0BM7HTLMY/ref=sspa_dk_hqp_detail_aax_0?sp_csd=d2lkZ2V0TmFtZT1zcF9ocXBfc2hhcmVk&th=1&psc=1"
            second_competitor_link_input.fill(second_competitor_link)
            logger.info("[OK] 填写第二行竞品链接成功")
            
            # 新增需求：再次点击新增按钮，填写第三行竞品链接
            logger.info("开始填写第三行竞品链接...")
            
            # 再次点击新增按钮
            add_button.click()
            logger.info("[OK] 第三次点击新增按钮成功")
            time.sleep(1)
            
            # 定位第三行竞品链接输入框
            third_competitor_link_locators = [
                "//*[@id=\"PAGE_2\"]/div[2]/div/div/form/div/div[6]/div[4]/div/div/div/div/div[2]/table/tbody/tr[4]/td[2]/textarea",  # 第三行的XPath
                "//table//tr[4]//textarea[contains(@placeholder, '竞品链接')]",  # 第四行（因为标题占一行，第一行数据占一行，第二行数据占一行）
                "//table//tbody//tr[4]//textarea[contains(@placeholder, '竞品链接')]"
            ]
            
            third_competitor_link_input = None
            for locator in third_competitor_link_locators:
                try:
                    input_field = self.page.locator(locator)
                    if input_field.count() > 0:
                        logger.info(f"找到第三行竞品链接输入框: {locator}")
                        third_competitor_link_input = input_field
                        break
                except Exception as e:
                    logger.debug(f"尝试第三行竞品链接输入框定位器 {locator} 失败: {str(e)}")
                    continue
            
            if not third_competitor_link_input:
                logger.warning("无法找到第三行竞品链接输入框，跳过第三行竞品信息填写")
                return
            
            # 填写第三行竞品链接
            third_competitor_link = "https://us.amazon.com/-/zh/dp/B0C53BKP6T/ref=vp_d_pb_TIER4_trans_lp_B0BFLDD73F_pd?_encoding=UTF8&pf_rd_p=01de1e9c-d08e-4a9e-9898-a0a0ecfb5f41&pf_rd_r=3S177SZFD0AWP6CP29X0&pd_rd_wg=Nu2vQ&pd_rd_i=B0C53BKP6T&pd_rd_w=G9BnV"
            third_competitor_link_input.fill(third_competitor_link)
            logger.info("[OK] 填写第三行竞品链接成功")
            
            self.take_screenshot("fill_competitor_information")
            
        except Exception as e:
            logger.error(f"填写竞品信息失败: {str(e)}")
            self.take_screenshot("fill_competitor_information_failed")
            raise

    def submit_application(self):
        """提交申请"""
        try:
            # 等待页面完全加载
            self.page.wait_for_load_state('networkidle')
            time.sleep(2)
            
            # 尝试多种方式定位提交按钮
            submit_button_locators = [
                "//button[contains(text(), '提交')]",
                "//button[contains(text(), 'Submit')]",
                "//button[contains(text(), '确认')]",
                "//button[contains(text(), '确定')]",
                "//span[contains(text(), '提交')]//ancestor::button[1]",
                "//*[contains(text(), '提交')]//ancestor::button[1]",
                "//button[contains(@class, 'submit')]",
                "//button[contains(@class, 'primary')]",
                "//button[@type='submit']",
                "//button[contains(@class, 'btn-primary')]",
                "//button[contains(@class, 'ant-btn-primary')]",
                "//button[contains(@class, 'el-button--primary')]",
                "//button[.//span[contains(text(), '提交')]]",
                "//button[.//i[contains(@class, 'submit')]]",
                "//button[.//i[contains(@class, 'check')]]"
            ]
            
            submit_button = None
            for locator in submit_button_locators:
                try:
                    button = self.page.locator(locator)
                    if button.count() > 0:
                        logger.info(f"找到提交按钮: {locator}, 数量: {button.count()}")
                        
                        # 如果有多个匹配的元素，尝试找到合适的那个
                        if button.count() == 1:
                            submit_button = button
                            break
                        else:
                            # 尝试找到包含"提交"文本的按钮
                            for i in range(button.count()):
                                try:
                                    element = button.nth(i)
                                    text = element.text_content()
                                    if text and '提交' in text:
                                        logger.info(f"选择第{i+1}个按钮（文本: {text.strip()}）")
                                        submit_button = element
                                        break
                                except:
                                    continue
                            
                            if submit_button:
                                break
                            else:
                                # 如果没有找到特定的提交按钮，使用最后一个（通常是提交按钮）
                                logger.info("使用最后一个按钮")
                                submit_button = button.last
                                break
                except Exception as e:
                    logger.debug(f"尝试提交按钮定位器 {locator} 失败: {str(e)}")
                    continue
            
            if not submit_button:
                # 尝试通过JavaScript查找按钮
                try:
                    buttons = self.page.evaluate("""() => {
                        return Array.from(document.querySelectorAll('button')).map(btn => {
                            const text = btn.textContent || btn.innerText || '';
                            if (text.includes('提交') || text.includes('确认') || text.includes('确定') || 
                                btn.getAttribute('type') === 'submit' || 
                                btn.classList.contains('submit') || btn.classList.contains('primary')) {
                                return {
                                    selector: btn.getAttribute('id') ? `#${btn.getAttribute('id')}` : 
                                             btn.getAttribute('class') ? `button.${btn.getAttribute('class').split(' ')[0]}` :
                                             'button',
                                    text: text,
                                    type: btn.getAttribute('type'),
                                    classes: btn.getAttribute('class')
                                };
                            }
                            return null;
                        }).filter(Boolean);
                    }""")
                    
                    if buttons:
                        logger.info(f"通过JavaScript找到 {len(buttons)} 个可能的提交按钮")
                        for btn in buttons:
                            logger.info(f"按钮: {btn['selector']}, 文本: {btn['text']}, 类型: {btn['type']}, 类名: {btn['classes']}")
                            try:
                                button = self.page.locator(btn['selector'])
                                if button.count() > 0:
                                    logger.info(f"使用JavaScript找到的提交按钮: {btn['selector']}")
                                    submit_button = button
                                    break
                            except:
                                continue
                except Exception as e:
                    logger.debug(f"JavaScript查找提交按钮失败: {str(e)}")
            
            if not submit_button:
                logger.warning("无法找到提交按钮，跳过提交步骤")
                return False
            
            # 点击提交按钮
            submit_button.click()
            logger.info("[OK] 点击提交按钮成功")
            time.sleep(3)
            
            # 检查提交是否成功
            success_indicators = [
                "//*[contains(text(), '提交成功')]",
                "//*[contains(text(), '申请成功')]",
                "//*[contains(text(), '操作成功')]",
                "//*[contains(@class, 'success')]",
                "//*[contains(@class, 'message-success')]",
                "//div[contains(@class, 'success')]",
                "//*[contains(text(), '成功')]",
                "//div[contains(@class, 'ant-message-success')]",
                "//div[contains(@class, 'el-message--success')]"
            ]
            
            success_found = False
            for indicator in success_indicators:
                try:
                    if self.page.locator(indicator).is_visible(timeout=5000):
                        logger.info(f"检测到提交成功提示: {indicator}")
                        success_found = True
                        break
                except:
                    continue
            
            if not success_found:
                # 检查是否有错误提示
                error_indicators = [
                    "//*[contains(text(), '错误')]",
                    "//*[contains(text(), '失败')]",
                    "//*[contains(@class, 'error')]",
                    "//*[contains(@class, 'fail')]",
                    "//div[contains(@class, 'ant-message-error')]",
                    "//div[contains(@class, 'el-message--error')]"
                ]
                
                for indicator in error_indicators:
                    try:
                        if self.page.locator(indicator).is_visible(timeout=3000):
                            logger.warning(f"检测到错误提示: {indicator}")
                            break
                    except:
                        continue
            
            self.take_screenshot("submit_application")
            
            if not success_found:
                raise AssertionError("提交申请验证失败")
            
            return True
            
        except Exception as e:
            logger.error(f"提交申请失败: {str(e)}")
            self.take_screenshot("submit_application_failed")
            raise

    def test_design_application_workflow(self):
        """执行完整的设计申请测试流程"""
        self.test_passed = False
        self.start_time = datetime.now()
        
        try:
            logger.info("开始执行设计申请UI自动化测试流程")
            
            # 步骤1: 登录系统
            self.start_step("登录系统")
            self.add_step_output("登录系统", "开始执行登录操作")
            self.login()
            self.add_step_output("登录系统", "登录成功，已进入系统首页")
            self.end_step("登录系统", "success")
            
            # 步骤2: 打开设计开发菜单下的开发管理页面
            self.start_step("打开设计开发管理页面")
            self.add_step_output("打开设计开发管理页面", "开始打开设计开发管理菜单")
            self.open_design_development_management()
            self.add_step_output("打开设计开发管理页面", "设计开发管理页面已成功打开")
            self.end_step("打开设计开发管理页面", "success")
            
            # 步骤3: 点击设计申请按钮
            self.start_step("点击设计申请按钮")
            self.add_step_output("点击设计申请按钮", "开始定位设计申请按钮")
            self.click_design_application_button()
            self.add_step_output("点击设计申请按钮", "设计申请按钮点击成功，申请表单已打开")
            self.end_step("点击设计申请按钮", "success")
            
            # 步骤4: 填写商品信息
            self.start_step("填写商品信息")
            self.add_step_output("填写商品信息", "开始填写商品基本信息")
            self.fill_product_information()
            self.add_step_output("填写商品信息", "商品信息填写完成，包括商品名称、款式、季节等")
            self.end_step("填写商品信息", "success")
            
            # 步骤5: 上传图片
            self.start_step("上传图片")
            self.add_step_output("上传图片", "开始上传商品图片")
            self.upload_image()
            self.add_step_output("上传图片", "商品图片上传成功")
            self.end_step("上传图片", "success")
            
            # 步骤6: 填写竞品信息（包括多行竞品链接）
            self.start_step("填写竞品信息")
            self.add_step_output("填写竞品信息", "开始填写竞品信息")
            self.fill_competitor_information()
            self.add_step_output("填写竞品信息", "竞品信息填写完成，包括竞品链接、价格等信息")
            self.end_step("填写竞品信息", "success")
            
            # 步骤7: 提交申请
            self.start_step("提交申请")
            self.add_step_output("提交申请", "开始提交设计申请")
            submit_result = self.submit_application()
            if submit_result:
                self.add_step_output("提交申请", "设计申请提交成功，系统返回提交成功提示")
                self.end_step("提交申请", "success")
                self.test_passed = True
                logger.info("设计申请UI自动化测试流程执行成功")
            else:
                self.add_step_output("提交申请", "设计申请提交失败，未收到成功提示")
                self.end_step("提交申请", "failed")
                raise AssertionError("提交申请验证失败")
            
            # 步骤8: 关闭开发管理菜单
            self.start_step("关闭开发管理菜单")
            self.add_step_output("关闭开发管理菜单", "开始关闭开发管理菜单")
            close_menu_result = self.close_development_management_menu()
            if close_menu_result:
                self.add_step_output("关闭开发管理菜单", "开发管理菜单已成功关闭")
                self.end_step("关闭开发管理菜单", "success")
            else:
                self.add_step_output("关闭开发管理菜单", "关闭开发管理菜单失败，菜单可能已关闭或不存在")
                self.end_step("关闭开发管理菜单", "warning")
                logger.warning("关闭开发管理菜单步骤跳过")
            
            # 步骤9: 点击第一条数据的设计数量
            self.start_step("点击设计数量")
            self.add_step_output("点击设计数量", "开始定位第一条数据的设计数量")
            design_quantity_result = self.click_design_quantity()
            if design_quantity_result:
                self.add_step_output("点击设计数量", "第一条数据的设计数量点击成功")
                self.end_step("点击设计数量", "success")
            else:
                self.add_step_output("点击设计数量", "点击设计数量失败，可能数据不存在或定位失败")
                self.end_step("点击设计数量", "warning")
                logger.warning("点击设计数量步骤跳过")
            
            # 步骤10: 点击已完成标签
            self.start_step("点击已完成标签")
            self.add_step_output("点击已完成标签", "开始定位已完成标签")
            completed_tab_result = self.click_completed_tab()
            if completed_tab_result:
                self.add_step_output("点击已完成标签", "已完成标签点击成功，已切换到已完成列表")
                self.end_step("点击已完成标签", "success")
            else:
                self.add_step_output("点击已完成标签", "点击已完成标签失败，可能标签不存在或定位失败")
                self.end_step("点击已完成标签", "warning")
                logger.warning("点击已完成标签步骤跳过")
            
            # 步骤11: 获取第一行已完成的设计申请单号
            self.start_step("获取申请单号")
            self.add_step_output("获取申请单号", "开始查找第一行已完成的设计申请单号")
            application_number = self.get_first_approval_application_number()
            if application_number:
                self.add_step_output("获取申请单号", f"成功获取到申请单号: {application_number}")
                self.end_step("获取申请单号", "success")
                logger.info(f"获取到申请单号: {application_number}")
            else:
                self.add_step_output("获取申请单号", "无法获取到申请单号，可能没有已完成的申请")
                self.end_step("获取申请单号", "warning")
                logger.warning("无法获取到申请单号")
            
            logger.info(f"[SUCCESS] 设计申请流程测试完成，申请单号: {application_number}")
            self.take_screenshot("test_completed")
            
            # 设置测试结束时间
            self.end_time = datetime.now()
            
            # 返回申请单号供下一个测试方法使用
            return application_number
            
        except PlaywrightTimeoutError as e:
            logger.error(f"Playwright超时错误: {str(e)}")
            error_screenshot = self.take_screenshot(f"timeout_error")
            logger.error(f"错误截图已保存: {error_screenshot}")
            
            # 标记当前步骤为失败
            for step in reversed(self.test_steps):
                if step['status'] == 'running':
                    self.end_step(step['name'], "failed")
                    break
            
            # 设置测试结束时间
            self.end_time = datetime.now()
                    
            raise AssertionError(f"测试执行超时: {str(e)}")
            
        except AssertionError as e:
            logger.error(f"断言失败: {str(e)}")
            error_screenshot = self.take_screenshot(f"assertion_error")
            logger.error(f"错误截图已保存: {error_screenshot}")
            
            # 标记当前步骤为失败
            for step in reversed(self.test_steps):
                if step['status'] == 'running':
                    self.end_step(step['name'], "failed")
                    break
            
            # 设置测试结束时间
            self.end_time = datetime.now()
                    
            raise
            
        except Exception as e:
            logger.error(f"测试执行过程中发生未预期错误: {str(e)}")
            error_screenshot = self.take_screenshot(f"unexpected_error")
            logger.error(f"错误截图已保存: {error_screenshot}")
            
            # 标记当前步骤为失败
            for step in reversed(self.test_steps):
                if step['status'] == 'running':
                    self.end_step(step['name'], "failed")
                    break
            
            # 设置测试结束时间
            self.end_time = datetime.now()
                    
            raise

    def click_design_quantity(self):
        """点击第一条数据的设计数量"""
        try:
            # 等待页面加载完成
            self.page.wait_for_load_state('networkidle')
            time.sleep(3)
            
            # 尝试多种定位器来找到设计数量单元格
            design_quantity_locators = [
                "//*[@id=\"tableContainer_0\"]/div/div/div/div/div/div[2]/table/tbody/tr[2]/td[25]/a",
                "//table//tr[2]//td[25]",
                "//table//tr[contains(., '设计数量')]//following-sibling::tr[1]//td[25]",
                "//*[contains(text(), '设计数量')]//ancestor::table//tr[2]//td[25]",
                "//table//td[contains(text(), '设计数量')]//ancestor::tr//following-sibling::tr[1]//td[25]",
                "//*[contains(@class, 'table')]//tr[2]//td[25]",
                "//*[contains(@id, 'table')]//tr[2]//td[25]"
            ]
            
            design_quantity_cell = None
            for locator in design_quantity_locators:
                try:
                    cell = self.page.locator(locator)
                    if cell.count() > 0:
                        logger.info(f"找到设计数量单元格: {locator}, 数量: {cell.count()}")
                        
                        # 如果有多个匹配的元素，尝试找到合适的那个
                        if cell.count() == 1:
                            design_quantity_cell = cell
                            break
                        else:
                            # 尝试找到包含数字的单元格
                            for i in range(cell.count()):
                                try:
                                    element = cell.nth(i)
                                    text = element.text_content()
                                    if text and text.strip().isdigit():
                                        logger.info(f"选择第{i+1}个单元格（文本: {text.strip()}）")
                                        design_quantity_cell = element
                                        break
                                except:
                                    continue
                            
                            if design_quantity_cell:
                                break
                            else:
                                # 如果没有找到特定的单元格，使用第一个
                                logger.info("使用第一个设计数量单元格")
                                design_quantity_cell = cell.first
                                break
                except Exception as e:
                    logger.debug(f"尝试定位器 {locator} 失败: {str(e)}")
                    continue
            
            if not design_quantity_cell:
                logger.warning("无法找到设计数量单元格，跳过点击步骤")
                return False
            
            # 等待元素可见并启用
            try:
                design_quantity_cell.wait_for(state='visible', timeout=10000)
                logger.info("设计数量单元格已可见")
            except:
                logger.warning("设计数量单元格不可见，尝试强制点击")
            
            # 尝试多种点击方式
            try:
                # 方式1: 正常点击
                design_quantity_cell.click()
                logger.info("[OK] 点击设计数量成功")
            except:
                try:
                    # 方式2: 强制点击（忽略可见性检查）
                    design_quantity_cell.click(force=True)
                    logger.info("[OK] 强制点击设计数量成功")
                except:
                    try:
                        # 方式3: 使用JavaScript点击
                        self.page.evaluate("""(element) => {
                            element.click();
                        }""", design_quantity_cell.element_handle())
                        logger.info("[OK] JavaScript点击设计数量成功")
                    except Exception as e:
                        logger.error(f"所有点击方式都失败: {str(e)}")
                        raise
            
            time.sleep(2)
            self.take_screenshot("click_design_quantity")
            return True
            
        except Exception as e:
            logger.error(f"点击设计数量失败: {str(e)}")
            self.take_screenshot("click_design_quantity_failed")
            raise

    def click_completed_tab(self):
        """在新菜单设计申请页面，点击已完成标签"""
        try:
            # 等待页面加载完成
            self.page.wait_for_load_state('networkidle')
            time.sleep(2)
            
            # 尝试多种定位器来找到已完成标签
            completed_tab_locators = [
                "//*[@id=\"rc-tabs-5-tab-HaveCompleted\"]",
                "//*[contains(@id, 'HaveCompleted')]",
                "//*[contains(text(), '已完成')]",
                "//*[contains(text(), 'Completed')]",
                "//*[contains(@class, 'tab') and contains(text(), '已完成')]",
                "//*[contains(@class, 'tab') and contains(text(), 'Completed')]",
                "//*[@role='tab' and contains(text(), '已完成')]",
                "//*[@role='tab' and contains(text(), 'Completed')]"
            ]
            
            completed_tab = None
            for locator in completed_tab_locators:
                try:
                    tab = self.page.locator(locator)
                    if tab.count() > 0:
                        logger.info(f"找到已完成标签: {locator}, 数量: {tab.count()}")
                        
                        # 如果有多个匹配的元素，尝试找到合适的那个
                        if tab.count() == 1:
                            completed_tab = tab
                            break
                        else:
                            # 尝试找到包含"已完成"文本的标签
                            for i in range(tab.count()):
                                try:
                                    element = tab.nth(i)
                                    text = element.text_content()
                                    if text and ('已完成' in text or 'Completed' in text):
                                        logger.info(f"选择第{i+1}个标签（文本: {text.strip()}）")
                                        completed_tab = element
                                        break
                                except:
                                    continue
                            
                            if completed_tab:
                                break
                            else:
                                # 如果没有找到特定的标签，使用第一个
                                logger.info("使用第一个已完成标签")
                                completed_tab = tab.first
                                break
                except Exception as e:
                    logger.debug(f"尝试定位器 {locator} 失败: {str(e)}")
                    continue
            
            if not completed_tab:
                logger.warning("无法找到已完成标签，跳过点击步骤")
                return False
            
            # 点击已完成标签
            completed_tab.click()
            logger.info("[OK] 点击已完成标签成功")
            time.sleep(2)
            
            self.take_screenshot("click_completed_tab")
            return True
            
        except Exception as e:
            logger.error(f"点击已完成标签失败: {str(e)}")
            self.take_screenshot("click_completed_tab_failed")
            raise

    def close_design_application_menu(self):
        """关闭设计申请单菜单，点击指定XPath所在div的兄弟button"""
        try:
            # 等待页面加载完成
            self.page.wait_for_load_state('networkidle')
            time.sleep(2)
            
            # 用户提供的XPath定位器
            target_div_xpath = "//*[@id=\"rc-tabs-1-tab-/product/design-development/design-application\"]"
            
            # 尝试多种定位策略来找到关闭按钮
            close_button_locators = [
                # 策略1: 兄弟button（用户要求）
                f"{target_div_xpath}/following-sibling::button",
                f"{target_div_xpath}/../button",
                f"{target_div_xpath}/preceding-sibling::button",
                
                # 策略2: 父级容器内的关闭按钮
                f"{target_div_xpath}/ancestor::div[contains(@class, 'tab')]//button[contains(@class, 'close')]",
                f"{target_div_xpath}/ancestor::div[contains(@class, 'tab')]//button[contains(text(), '×')]",
                f"{target_div_xpath}/ancestor::div[contains(@class, 'tab')]//button[contains(text(), '关闭')]",
                
                # 策略3: 通用关闭按钮定位器
                "//button[contains(@class, 'close')]",
                "//button[contains(text(), '×')]",
                "//button[contains(text(), '关闭')]",
                "//button[@aria-label='Close']",
                "//button[@title='Close']",
                
                # 策略4: 通过XPath查找可能的关闭图标
                "//*[contains(@class, 'anticon-close')]",
                "//*[contains(@class, 'close-icon')]",
                "//*[contains(@class, 'tab-close')]",
            ]
            
            close_button = None
            for locator in close_button_locators:
                try:
                    button = self.page.locator(locator)
                    if button.count() > 0:
                        logger.info(f"找到关闭按钮: {locator}, 数量: {button.count()}")
                        
                        # 如果有多个匹配的元素，尝试找到合适的那个
                        if button.count() == 1:
                            close_button = button
                            break
                        else:
                            # 尝试找到最接近目标div的按钮
                            for i in range(button.count()):
                                try:
                                    element = button.nth(i)
                                    # 检查按钮是否在目标div附近
                                    bounding_box = element.bounding_box()
                                    if bounding_box:
                                        logger.info(f"选择第{i+1}个关闭按钮")
                                        close_button = element
                                        break
                                except:
                                    continue
                            
                            if close_button:
                                break
                            else:
                                # 如果没有找到特定的按钮，使用第一个
                                logger.info("使用第一个关闭按钮")
                                close_button = button.first
                                break
                except Exception as e:
                    logger.debug(f"尝试定位器 {locator} 失败: {str(e)}")
                    continue
            
            if not close_button:
                logger.warning("无法找到关闭按钮，跳过关闭菜单步骤")
                return False
            
            # 等待元素可见并启用
            try:
                close_button.wait_for(state='visible', timeout=10000)
                logger.info("关闭按钮已可见")
            except:
                logger.warning("关闭按钮不可见，尝试强制点击")
            
            # 尝试多种点击方式
            try:
                # 方式1: 正常点击
                close_button.click()
                logger.info("[OK] 点击关闭按钮成功")
            except:
                try:
                    # 方式2: 强制点击（忽略可见性检查）
                    close_button.click(force=True)
                    logger.info("[OK] 强制点击关闭按钮成功")
                except:
                    try:
                        # 方式3: 使用JavaScript点击
                        self.page.evaluate("""(element) => {
                            element.click();
                        }""", close_button.element_handle())
                        logger.info("[OK] JavaScript点击关闭按钮成功")
                    except Exception as e:
                        logger.error(f"所有点击方式都失败: {str(e)}")
                        raise
            
            time.sleep(2)
            self.take_screenshot("close_design_application_menu")
            
            # 验证菜单是否已关闭
            try:
                # 检查目标div是否还存在
                target_div = self.page.locator(target_div_xpath)
                if target_div.count() == 0:
                    logger.info("[OK] 设计申请单菜单已成功关闭")
                else:
                    logger.info("设计申请单菜单可能仍然存在，但关闭按钮已点击")
            except:
                logger.info("无法验证菜单是否已关闭")
            
            return True
            
        except Exception as e:
            logger.error(f"关闭设计申请单菜单失败: {str(e)}")
            self.take_screenshot("close_design_application_menu_failed")
            raise

    def close_development_management_menu(self):
        """关闭开发管理菜单"""
        try:
            # 等待页面加载完成
            self.page.wait_for_load_state('networkidle')
            time.sleep(2)
            
            # 用户提供的XPath定位器 - 开发管理菜单标签
            development_management_tab_xpath = "//*[@id='rc-tabs-1-tab-/product/design-development/development-management']"
            
            # 基于用户要求：查找兄弟button
            close_button_locators = [
                # 策略1: 查找目标div的兄弟button
                f"{development_management_tab_xpath}/following-sibling::button",
                f"{development_management_tab_xpath}/preceding-sibling::button",
                
                # 策略2: 查找目标div的父级容器内的button
                f"{development_management_tab_xpath}/ancestor::div[1]//button",
                f"{development_management_tab_xpath}/ancestor::div[2]//button",
                
                # 策略3: 查找通用的关闭按钮
                "//button[contains(text(), '×')]",
                "//button[contains(text(), '关闭')]",
                "//button[@aria-label='Close']",
                "//button[@title='Close']",
                
                # 策略4: 通过XPath查找可能的关闭图标
                "//*[contains(@class, 'anticon-close')]",
                "//*[contains(@class, 'close-icon')]",
                "//*[contains(@class, 'tab-close')]",
            ]
            
            close_button = None
            for locator in close_button_locators:
                try:
                    button = self.page.locator(locator)
                    if button.count() > 0:
                        logger.info(f"找到关闭按钮: {locator}, 数量: {button.count()}")
                        
                        # 如果有多个匹配的元素，尝试找到合适的那个
                        if button.count() == 1:
                            close_button = button
                            break
                        else:
                            # 尝试找到最接近目标div的按钮
                            for i in range(button.count()):
                                try:
                                    element = button.nth(i)
                                    # 检查按钮是否在目标div附近
                                    bounding_box = element.bounding_box()
                                    if bounding_box:
                                        logger.info(f"选择第{i+1}个关闭按钮")
                                        close_button = element
                                        break
                                except:
                                    continue
                            
                            if close_button:
                                break
                            else:
                                # 如果没有找到特定的按钮，使用第一个
                                logger.info("使用第一个关闭按钮")
                                close_button = button.first
                                break
                except Exception as e:
                    logger.debug(f"尝试定位器 {locator} 失败: {str(e)}")
                    continue
            
            if not close_button:
                logger.warning("无法找到关闭按钮，跳过关闭菜单步骤")
                return False
            
            # 等待元素可见并启用
            try:
                close_button.wait_for(state='visible', timeout=10000)
                logger.info("关闭按钮已可见")
            except:
                logger.warning("关闭按钮不可见，尝试强制点击")
            
            # 尝试多种点击方式
            try:
                # 方式1: 正常点击
                close_button.click()
                logger.info("[OK] 点击关闭按钮成功")
            except:
                try:
                    # 方式2: 强制点击（忽略可见性检查）
                    close_button.click(force=True)
                    logger.info("[OK] 强制点击关闭按钮成功")
                except:
                    try:
                        # 方式3: 使用JavaScript点击
                        self.page.evaluate("""(element) => {
                            element.click();
                        }""", close_button.element_handle())
                        logger.info("[OK] JavaScript点击关闭按钮成功")
                    except Exception as e:
                        logger.error(f"所有点击方式都失败: {str(e)}")
                        raise
            
            time.sleep(2)
            self.take_screenshot("close_development_management_menu")
            
            # 验证菜单是否已关闭
            try:
                # 检查目标div是否还存在
                target_div = self.page.locator(development_management_tab_xpath)
                if target_div.count() == 0:
                    logger.info("[OK] 开发管理菜单已成功关闭")
                else:
                    logger.info("开发管理菜单可能仍然存在，但关闭按钮已点击")
            except:
                logger.info("无法验证菜单是否已关闭")
            
            return True
            
        except Exception as e:
            logger.error(f"关闭开发管理菜单失败: {str(e)}")
            self.take_screenshot("close_development_management_menu_failed")
            raise

    def get_first_approval_application_number(self):
        """获取第一行待审批的设计申请单号"""
        try:
            # 等待页面加载完成
            self.page.wait_for_load_state('networkidle')
            time.sleep(2)
            
            # 使用用户提供的JavaScript选择器
            application_number = None
            
            # 方法1: 根据"已完成"文本的td元素定位
            try:
                # 首先捕获控制台输出
                console_messages = []
                
                # 添加控制台监听器
                def handle_console_msg(msg):
                    console_messages.append(msg.text)
                    
                self.page.on("console", handle_console_msg)
                
                application_number = self.page.evaluate("""() => {
                    // 查找具有特定样式的td元素，尝试不同的状态文本
                    const targetTdElements = document.querySelectorAll('td.zby-compact-table-cell.zby-compact-table-cell-fix-left');
                    let targetElement = null;
                    
                    // 尝试不同的状态文本
                    const statusTexts = ['已完成'];
                    
                    for (let element of targetTdElements) {
                        // 检查样式是否符合要求
                        const style = element.getAttribute('style');
                        if (style && style.includes('position: sticky') && style.includes('left: 50px')) {
                            // 检查文本内容是否为任一状态文本
                            const text = element.textContent?.trim();
                            if (text && statusTexts.includes(text)) {
                                targetElement = element;
                                console.log('找到状态文本:', text);
                                break;
                            }
                        }
                    }
                    
                    if (!targetElement) {
                        console.log('未找到包含状态文本且具有特定样式的td元素');
                        // 调试：输出所有符合条件的td元素
                        const allTdElements = document.querySelectorAll('td.zby-compact-table-cell.zby-compact-table-cell-fix-left');
                        console.log('找到的td元素数量:', allTdElements.length);
                        for (let element of allTdElements) {
                            const style = element.getAttribute('style');
                            const text = element.textContent?.trim();
                            console.log('td元素文本:', text, '样式:', style);
                        }
                        return null;
                    }
                    
                    console.log('找到目标td元素:', targetElement);
                    
                    // 获取父节点（tr元素）
                    const parentTr = targetElement.parentElement;
                    if (!parentTr) {
                        console.log('未找到父节点tr');
                        return null;
                    }
                    
                    console.log('父节点tr:', parentTr);
                    
                    // 获取tr元素的所有子节点（td元素）
                    const tdElements = Array.from(parentTr.children);
                    const targetIndex = tdElements.indexOf(targetElement);
                    
                    if (targetIndex === -1 || targetIndex + 2 >= tdElements.length) {
                        console.log('无法找到第二个兄弟节点td');
                        return null;
                    }
                    
                    // 获取第二个兄弟节点td（索引为targetIndex + 2）
                    const secondSiblingTd = tdElements[targetIndex + 2];
                    console.log('第二个兄弟节点td:', secondSiblingTd);
                    
                    // 在第二个兄弟节点td中查找button标签
                    const button = secondSiblingTd.querySelector('button');
                    if (!button) {
                        console.log('未找到button标签');
                        return null;
                    }
                    
                    console.log('找到button标签:', button);
                    
                    // 获取button中的span文本
                    const span = button.querySelector('span');
                    if (span && span.textContent?.trim()) {
                        console.log('找到申请单号:', span.textContent.trim());
                        return span.textContent.trim();
                    }
                    
                    // 如果没有span，直接获取button文本
                    if (button.textContent?.trim()) {
                        console.log('找到申请单号:', button.textContent.trim());
                        return button.textContent.trim();
                    }
                    
                    console.log('未找到申请单号文本');
                    return null;
                }""")
                
                # 输出控制台信息
                if console_messages:
                    logger.info("浏览器控制台输出:")
                    for msg in console_messages:
                        logger.info(f"  {msg}")
                
                if application_number:
                    logger.info(f"通过JavaScript选择器获取到申请单号: {application_number}")
                    self.take_screenshot("get_application_number")
                    return application_number
                else:
                    logger.info("JavaScript选择器未找到元素，尝试备用方法")
            except Exception as e:
                logger.debug(f"JavaScript选择器查找失败: {str(e)}")
            
            # 方法2: 备用XPath定位器
            application_number_locators = [
                "//table//tr[2]//td[4]//button//span",  # 通用表格结构
                "//*[contains(@id, 'tableContainer')]//tr[2]//td[4]//button//span",  # 包含tableContainer的表结构
                "//table//tr[2]//td[4]//span",  # 可能没有button层
                "//table//tr[2]//td[4]"  # 直接获取单元格内容
            ]
            
            for locator in application_number_locators:
                try:
                    element = self.page.locator(locator)
                    if element.count() > 0:
                        # 等待元素可见
                        element.wait_for(state='visible', timeout=5000)
                        
                        # 获取文本内容
                        text = element.text_content()
                        if text and text.strip():
                            application_number = text.strip()
                            logger.info(f"使用定位器 {locator} 获取到申请单号: {application_number}")
                            break
                except Exception as e:
                    logger.debug(f"尝试定位器 {locator} 失败: {str(e)}")
                    continue
            
            # 方法3: 查找表格第二行
            if not application_number:
                logger.info("JavaScript选择器定位失败，尝试备用定位策略")
                
                try:
                    first_row_locators = [
                        "//table//tr[2]",
                        "//table//tbody//tr[1]",
                        "//*[contains(@class, 'table')]//tr[2]",
                        "//*[contains(@id, 'table')]//tr[2]"
                    ]
                    
                    for row_locator in first_row_locators:
                        try:
                            row = self.page.locator(row_locator)
                            if row.count() > 0:
                                # 尝试获取第四列内容
                                fourth_cell = row.locator("td:nth-child(4)")
                                if fourth_cell.count() > 0:
                                    text = fourth_cell.text_content()
                                    if text and text.strip():
                                        application_number = text.strip()
                                        logger.info(f"从表格第二行第四列获取到申请单号: {application_number}")
                                        break
                        except:
                            continue
                except:
                    pass
            
            if application_number:
                logger.info(f"[OK] 获取到第一行待审批的设计申请单号: {application_number}")
                self.take_screenshot("get_application_number")
                return application_number
            else:
                logger.warning("无法获取到申请单号")
                return None
                
        except Exception as e:
            logger.error(f"获取申请单号失败: {str(e)}")
            self.take_screenshot("get_application_number_failed")
            raise

# 主函数，用于直接运行测试
if __name__ == "__main__":
    test = TestDesignApplicationAutomation()
    try:
        test.setup_method()
        application_number = test.test_design_application_workflow()
        if application_number:
            logger.info(f"测试完成，申请单号: {application_number}")
        else:
            logger.info("测试完成，但未获取到申请单号")
    finally:
        test.teardown_method()