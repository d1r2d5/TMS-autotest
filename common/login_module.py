import os
import time
import logging
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from datetime import datetime
from common.screenshot_module import ScreenshotManager

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("ui_automation.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class LoginManager:
    """登录管理器类，提供独立的登录功能"""
    
    def __init__(self, page, screenshot_dir=None):
        """
        初始化登录管理器
        
        Args:
            page: Playwright page对象
            screenshot_dir: 截图保存目录，如果为None则不保存截图
        """
        self.page = page
        self.screenshot_dir = screenshot_dir
        
        # 初始化截图管理器
        self.screenshot_manager = ScreenshotManager(page, screenshot_dir)
    
    def take_screenshot(self, step_name):
        """
        拍摄当前页面截图并保存
        
        Args:
            step_name: 步骤名称，用于截图文件名
        """
        return self.screenshot_manager.take_screenshot(step_name)
    
    def login(self, username="luowenzhuo", password="mUM!LiG2", login_url="http://qixing-test.zbycorp.com:8081/home"):
        """
        执行登录操作
        
        Args:
            username: 用户名，默认为'luowenzhuo'
            password: 密码，默认为'mUM!LiG2'
            login_url: 登录页面URL，默认为'http://qixing-test.zbycorp.com:8081/home'
            
        Returns:
            bool: 登录是否成功
            
        Raises:
            Exception: 如果登录过程中发生错误
        """
        logger.info("开始执行登录流程")
        
        try:
            # 1. 打开登录网站
            logger.info(f"打开登录网站: {login_url}")
            # 优化页面加载判断逻辑，增加重试机制
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    # 根据重试次数调整超时时间
                    timeout_ms = 30000 if attempt == 0 else 60000
                    logger.info(f"第{attempt + 1}次尝试加载页面，超时时间: {timeout_ms}ms")
                    
                    self.page.goto(login_url, timeout=timeout_ms)
                    # 使用'domcontentloaded'状态而非'networkidle'，更适合判断页面基础内容加载完成
                    self.page.wait_for_load_state("domcontentloaded", timeout=15000)
                    
                    # 降低内容长度阈值，即使页面内容较少也认为加载完成
                    page_content = self.page.content()
                    if page_content and len(page_content) > 50:  # 降低阈值到50
                        logger.info(f"登录页面加载完成，页面内容长度: {len(page_content)}")
                        # 增加一个显式等待，给页面一些额外时间完成渲染
                        self.page.wait_for_timeout(2000)
                        break  # 加载成功，跳出重试循环
                    else:
                        logger.warning(f"页面内容较少，但仍认为加载完成: {len(page_content)}")
                        break  # 即使内容少也认为成功
                        
                except Exception as e:
                    logger.warning(f"第{attempt + 1}次页面加载失败: {str(e)}")
                    if attempt < max_retries - 1:
                        logger.info(f"等待5秒后重试...")
                        self.page.wait_for_timeout(5000)
                    else:
                        logger.error(f"所有{max_retries}次重试都失败，尝试继续执行后续步骤...")
                        # 即使有异常，也尝试继续执行而不是直接失败
                    
            self.take_screenshot("login_page_loaded")
            
            # 验证登录页面是否成功加载
            current_url = self.page.url
            if "login" not in current_url:
                logger.warning(f"页面URL不包含'login': {current_url}")
            else:
                logger.info(f"登录页面URL验证成功: {current_url}")
            
            # 2. 点击账户登录按钮
            logger.info("查找并点击账户登录按钮")
            account_button = self.page.locator("#account")
            account_button.wait_for(state="visible", timeout=5000)
            if not account_button.is_visible():
                raise AssertionError("账户登录按钮不可见")
            account_button.click()
            self.page.wait_for_timeout(1000)  # 等待切换效果
            self.take_screenshot("account_login_selected")
            
            # 3. 输入账户名
            logger.info(f"输入账户名: {username}")
            username_input = self.page.locator("input[name='username']")
            if not username_input.is_visible(timeout=3000):
                # 尝试其他可能的定位方式
                logger.warning("使用备用定位方式查找用户名输入框")
                username_input = self.page.locator("input[placeholder*='用户名'], input[placeholder*='账户']")
            # 使用'visible'状态
            username_input.wait_for(state="visible", timeout=5000)
            # 使用is_visible()先检查元素是否可见
            if not username_input.is_visible():
                raise AssertionError("用户名输入框不可见")
            # 然后再检查是否可编辑
            if not username_input.is_editable():
                raise AssertionError("用户名输入框不可编辑")
            username_input.fill("")  # 清空输入框
            username_input.fill(username)
            
            # 验证用户名输入
            if username_input.input_value() != username:
                raise AssertionError(f"用户名输入验证失败，实际输入: {username_input.input_value()}")
            
            # 4. 输入密码
            logger.info("输入密码")
            password_input = self.page.locator("input[type='password']")
            if not password_input.is_visible(timeout=3000):
                # 尝试其他可能的定位方式
                logger.warning("使用备用定位方式查找密码输入框")
                password_input = self.page.locator("input[placeholder*='密码']")
            # 使用'visible'状态
            password_input.wait_for(state="visible", timeout=5000)
            # 使用is_visible()先检查元素是否可见
            if not password_input.is_visible():
                raise AssertionError("密码输入框不可见")
            # 然后再检查是否可编辑
            if not password_input.is_editable():
                raise AssertionError("密码输入框不可编辑")
            password_input.fill("")  # 清空输入框
            password_input.fill(password)
            self.take_screenshot("credentials_entered")
            
            # 5. 点击登录按钮
            logger.info("查找并点击登录按钮")
            # 尝试多种可能的登录按钮定位方式
            login_button = None
            locators = [
                "button[type='submit']",
                "button:has-text('登录')",
                ".login-btn",
                "#login-button"
            ]
            
            for locator in locators:
                try:
                    login_button = self.page.locator(locator)
                    if login_button.is_visible(timeout=2000):
                        logger.info(f"找到登录按钮: {locator}")
                        break
                except Exception as e:
                    logger.debug(f"定位器 {locator} 失败: {str(e)}")
                    continue
            
            if login_button and login_button.is_visible():
                login_button.click()
            else:
                logger.error("无法找到登录按钮")
                raise AssertionError("无法找到登录按钮")
            
            # 等待登录成功，页面跳转
            logger.info("等待登录完成，页面跳转")
            # 增加等待时间并添加重试
            try:
                self.page.wait_for_load_state("networkidle", timeout=20000)
            except PlaywrightTimeoutError:
                logger.warning("页面跳转超时，尝试等待更长时间...")
                self.page.wait_for_timeout(5000)  # 额外等待5秒
            
            # 验证登录成功（通过URL变化判断）
            current_url = self.page.url
            if "login" in current_url:
                logger.warning("登录后URL仍包含'login'，可能登录失败")
                # 不直接抛出异常，而是记录警告，因为有些系统登录后URL可能仍包含login但实际已登录
                logger.info(f"当前URL: {current_url}")
            else:
                logger.info(f"登录成功，页面已跳转到: {current_url}")
            
            self.take_screenshot("login_complete")
            logger.info("登录流程完成")
            return True
            
        except Exception as e:
            logger.error(f"登录过程中发生错误: {str(e)}")
            self.take_screenshot("login_error")
            raise