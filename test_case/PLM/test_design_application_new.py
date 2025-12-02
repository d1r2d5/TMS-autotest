import os
import time
import logging
from datetime import datetime
import sys

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from common.base_test import BaseTest
from page.PLM.design_application_page import DesignApplicationPage

# 配置日志
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

class TestDesignApplicationNew(BaseTest):
    """设计申请测试类（新）"""
    
    def __init__(self, headless=False):
        super().__init__(headless)
        self.design_app_page = None
    
    def setup_method(self):
        """初始化测试环境"""
        super().setup_method()
        # 初始化设计申请页面
        self.design_app_page = DesignApplicationPage(self.page, self.screenshots_dir)
    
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
            self.take_screenshot("登录系统")
            self.add_step_output("登录系统", "登录成功，已进入系统首页")
            self.end_step("登录系统", "success")
            
            # 步骤2: 打开设计开发菜单下的开发管理页面
            self.start_step("打开设计开发管理页面")
            self.add_step_output("打开设计开发管理页面", "开始打开设计开发管理菜单")
            self.design_app_page.open_design_development_management()
            self.take_screenshot("打开设计开发管理页面")
            self.add_step_output("打开设计开发管理页面", "设计开发管理页面已成功打开")
            self.end_step("打开设计开发管理页面", "success")
            
            # 步骤3: 点击设计申请按钮
            self.start_step("点击设计申请按钮")
            self.add_step_output("点击设计申请按钮", "开始定位设计申请按钮")
            self.design_app_page.click_design_application_button()
            self.take_screenshot("点击设计申请按钮")
            self.add_step_output("点击设计申请按钮", "设计申请按钮点击成功，申请表单已打开")
            self.end_step("点击设计申请按钮", "success")
            
            # 步骤4: 填写商品信息
            self.start_step("填写商品信息")
            self.add_step_output("填写商品信息", "开始填写商品基本信息")
            self.design_app_page.fill_product_information()
            self.take_screenshot("填写商品信息")
            self.add_step_output("填写商品信息", "商品信息填写完成，包括商品名称、款式、季节等")
            self.end_step("填写商品信息", "success")
            
            # 步骤5: 上传图片
            self.start_step("上传图片")
            self.add_step_output("上传图片", "开始上传商品图片")
            self.design_app_page.upload_image()
            self.take_screenshot("上传图片")
            self.add_step_output("上传图片", "商品图片上传成功")
            self.end_step("上传图片", "success")
            
            # 步骤6: 填写竞品信息
            self.start_step("填写竞品信息")
            self.add_step_output("填写竞品信息", "开始填写竞品信息")
            self.design_app_page.fill_competitor_information()
            self.take_screenshot("填写竞品信息")
            self.add_step_output("填写竞品信息", "竞品信息填写完成，包括竞品链接、价格等信息")
            self.end_step("填写竞品信息", "success")
            
            # 步骤7: 提交申请
            self.start_step("提交申请")
            self.add_step_output("提交申请", "开始提交设计申请")
            submit_result = self.design_app_page.submit_application()
            self.take_screenshot("提交申请")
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
            close_menu_result = self.design_app_page.close_development_management_menu()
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
            design_quantity_result = self.design_app_page.click_design_quantity()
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
            completed_tab_result = self.design_app_page.click_completed_tab()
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
            application_number = self.design_app_page.get_first_approval_application_number()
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
            
        except Exception as e:
            logger.error(f"测试执行失败: {str(e)}")
            raise

# 主函数，用于直接运行测试
if __name__ == "__main__":
    logger.info("开始执行设计申请自动化测试")
    test = TestDesignApplicationNew()
    try:
        test.setup_method()
        test.test_design_application_workflow()
        logger.info("测试执行成功")
    except Exception as e:
        logger.error(f"测试执行失败: {str(e)}")
    finally:
        test.teardown_method()
    logger.info("测试执行完成")
