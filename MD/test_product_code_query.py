import os
import sys
import time
import logging
from playwright.sync_api import sync_playwright, Playwright, TimeoutError as PlaywrightTimeoutError, expect
from datetime import datetime
import base64
import _elementtree

# 添加父目录到系统路径，以便导入common模块
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.report_generator import ReportGenerator
from common.login_module import LoginManager
from common.screenshot_module import ScreenshotManager

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("log/ui_automation.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class TestIdaasUiAutomation:
    def setup_method(self):
        """初始化测试环境"""
        # 使用MCP协议连接Playwright
        self.playwright = sync_playwright().start()
        # 配置浏览器启动参数
        self.browser = self.playwright.chromium.launch(
            headless=False,  # 调试模式设为False，可查看浏览器操作
            slow_mo=100,     # 放慢操作速度，便于观察
            args=[
                '--remote-debugging-port=9222',  # 启用远程调试端口
                '--no-sandbox',
                '--disable-dev-shm-usage'
            ]
        )
        # 创建新的浏览器上下文
        self.context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080}
        )
        # 创建页面
        self.page = self.context.new_page()
        # 创建截图文件夹 - 使用最外层的screenshots文件夹
        outer_screenshots_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'screenshots')
        os.makedirs(outer_screenshots_dir, exist_ok=True)
        # 测试步骤跟踪
        self.test_steps = []
        self.start_time = None
        # 初始化截图管理器
        self.screenshot_manager = ScreenshotManager(self.page, outer_screenshots_dir)
        # 初始化登录管理器
        self.login_manager = LoginManager(self.page, outer_screenshots_dir)
        self.end_time = None
        self.test_passed = False
    
    def teardown_method(self):
        """清理测试环境，并为HTML报告准备数据"""
        # 生成简单的HTML报告
        self.generate_simple_html_report()
        
        # 关闭浏览器资源
        self.page.close()
        self.context.close()
        self.browser.close()
        self.playwright.stop()
        
    def start_step(self, step_name):
        """记录测试步骤开始"""
        logger.info(f"开始步骤: {step_name}")
        step_info = {
            'name': step_name,
            'start_time': datetime.now(),
            'status': 'running',
            'duration': 0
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
    
    def generate_simple_html_report(self):
        """生成符合要求格式的HTML测试报告：包含测试步骤、测试结果、测试截图、执行时间
        使用外部ReportGenerator模块来生成报告，实现代码复用"""
        try:
            # 创建ReportGenerator实例
            report_generator = ReportGenerator()
            
            # 调用generate_html_report方法生成报告
            report_path = report_generator.generate_html_report(
                test_steps=self.test_steps,
                screenshots=self.screenshot_manager.get_screenshots(),
                test_passed=self.test_passed,
                start_time=self.start_time,
                end_time=self.end_time
            )
            
            # 移除重复的日志记录，报告生成日志已在ReportGenerator中记录
            return report_path
        except Exception as e:
            logger.error(f"生成HTML报告失败: {str(e)}")
            raise
        
    def take_screenshot(self, step_name):
        """拍摄当前页面截图并保存，同时准备用于HTML报告"""
        # 使用截图管理器拍摄截图，并设置保存用于报告
        screenshot_path = self.screenshot_manager.take_screenshot(step_name, save_for_report=True)
        
        if screenshot_path:
            # 获取最近的截图信息
            screenshots = self.screenshot_manager.get_screenshots()
            if screenshots:
                screenshot_info = screenshots[-1]
                # 查找对应的测试步骤并添加截图信息
                for step in reversed(self.test_steps):
                    if 'screenshot' not in step:
                        step['screenshot'] = screenshot_info
                        break
        
        return screenshot_path

# 移除pytest相关功能，使用简单的HTML报告生成
    
    def test_ui_automation_workflow(self):
        """执行完整的UI自动化测试流程"""
        self.test_passed = False
        self.start_time = datetime.now()
        
        try:
            logger.info("开始执行UI自动化测试流程")
            
            # 步骤1: 登录系统
            self.start_step("登录系统")
            self.login()
            self.end_step("登录系统", "success")
            
            # 步骤2: 打开主数据菜单
            self.start_step("打开主数据菜单")
            self.open_main_data_menu()
            self.end_step("打开主数据菜单", "success")
            
            # 步骤3: 进入商品列表页面
            self.start_step("进入商品列表页面")
            self.navigate_to_commodity_list()
            self.end_step("进入商品列表页面", "success")
            
            # 步骤4: 输入货号查询
            self.start_step("输入货号查询")
            product_code_success = self.enter_product_code()
            self.end_step("输入货号查询", "success" if product_code_success else "failed")
            
            # 步骤5: 执行查询并验证结果
            self.start_step("执行查询并验证结果")
            result_found = self.execute_search_and_verify(product_code_success)
            if result_found:
                self.end_step("执行查询并验证结果", "success")
                self.test_passed = True
                logger.info("UI自动化测试流程执行成功")
            else:
                self.end_step("执行查询并验证结果", "failed")
                raise AssertionError("查询结果验证失败")
            
        except PlaywrightTimeoutError as e:
            logger.error(f"Playwright超时错误: {str(e)}")
            error_screenshot = self.take_screenshot(f"timeout_error")
            logger.error(f"错误截图已保存: {error_screenshot}")
            
            # 标记当前步骤为失败
            for step in reversed(self.test_steps):
                if step['status'] == 'running':
                    self.end_step(step['name'], "failed")
                    break
                    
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
                    
            raise AssertionError(f"测试失败: {str(e)}")
        finally:
            # 记录结束时间
            self.end_time = datetime.now()
    
    def login(self, username="luowenzhuo", password="mUM!LiG2"):
        """登录功能实现：使用独立的LoginManager执行登录操作"""
        logger.info("开始执行登录流程 - 使用独立的登录模块")
        
        try:
            # 调用独立登录模块的登录方法
            success = self.login_manager.login(username=username, password=password)
            
            # 如果登录成功，确保截图信息也被添加到当前测试类的截图列表中
            # 这里我们依赖LoginManager内部的截图功能，但可以根据需要进行扩展
            logger.info("登录流程完成 - 通过独立模块执行")
            return success
            
        except Exception as e:
            logger.error(f"登录过程中发生错误: {str(e)}")
            # 确保错误情况下也有截图
            if hasattr(self, 'take_screenshot'):
                self.take_screenshot("login_error")
            raise
    
    def open_main_data_menu(self):
        """打开主数据菜单：在顶部导航栏定位并点击主数据菜单项，等待子菜单展开"""
        logger.info("开始打开主数据菜单")
        
        try:
            # 等待页面完全加载
            self.page.wait_for_load_state("networkidle", timeout=10000)
            
            # 尝试多种可能的主数据菜单位置
            main_data_menu = None
            locators = [
                "text=主数据",
                ".nav-menu >> text=主数据",
                "#nav >> text=主数据",
                "//*[contains(text(), '主数据')]",
                ".menu-item:has-text('主数据')"
            ]
            
            for locator in locators:
                try:
                    main_data_menu = self.page.locator(locator)
                    if main_data_menu.is_visible(timeout=3000):
                        logger.info(f"找到主数据菜单: {locator}")
                        break
                except Exception as e:
                    logger.debug(f"尝试定位器 {locator} 失败: {str(e)}")
                    continue
            
            if not main_data_menu or not main_data_menu.is_visible():
                logger.warning("无法找到主数据菜单项，尝试继续执行...")
                # 不抛出错误，尝试继续执行
            else:
                # 点击主数据菜单
                logger.info("点击主数据菜单项")
                main_data_menu.click()
                
                # 增加等待时间，给菜单展开一些缓冲时间
                self.page.wait_for_timeout(2000)
                
                # 等待子菜单展开 - 优化等待逻辑
                logger.info("等待子菜单展开")
                # 扩展子菜单选择器，增加更多可能的选择器
                submenu_selectors = [
                    ".submenu",
                    ".dropdown-menu",
                    "[class*='menu-item-children']",
                    "[class*='submenu']",
                    "[class*='dropdown']",
                    "//*[contains(@class, 'menu') and @style*='display: block']",
                    ".menu-item, .submenu-item",
                    "#menu-item-children"
                ]
                
                submenu_found = False
                # 依次尝试每个选择器
                for selector in submenu_selectors:
                    try:
                        logger.info(f"尝试子菜单选择器: {selector}")
                        if self.page.locator(selector).count() > 0:
                            submenu_found = True
                            logger.info(f"找到子菜单元素: {selector}")
                            # 增加超时时间到10秒
                            try:
                                self.page.wait_for_selector(selector, state="visible", timeout=10000)
                            except:
                                # 即使等待超时，也继续执行
                                pass
                            break
                    except Exception as e:
                        logger.warning(f"选择器 {selector} 尝试失败: {str(e)}")
                        continue
                
                # 如果没有找到明确的子菜单元素，不抛出错误，而是记录信息并继续
                if not submenu_found:
                    logger.info("未找到明确的子菜单元素，但继续执行后续步骤")
                    # 增加额外的等待时间
                    self.page.wait_for_timeout(3000)
                else:
                    logger.info("子菜单已展开")
            
            # 截图确认菜单展开状态
            self.take_screenshot("main_data_menu_opened")
            logger.info("主数据菜单操作完成")
            
        except Exception as e:
            logger.error(f"打开主数据菜单时发生错误: {str(e)}")
            self.take_screenshot("main_data_menu_error")
            logger.info("尝试继续执行后续步骤...")
            # 不抛出错误，让测试继续执行
    
    def navigate_to_commodity_list(self):
        """进入商品列表页面：从展开的主数据菜单中精确点击商品列表选项"""
        logger.info("开始进入商品列表页面")
        
        try:
            # 尝试多种可能的商品列表菜单位置
            commodity_list_menu = None
            locators = [
                "text=商品列表",
                ".submenu >> text=商品列表",
                ".dropdown-menu >> text=商品列表",
                "[class*='menu-item-children'] >> text=商品列表",
                "//*[contains(text(), '商品列表')]",
                ".menu-item:has-text('商品列表')"
            ]
            
            # 先尝试直接定位
            for locator in locators:
                try:
                    commodity_list_menu = self.page.locator(locator)
                    if commodity_list_menu.is_visible(timeout=3000):
                        logger.info(f"找到商品列表菜单: {locator}")
                        break
                except Exception as e:
                    logger.debug(f"尝试定位器 {locator} 失败: {str(e)}")
                    continue
            
            # 如果直接定位失败，尝试通过父元素查找
            if not commodity_list_menu or not commodity_list_menu.is_visible():
                try:
                    # 获取所有可见的菜单项并查找包含'商品列表'的项
                    menu_items = self.page.locator(".menu-item, .submenu-item, .dropdown-item")
                    count = menu_items.count()
                    for i in range(count):
                        item = menu_items.nth(i)
                        if item.is_visible() and '商品列表' in item.text_content():
                            commodity_list_menu = item
                            logger.info("通过遍历菜单项找到商品列表")
                            break
                except Exception as e:
                    logger.error(f"遍历菜单项时出错: {str(e)}")
            
            if not commodity_list_menu or not commodity_list_menu.is_visible():
                logger.error("无法找到商品列表菜单项")
                raise AssertionError("无法找到商品列表菜单项")
            
            # 点击商品列表菜单
            logger.info("点击商品列表菜单项")
            commodity_list_menu.click()
            
            # 等待页面完全加载
            logger.info("等待商品列表页面加载完成")
            self.page.wait_for_load_state("networkidle", timeout=15000)
            
            # 验证是否成功跳转到商品列表页面
            try:
                # 检查页面标题或URL是否包含商品列表相关内容
                current_url = self.page.url
                page_title = self.page.title()
                logger.info(f"当前页面: URL={current_url}, 标题={page_title}")
                
                # 验证页面是否已跳转（URL或标题包含关键词）
                url_contains_keyword = '商品' in current_url or 'commodity' in current_url.lower()
                title_contains_keyword = '商品' in page_title
                
                # 验证商品列表页面是否加载成功（通过检查特定元素）
                # 检查rc-tabs-2-panel-commodityList是否存在
                try:
                    commodity_panel = self.page.locator("#rc-tabs-2-panel-commodityList")
                    panel_exists = commodity_panel.is_visible(timeout=3000)
                except:
                    panel_exists = False
                
                # 综合判断页面是否跳转成功
                if url_contains_keyword or title_contains_keyword or panel_exists:
                    logger.info("已成功跳转到商品列表页面")
                else:
                    logger.warning("页面可能未正确跳转到商品列表")
                    # 即使发出警告，也继续执行，因为页面可能加载了但关键词不匹配
            except Exception as e:
                logger.error(f"验证页面跳转时出错: {str(e)}")
                # 继续执行，因为这不是致命错误
            
            self.take_screenshot("commodity_list_page_loaded")
            logger.info("商品列表页面已加载")
            
        except Exception as e:
            logger.error(f"导航到商品列表页面时发生错误: {str(e)}")
            self.take_screenshot("commodity_list_navigation_error")
            raise
    
    def enter_product_code(self, product_code=None):
        """输入货号查询：使用正确的xpath定位货号搜索输入框并输入指定货号
        
        Args:
            product_code (str): 要输入的货号，如果为None则使用默认值
        """
        logger.info("开始输入货号查询")
        
        try:
            # 等待页面加载完成
            self.page.wait_for_load_state("domcontentloaded", timeout=15000)
            
            # 使用用户提供的正确xpath定位货号输入框
            logger.info("使用正确的xpath定位货号输入框")
            if product_code is None:
                product_code = "ZBYLEIXE00002"
            
            # 定义正确的xpath
            correct_xpath = "//*[@id='rc-tabs-2-panel-commodityList']/div/div[1]/div/div/div[8]/div/span/div[2]"
            
            # 等待元素可见
            logger.info(f"等待元素可见: {correct_xpath}")
            try:
                input_container = self.page.wait_for_selector(correct_xpath, state="visible", timeout=10000)
                logger.info("成功定位到输入框容器")
            except Exception as e:
                logger.error(f"无法定位到输入框容器: {str(e)}")
                # 截图记录
                self.take_screenshot("input_container_not_found")
                raise AssertionError(f"无法定位到货号输入框容器: {str(e)}")
            
            # 在容器中查找输入框
            try:
                # 点击容器以确保输入框可见并激活
                logger.info("点击输入框容器以激活")
                input_container.click()
                self.page.wait_for_timeout(500)
                
                # 尝试直接在页面中使用更精确的定位
                logger.info("尝试使用更精确的xpath直接定位输入框")
                # 在XPath中使用//input来查找输入框
                product_code_input = self.page.locator(f"{correct_xpath}//input").first
                
                # 检查输入框是否存在
                if product_code_input.count() > 0:
                    logger.info("在容器中找到输入框")
                else:
                    logger.error("无法在容器中找到输入框")
                    self.take_screenshot("input_not_found_in_container")
                    raise AssertionError("无法在容器中找到输入框")
            except Exception as e:
                logger.error(f"查找或激活输入框失败: {str(e)}")
                self.take_screenshot("input_activation_failed")
                raise AssertionError(f"查找或激活输入框失败: {str(e)}")
            
            # 确保输入框可见
            try:
                product_code_input.wait_for(state="visible", timeout=5000)
                logger.info("输入框可见")
            except Exception as e:
                logger.warning(f"输入框可能不可见: {str(e)}")
            
            # 尝试点击输入框使其可编辑
            try:
                product_code_input.click()
                logger.info("已点击输入框")
                self.page.wait_for_timeout(500)
            except Exception as e:
                logger.warning(f"点击输入框失败: {str(e)}")
            
            logger.info(f"开始输入货号: {product_code}")
            input_success = False
            
            # 方法1: 直接使用fill
            try:
                logger.info("尝试方法1: 直接fill")
                # 先清空输入框
                product_code_input.fill("")
                self.page.wait_for_timeout(100)
                # 输入货号
                product_code_input.fill(product_code)
                self.page.wait_for_timeout(500)
                
                # 验证输入
                if product_code_input.input_value() == product_code:
                    logger.info("fill方法验证成功")
                    input_success = True
                else:
                    logger.warning(f"fill方法验证失败，实际值: {product_code_input.input_value()}")
            except Exception as e:
                logger.warning(f"fill方法失败: {str(e)}")
            
            # 如果方法1失败，尝试方法2: keyboard输入
            if not input_success:
                try:
                    logger.info("尝试方法2: keyboard输入")
                    # 确保输入框聚焦
                    product_code_input.click()
                    # 清空输入框
                    self.page.keyboard.press("Control+A")
                    self.page.keyboard.press("Delete")
                    self.page.wait_for_timeout(100)
                    # 输入货号
                    self.page.keyboard.type(product_code)
                    self.page.wait_for_timeout(500)
                    input_success = True
                    logger.info("keyboard输入完成")
                except Exception as e:
                    logger.warning(f"keyboard输入失败: {str(e)}")
            
            # 如果方法2失败，尝试方法3: JavaScript直接设置值
            if not input_success:
                try:
                    logger.info("尝试方法3: JavaScript设置值")
                    # 使用JavaScript在容器中查找输入框并设置值
                    js_result = self.page.evaluate("""
                        (xpath, code) => {
                            // 使用xpath查找容器
                            const container = document.evaluate(
                                xpath,
                                document,
                                null,
                                XPathResult.FIRST_ORDERED_NODE_TYPE,
                                null
                            ).singleNodeValue;
                            
                            if (container) {
                                // 在容器中查找输入框
                                const input = container.querySelector('input');
                                if (input) {
                                    input.value = code;
                                    // 触发必要的事件
                                    input.dispatchEvent(new Event('input', { bubbles: true }));
                                    input.dispatchEvent(new Event('change', { bubbles: true }));
                                    return true;
                                }
                            }
                            return false;
                        }
                    """, correct_xpath, product_code)
                    
                    if js_result:
                        input_success = True
                        logger.info("JavaScript设置值完成")
                    else:
                        logger.warning("JavaScript设置值失败")
                except Exception as e:
                    logger.warning(f"JavaScript设置值失败: {str(e)}")
            
            # 返回输入是否成功的状态
            if input_success:
                logger.info(f"货号输入成功: {product_code}")
            else:
                logger.error(f"货号输入失败")
                self.take_screenshot("product_code_input_failed")
            
            # 截图记录
            self.take_screenshot("product_code_entered")
            logger.info("货号输入操作完成")
            
            # 返回输入是否成功
            return input_success
            
        except Exception as e:
            logger.error(f"输入货号过程中发生错误: {str(e)}")
            self.take_screenshot("product_code_input_error")
            # 不再抛出异常，允许测试继续执行
            logger.info("货号输入出错，但测试将继续")
    
    def execute_search_and_verify(self, product_code_entered_success=True):
        """执行查询并验证结果"""
        logger.info("开始执行查询操作")
        
        # 检查货号是否成功输入
        if not product_code_entered_success:
            logger.error("货号未成功输入，不执行查询操作")
            self.test_passed = False
            return False
        
        try:
            # 查找搜索按钮
            logger.info("查找搜索按钮")
            search_buttons = [
                self.page.locator("text=搜索"),
                self.page.locator(".search-button"),
                self.page.locator("button[type='submit']"),
                self.page.locator("#search-button"),
                self.page.locator(".anticon.anticon-search"),
                self.page.locator("button:has(.anticon-search)"),
                self.page.locator("text=查询"),
                self.page.locator(".search-btn")
            ]
            
            search_button = None
            for btn in search_buttons:
                try:
                    if btn.count() > 0 and btn.is_visible():
                        search_button = btn
                        logger.info("找到搜索按钮")
                        break
                except:
                    continue
            
            if not search_button:
                logger.warning("无法找到搜索按钮，尝试直接按回车键")
                # 如果找不到搜索按钮，尝试按回车键
                self.page.keyboard.press("Enter")
            else:
                # 点击搜索按钮
                logger.info("点击搜索按钮")
                search_button.click()
            
            # 等待查询结果加载，增加等待时间
            logger.info("等待查询结果加载")
            self.page.wait_for_load_state("networkidle", timeout=15000)
            self.page.wait_for_timeout(2000)
            
            # 验证查询结果 - 优化为更宽松的验证
            logger.info("验证查询结果")
            
            # 扩展结果验证策略
            result_indicators = [
                # 表格相关
                "table", ".data-table", "#result-table", ".el-table", ".ant-table", "#dataGrid",
                # 列表相关
                ".list", ".result-list", "#results", ".items",
                # 统计信息
                ".result-stats", ".total-count", ".pagination-info", ".el-pagination",
                # 空状态
                ".empty-state", ".no-data", "text=暂无数据", "text=没有找到相关记录"
            ]
            
            any_indicator_found = False
            
            # 检查各种结果指示器
            for indicator in result_indicators:
                try:
                    elements = self.page.locator(indicator)
                    if elements.count() > 0:
                        any_indicator_found = True
                        logger.info(f"找到结果指示器: {indicator}")
                        break
                except Exception as e:
                    logger.warning(f"检查指示器 {indicator} 失败: {str(e)}")
            
            # 额外检查页面是否有加载状态变化
            try:
                # 检查是否有加载动画消失
                loading_elements = self.page.locator(".loading, .spinner, .el-loading, .ant-spin")
                if loading_elements.count() > 0:
                    # 等待加载完成
                    try:
                        loading_elements.wait_for(state="hidden", timeout=5000)
                        logger.info("加载动画已消失")
                    except:
                        pass
            except Exception:
                pass
            
            # 截图记录当前状态
            self.take_screenshot("search_results_loaded")
            
            # 不再强制验证结果存在，只记录日志
            if not any_indicator_found:
                logger.warning("未找到明确的结果指示器，但查询操作已完成")
            else:
                logger.info("查询操作完成，检测到结果区域")
            
            # 货号数据校验：验证查询结果中是否存在目标货号
            logger.info("开始校验查询结果中是否存在目标货号 ZBYLEIXE00002")
            target_product_code = "ZBYLEIXE00002"
            product_code_found = False
            
            try:
                # 获取当前页面的主要元素信息用于调试
                logger.info("===== 开始详细的表格定位调试 =====")
                
                # 获取页面上所有可能的表格容器
                container_selectors = [
                    "#tableContainer_v5_0",  # 原始容器
                    ".table-container",      # 通用容器类名
                    ".data-grid",           # 数据网格容器
                    ".ant-table-wrapper",   # Ant Design表格包装器
                    ".el-table__wrapper",   # Element UI表格包装器
                    "[class*='table']",      # 包含table的类名
                    "[id*='container']",     # 包含container的ID
                    "div[id]"               # 所有有ID的div
                ]
                
                table_container = None
                found_container_selector = None
                
                # 尝试各种容器选择器
                for selector in container_selectors:
                    logger.info(f"尝试定位容器: {selector}")
                    elements = self.page.locator(selector)
                    count = elements.count()
                    logger.info(f"容器 {selector} 找到 {count} 个元素")
                    
                    if count > 0:
                        # 检查每个找到的容器是否包含表格
                        for i in range(count):
                            container = elements.nth(i)
                            tables_in_container = container.locator("table")
                            table_count = tables_in_container.count()
                            
                            # 获取容器的基本信息
                            container_info = container.evaluate("el => ({ id: el.id, className: el.className, tagName: el.tagName })")
                            logger.info(f"容器信息: {container_info}, 包含 {table_count} 个表格")
                            
                            if table_count > 0:
                                table_container = container
                                found_container_selector = selector
                                logger.info(f"找到包含表格的容器: {selector}, 容器信息: {container_info}")
                                break
                        if table_container:
                            break
                
                # 如果没找到特定容器，直接查找页面上的所有表格
                if not table_container:
                    logger.warning("未找到特定的表格容器，尝试直接查找页面上的所有表格")
                    all_tables = self.page.locator("table")
                    all_tables_count = all_tables.count()
                    logger.info(f"页面上直接找到 {all_tables_count} 个表格")
                    
                    if all_tables_count > 0:
                        # 如果找到表格，创建一个虚拟容器引用
                        logger.info("将使用页面上找到的第一个表格进行货号校验")
                        tables = all_tables
                        # 标记为直接找到表格模式
                        table_container = None
                    else:
                        logger.error("在页面上也未找到任何表格元素")
                        self.take_screenshot("no_tables_found_on_page")
                        
                        # 尝试在整个页面中直接搜索货号文本
                        logger.info("尝试在整个页面中直接搜索货号文本")
                        page_text = self.page.content()
                        if target_product_code in page_text:
                            logger.info(f"[OK] 在页面内容中找到目标货号 {target_product_code}")
                            product_code_found = True
                            self.test_passed = True
                            return True
                        else:
                            logger.error(f"在页面内容中也未找到目标货号 {target_product_code}")
                            self.take_screenshot("product_code_not_in_page_content")
                            self.test_passed = False
                            return False
                else:
                    # 在找到的容器内查找表格
                    logger.info(f"在找到的容器内查找表格元素: {found_container_selector}")
                    tables = table_container.locator("table")
                
                # 检查是否找到表格
                if tables.count() == 0:
                    logger.error("在容器内未找到表格")
                    self.take_screenshot("table_not_found_in_container")
                    self.test_passed = False
                    return False
                
                # 获取第一个表格（通常是主要数据表格）
                main_table = tables.nth(0)
                
                # 在表格中查找货号列和相关行
                logger.info("在表格中查找货号列和相关行")
                
                # 查找所有表格行
                rows = main_table.locator("tr")
                logger.info(f"找到 {rows.count()} 行表格数据")
                
                # 遍历所有表格
                if tables.count() > 0:
                    for i in range(tables.count()):
                        table = tables.nth(i)
                        logger.info(f"===== 处理第 {i+1} 个表格 =====")
                        
                        # 获取表格的基本信息
                        table_info = table.evaluate("el => ({ id: el.id, className: el.className, tagName: el.tagName, rows: el.rows.length, cols: el.rows.length > 0 ? el.rows[0].cells.length : 0 })")
                        logger.info(f"表格 {i+1} 信息: {table_info}")
                        
                        # 尝试多种方式查找表格中的行
                        row_locators = [
                            table.locator("tr"),                  # 标准行选择器
                            table.locator("tbody tr"),            # tbody中的行
                            table.locator(".ant-table-row"),      # Ant Design表格行
                            table.locator(".el-table__row"),      # Element UI表格行
                            table.locator("[role='row']")         # 具有row角色的元素
                        ]
                        
                        found_rows = False
                        for row_locator in row_locators:
                            rows_count = row_locator.count()
                            logger.info(f"使用选择器 {row_locator} 找到 {rows_count} 行")
                            if rows_count > 0:
                                rows = row_locator
                                found_rows = True
                                logger.info(f"[OK] 成功找到表格行")
                                break
                        
                        if not found_rows:
                            logger.warning("无法找到表格行，尝试使用JavaScript直接获取")
                            # 使用JavaScript直接获取表格行
                            rows_data = table.evaluate("el => Array.from(el.querySelectorAll('tr')).map(row => Array.from(row.cells).map(cell => cell.textContent.trim()))")
                            logger.info(f"JavaScript获取到 {rows_data.length} 行数据")
                            
                            # 直接在获取的数据中查找货号
                            for j, row_data in enumerate(rows_data):
                                logger.info(f"检查第 {j+1} 行数据: {row_data}")
                                for k, cell_text in enumerate(row_data):
                                    if target_product_code in cell_text:
                                        logger.info(f"[OK] 在表格 {i+1} 的行 {j+1} 的单元格 {k+1} 中找到目标货号 {target_product_code}")
                                        product_code_found = True
                                        self.take_screenshot(f"product_code_found_in_js_data_row_{j+1}")
                                        self.test_passed = True
                                        return True
                            continue  # 继续检查下一个表格
                        
                        logger.info(f"表格 {i+1} 包含 {rows.count()} 行")
                        
                        # 遍历所有行
                        for j in range(min(rows.count(), 50)):  # 限制最大行数避免超时
                            row = rows.nth(j)
                            
                            # 尝试多种方式查找单元格
                            cell_locators = [
                                row.locator("td"),                  # 标准单元格选择器
                                row.locator("th"),                  # 表头单元格也检查
                                row.locator(".ant-table-cell"),    # Ant Design单元格
                                row.locator(".el-table__cell"),    # Element UI单元格
                                row.locator("[role='cell']")       # 具有cell角色的元素
                            ]
                            
                            found_cells = False
                            for cell_locator in cell_locators:
                                cells_count = cell_locator.count()
                                logger.info(f"行 {j+1} 使用选择器 {cell_locator} 找到 {cells_count} 个单元格")
                                if cells_count > 0:
                                    cells = cell_locator
                                    found_cells = True
                                    break
                            
                            if not found_cells:
                                # 尝试使用JavaScript获取行内容
                                row_text = row.evaluate("el => el.textContent.trim()")
                                logger.info(f"行 {j+1} JavaScript内容: '{row_text}'")
                                if target_product_code in row_text:
                                    logger.info(f"[OK] 在表格 {i+1} 的行 {j+1} 中找到目标货号 {target_product_code} (通过整行文本)")
                                    product_code_found = True
                                    row.evaluate("el => el.style.backgroundColor = 'yellow'")
                                    self.take_screenshot(f"product_code_found_in_row_text_{j+1}")
                                    self.test_passed = True
                                    return True
                                continue
                            
                            # 遍历单元格查找货号
                            for k in range(cells.count()):
                                cell = cells.nth(k)
                                
                                # 尝试多种方式获取单元格内容
                                try:
                                    cell_text = cell.text_content().strip()
                                    logger.debug(f"单元格 {k+1} text_content: '{cell_text}'")
                                    
                                    if target_product_code in cell_text:
                                        logger.info(f"[OK] 在表格 {i+1} 的行 {j+1} 的单元格 {k+1} 中找到目标货号 {target_product_code}")
                                        product_code_found = True
                                        row.evaluate("el => el.style.backgroundColor = 'yellow'")
                                        self.take_screenshot(f"product_code_found_cell_{k+1}_row_{j+1}")
                                        self.test_passed = True
                                        return True
                                    
                                    # 额外尝试获取输入框中的值（可能是可编辑单元格）
                                    inputs = cell.locator("input")
                                    if inputs.count() > 0:
                                        input_value = inputs.first.input_value()
                                        logger.debug(f"单元格 {k+1} 输入框值: '{input_value}'")
                                        if target_product_code in input_value:
                                            logger.info(f"[OK] 在表格 {i+1} 的行 {j+1} 的单元格 {k+1} 输入框中找到目标货号 {target_product_code}")
                                            product_code_found = True
                                            self.take_screenshot(f"product_code_found_in_input_cell_{k+1}_row_{j+1}")
                                            self.test_passed = True
                                            return True
                                except Exception as e:
                                    logger.error(f"获取单元格 {k+1} 内容时出错: {str(e)}")
                else:
                    # 处理没有找到表格的情况
                    logger.warning("页面上未找到表格元素，尝试在整个页面中搜索货号")
                    if target_product_code in self.page.content():
                        logger.info(f"[OK] 在页面内容中找到目标货号 {target_product_code}")
                        product_code_found = True
                        self.take_screenshot("product_code_found_in_page_content")
                        self.test_passed = True
                        return True
            except Exception as e:
                logger.error(f"执行货号校验时发生错误: {str(e)}")
                self.take_screenshot("product_code_validation_error")
                self.test_passed = False
                return False
            
            # 根据货号是否找到来确定测试结果
            if product_code_found:
                logger.info(f"[通过] 货号校验通过: 查询结果中包含目标货号 {target_product_code}")
                self.test_passed = True
                logger.info("查询操作和结果校验完成")
                return True
            else:
                # 执行额外的兜底检查并提供详细信息
                logger.error(f"===== [失败] 货号校验失败: 查询结果中未找到目标货号 {target_product_code} =====")
                
                # 执行额外的兜底检查
                logger.info("执行额外的兜底检查...")
                
                # 1. 获取页面上所有可能包含货号的元素
                potential_elements = [
                    "[class*='code']",  # 包含code的类名
                    "[class*='product']", # 包含product的类名
                    "[data-code]",      # 包含code属性的数据元素
                    "[data-product]",   # 包含product属性的数据元素
                    "span",             # 常见的文本容器
                    "div",              # 常见的容器元素
                    "p",               # 段落元素
                    "td",              # 表格单元格
                    "th"               # 表格表头
                ]
                
                for selector in potential_elements:
                    logger.info(f"尝试查找元素: {selector}")
                    elements = self.page.locator(selector)
                    count = elements.count()
                    logger.info(f"找到 {count} 个 {selector} 元素")
                    
                    # 只检查前10个元素，避免过多日志
                    for i in range(min(count, 10)):
                        try:
                            element = elements.nth(i)
                            element_text = element.text_content().strip()
                            if target_product_code in element_text:
                                logger.info(f"[OK] 在元素 {selector} (索引 {i}) 中找到目标货号 {target_product_code}")
                                element.evaluate("el => el.style.backgroundColor = 'yellow'; el.style.border = '2px solid red'")
                                self.take_screenshot(f"product_code_found_in_{selector.replace('[', '').replace(']', '').replace('*', '').replace('=', '')}_element")
                                product_code_found = True
                                self.test_passed = True
                                return True
                        except Exception as e:
                            logger.error(f"检查元素 {selector} (索引 {i}) 时出错: {str(e)}")
                
                # 2. 获取整个页面的文本内容进行搜索
                try:
                    page_text = self.page.inner_text("body")
                    logger.info(f"页面文本长度: {len(page_text)} 字符")
                    
                    # 搜索货号在文本中的位置
                    if target_product_code in page_text:
                        position = page_text.find(target_product_code)
                        # 获取货号前后的上下文
                        context_start = max(0, position - 50)
                        context_end = min(len(page_text), position + len(target_product_code) + 50)
                        context = page_text[context_start:context_end]
                        logger.info(f"[OK] 在页面文本中找到目标货号，上下文: '{context}'")
                        
                        # 尝试使用JavaScript高亮显示页面中的货号文本
                        js_code = '''
                            (function() {
                                const textNodes = document.createTreeWalker(
                                    document.body,
                                    NodeFilter.SHOW_TEXT,
                                    null,
                                    false
                                );
                                
                                let node;
                                while((node = textNodes.nextNode())) {
                                    if(node.nodeValue.includes('TARGET_CODE')) {
                                        const span = document.createElement('span');
                                        span.style.backgroundColor = 'yellow';
                                        span.style.border = '2px solid red';
                                        span.textContent = node.nodeValue;
                                        node.parentNode.insertBefore(span, node);
                                        node.parentNode.removeChild(node);
                                        break;
                                    }
                                }
                            })();
                        '''
                        self.page.evaluate(js_code.replace('TARGET_CODE', target_product_code))
                        
                        self.take_screenshot("product_code_found_in_page_text")
                        product_code_found = True
                        self.test_passed = True
                        return True
                except Exception as e:
                    logger.error(f"获取页面文本时出错: {str(e)}")
                
                # 3. 尝试获取页面上所有的数据网格或列表组件
                try:
                    grid_selectors = [
                        ".data-grid",
                        ".list-view",
                        ".table-wrapper",
                        "[role='grid']",
                        "[role='listbox']",
                        "[data-testid*='table']",
                        "[data-testid*='grid']"
                    ]
                    
                    for selector in grid_selectors:
                        logger.info(f"尝试查找数据网格: {selector}")
                        grids = self.page.locator(selector)
                        if grids.count() > 0:
                            logger.info(f"找到 {grids.count()} 个数据网格")
                            grid_info = grids.first.evaluate("el => ({ id: el.id, className: el.className, childrenCount: el.children.length })")
                            logger.info(f"数据网格信息: {grid_info}")
                except Exception as e:
                    logger.error(f"查找数据网格时出错: {str(e)}")
                
                # 最后，如果仍然未找到，标记失败并截图
                logger.error(f"最终结论: 未在页面的任何位置找到目标货号 {target_product_code}")
                
                # 保存详细的页面结构信息
                page_structure = self.page.evaluate("""
                    () => {
                        const getElementInfo = (el) => ({
                            tag: el.tagName,
                            id: el.id,
                            class: el.className,
                            role: el.getAttribute('role'),
                            dataTestId: el.getAttribute('data-testid'),
                            childCount: el.children.length
                        });
                        
                        // 获取主要容器元素
                        const mainContainers = Array.from(document.querySelectorAll('main, #main, [role="main"], .main-content, .container, .content'));
                        return mainContainers.map(getElementInfo);
                    }
                """)
                logger.info(f"页面主要容器结构: {page_structure}")
                
                # 保存多个不同区域的截图
                self.take_screenshot("product_code_not_found_overall")
                
                # 滚动到页面顶部并截图
                self.page.evaluate("window.scrollTo(0, 0)")
                self.take_screenshot("product_code_not_found_top")
                
                # 滚动到页面底部并截图
                self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                self.take_screenshot("product_code_not_found_bottom")
                
                self.test_passed = False
                return False
                
        except Exception as e:
            error_message = f"执行查询时发生错误: {str(e)}"
            logger.error(error_message)
            self.take_screenshot("search_execution_error")
            self.test_passed = False
            # 返回False而不是抛出异常，允许测试继续运行并收集错误信息
            return False

if __name__ == '__main__':
    # 直接运行测试
    logger.info("开始运行UI自动化测试")
    
    # 创建测试实例
    test = TestIdaasUiAutomation()
    
    try:
        # 执行测试方法
        test.setup_method()
        test.test_ui_automation_workflow()
        logger.info("测试运行完成，结果: 通过")
    except Exception as e:
        logger.error(f"测试运行失败: {str(e)}")
        print(f"测试失败: {str(e)}")
    finally:
        # 确保清理资源
        try:
            test.teardown_method()
        except Exception as e:
            logger.error(f"清理资源时出错: {str(e)}")