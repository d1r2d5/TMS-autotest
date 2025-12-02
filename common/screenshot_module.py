import os
import logging
from datetime import datetime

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

class Screenshot:
    """截图类，提供页面截图功能"""
    
    def __init__(self, page, screenshot_dir=None):
        """
        初始化截图类
        
        Args:
            page: Playwright page对象
            screenshot_dir: 截图保存目录，如果为None则使用默认目录
        """
        self.page = page
        if screenshot_dir is None:
            self.screenshot_dir = os.path.join(os.getcwd(), 'screenshots')
        else:
            self.screenshot_dir = screenshot_dir
        
        # 确保截图目录存在
        os.makedirs(self.screenshot_dir, exist_ok=True)
        
        # 存储截图列表
        self.screenshots = []
    
    def take_screenshot(self, step_name, save_for_report=True):
        """
        拍摄当前页面截图并保存
        
        Args:
            step_name: 步骤名称，用于截图文件名
            save_for_report: 是否将截图保存到报告截图列表中
        
        Returns:
            截图文件路径
        """
        try:
            # 生成带时间戳的文件名
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            # 确保文件名安全
            safe_step_name = "".join([c for c in step_name if c.isalpha() or c.isdigit() or c == '_' or c == '-']).rstrip()
            filename = f'step_{safe_step_name}_{timestamp}.png'
            filepath = os.path.join(self.screenshot_dir, filename)
            
            # 执行截图
            self.page.screenshot(path=filepath)
            logger.info(f"截图已保存: {filepath}")
            
            # 获取相对路径
            relative_path = os.path.relpath(filepath)
            
            # 如果需要保存到报告截图列表，只保存文件名而非完整路径
            if save_for_report:
                self.screenshots.append(filename)
            
            return relative_path
            
        except Exception as e:
            logger.error(f"截图失败: {str(e)}")
            return None
    
    def get_screenshots(self):
        """
        获取所有保存的截图路径列表
        
        Returns:
            截图路径列表，每个元素为字典格式，包含filename键
        """
        # 返回列表格式，确保与报告生成器的期望格式兼容
        # 使用filename键而不是path键，以匹配报告生成器的期望格式
        return [{'filename': path} for path in self.screenshots] if self.screenshots else []

# 保留旧类名作为别名，兼容现有测试用例
ScreenshotManager = Screenshot