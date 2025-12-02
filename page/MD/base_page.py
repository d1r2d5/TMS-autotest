import os
import logging
from datetime import datetime
from common.report_generator import ReportGenerator
from common.login_module import LoginManager
from common.screenshot_module import ScreenshotManager

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class BasePage:
    def __init__(self, page):
        self.page = page
        self.screenshot_manager = None
        self.login_manager = None
        self.test_steps = []
        self.start_time = None
        self.end_time = None
        self.test_passed = False
        self.commodity_code = None
        
    def _init_managers(self, screenshots_dir=None):
        """初始化各种管理器"""
        # 初始化LoginManager
        self.login_manager = LoginManager(self.page, screenshots_dir)
        
        # 初始化ScreenshotManager
        if screenshots_dir is None:
            screenshots_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'screenshots')
        os.makedirs(screenshots_dir, exist_ok=True)
        self.screenshot_manager = ScreenshotManager(self.page, screenshots_dir)
    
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
    
    def end_step(self, step_name, status="success", message=None):
        """记录测试步骤结束"""
        logger.info(f"结束步骤: {step_name}, 状态: {status}")
        # 查找对应的步骤并更新信息
        for step in self.test_steps:
            if step['name'] == step_name and step['status'] == 'running':
                step['end_time'] = datetime.now()
                step['duration'] = (step['end_time'] - step['start_time']).total_seconds() * 1000  # 毫秒
                step['status'] = status
                if message:
                    step['message'] = message
                break
    
    def generate_simple_html_report(self):
        """生成符合要求格式的HTML测试报告"""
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
        
    def login(self, username="luowenzhuo", password="mUM!LiG2"):
        """登录系统"""
        step_name = "登录系统"
        self.start_step(step_name)
        
        try:
            # 使用登录管理器进行登录
            login_success = self.login_manager.login()
            
            if login_success:
                logger.info("登录成功")
                self.take_screenshot(step_name)
                self.end_step(step_name, "success")
                return True
            else:
                logger.error("登录失败")
                self.take_screenshot(f"{step_name}_failed")
                self.end_step(step_name, "failed")
                return False
                
        except Exception as e:
            logger.error(f"登录过程中发生错误: {str(e)}")
            self.take_screenshot(f"{step_name}_error")
            self.end_step(step_name, "failed")
            return False
    
    def open_main_data_menu(self):
        """打开主数据菜单"""
        step_name = "打开主数据菜单"
        self.start_step(step_name)
        
        try:
            # 等待页面加载完成
            self.page.wait_for_load_state("domcontentloaded", timeout=15000)
            
            # 查找主数据菜单按钮
            main_data_selectors = [
                "//span[contains(text(), '主数据')]",
                "//a[contains(text(), '主数据')]",
                "//div[contains(text(), '主数据')]",
                "//*[contains(@class, 'main-data')]",
                "//*[contains(@id, 'main-data')]"
            ]
            
            main_data_element = None
            for selector in main_data_selectors:
                try:
                    element = self.page.locator(selector)
                    if element.count() > 0 and element.is_visible():
                        main_data_element = element
                        logger.info(f"找到主数据菜单: {selector}")
                        break
                except:
                    continue
            
            if main_data_element:
                main_data_element.click()
                logger.info("点击主数据菜单成功")
                self.page.wait_for_timeout(2000)  # 等待菜单展开
                self.take_screenshot(step_name)
                self.end_step(step_name, "success")
                return True
            else:
                logger.error("未找到主数据菜单")
                self.take_screenshot(f"{step_name}_failed")
                self.end_step(step_name, "failed")
                return False
                
        except Exception as e:
            logger.error(f"打开主数据菜单失败: {str(e)}")
            self.take_screenshot(f"{step_name}_error")
            self.end_step(step_name, "failed")
            return False
    
    def navigate_to_commodity_list(self):
        """进入商品列表页面"""
        step_name = "进入商品列表页面"
        self.start_step(step_name)
        
        try:
            # 查找商品列表链接
            commodity_list_selectors = [
                "//span[contains(text(), '商品列表')]",
                "//a[contains(text(), '商品列表')]",
                "//div[contains(text(), '商品列表')]",
                "//*[contains(@class, 'commodity-list')]",
                "//*[contains(@id, 'commodity-list')]"
            ]
            
            commodity_list_element = None
            for selector in commodity_list_selectors:
                try:
                    element = self.page.locator(selector)
                    if element.count() > 0 and element.is_visible():
                        commodity_list_element = element
                        logger.info(f"找到商品列表链接: {selector}")
                        break
                except:
                    continue
            
            if commodity_list_element:
                commodity_list_element.click()
                logger.info("点击商品列表链接成功")
                self.page.wait_for_timeout(3000)  # 等待页面加载
                self.take_screenshot(step_name)
                self.end_step(step_name, "success")
                return True
            else:
                logger.error("未找到商品列表链接")
                self.take_screenshot(f"{step_name}_failed")
                self.end_step(step_name, "failed")
                return False
                
        except Exception as e:
            logger.error(f"进入商品列表页面失败: {str(e)}")
            self.take_screenshot(f"{step_name}_error")
            self.end_step(step_name, "failed")
            return False
    
    def execute_search(self):
        """执行查询"""
        step_name = "执行查询"
        self.start_step(step_name)
        
        try:
            # 查找搜索按钮
            logger.info("查找搜索按钮")
            search_buttons = [
                # 包含特定SVG path的查询按钮
                self.page.locator("button:has(svg path[d='M909.6 854.5L649.9 594.8C690.2 542.7 712 479 712 412c0-80.2-31.3-155.4-87.9-212.1-56.6-56.7-132-87.9-212.1-87.9s-155.5 31.3-212.1 87.9C143.2 256.5 112 331.8 112 412c0 80.1 31.3 155.5 87.9 212.1C256.5 680.8 331.8 712 412 712c67 0 130.6-21.8 182.7-62l259.7 259.6a8.2 8.2 0 0011.6 0l43.6-43.5a8.2 8.2 0 000-11.6zM570.4 570.4C528 612.7 471.8 636 412 636s-116-23.3-158.4-65.6C211.3 528 188 471.8 188 412s23.3-116.1 65.6-158.4C296 211.3 352.2 188 412 188s116.1 23.2 158.4 65.6S636 352.2 636 412s-23.3 116.1-65.6 158.4z'])"),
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
                self.page.keyboard.press("Enter")
                logger.info("已按回车键执行查询")
            else:
                search_button.click()
                logger.info("点击搜索按钮成功")
            
            # 等待查询结果加载
            self.page.wait_for_timeout(3000)
            self.take_screenshot(step_name)
            self.end_step(step_name, "success")
            return True
            
        except Exception as e:
            logger.error(f"执行查询失败: {str(e)}")
            self.take_screenshot(f"{step_name}_error")
            self.end_step(step_name, "failed")
            return False
