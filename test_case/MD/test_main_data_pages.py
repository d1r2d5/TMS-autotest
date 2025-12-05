import os
import sys
import logging
import multiprocessing
from playwright.sync_api import sync_playwright
from datetime import datetime, timedelta
from multiprocessing import Manager

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# 配置日志
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# 创建文件处理器
file_handler = logging.FileHandler('log/main_data_pages.log', encoding='utf-8')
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

def run_browser_test(menu_items_chunk, process_id, return_dict):
    """单个浏览器进程执行的测试逻辑"""
    logger.info(f"进程 {process_id} 开始执行测试，负责 {len(menu_items_chunk)} 个菜单项")
    
    # 初始化实例变量
    playwright = None
    browser = None
    page = None
    commodity_page = None
    sku_skc_page = None
    
    try:
        # 创建Playwright浏览器实例
        playwright = sync_playwright().start()
        browser = playwright.chromium.launch(headless=False)
        page = browser.new_page()
        
        # 初始化页面对象
        commodity_page = CommodityPage(page)
        sku_skc_page = SkuSkcPage(page)
        
        # 初始化管理器
        commodity_page._init_managers()
        sku_skc_page._init_managers()
        
        # 登录系统
        logger.info(f"进程 {process_id} 登录系统")
        login_success = commodity_page.login()
        if not login_success:
            logger.error(f"进程 {process_id} 登录失败")
            return_dict[process_id] = {
                'test_steps': [],
                'screenshots': [],
                'success': False
            }
            return
        
        # 打开主数据菜单
        logger.info(f"进程 {process_id} 打开主数据菜单")
        menu_success = commodity_page.open_main_data_menu()
        if not menu_success:
            logger.error(f"进程 {process_id} 打开主数据菜单失败")
            return_dict[process_id] = {
                'test_steps': [],
                'screenshots': [],
                'success': False
            }
            return
        
        page.wait_for_timeout(3000)  # 等待菜单完全展开
        
        # 创建测试处理器实例
        test_handler = TestMainDataPages()
        test_handler.page = page
        test_handler.commodity_page = commodity_page
        test_handler.sku_skc_page = sku_skc_page
        
        # 执行分配的菜单项测试
        for i, menu_item_text in enumerate(menu_items_chunk):
            try:
                logger.info(f"进程 {process_id} 测试菜单项 {i+1}/{len(menu_items_chunk)}: {menu_item_text}")
                
                # 查找菜单项元素
                # 重新获取所有链接元素，确保菜单项可见
                link_elements = page.get_by_role("link").all()
                menu_element = None
                
                for element in link_elements:
                    if element.is_visible():
                        text = element.text_content().strip()
                        if text == menu_item_text:
                            menu_element = element
                            break
                
                if not menu_element:
                    # 尝试查找可点击元素
                    clickable_elements = page.get_by_role("button").all() + page.locator("*[class*='menu-item']").all()
                    for element in clickable_elements:
                        if element.is_visible():
                            text = element.text_content().strip()
                            if text == menu_item_text:
                                menu_element = element
                                break
                
                if not menu_element:
                    logger.error(f"进程 {process_id} 未找到菜单项: {menu_item_text}")
                    # 记录失败步骤
                    commodity_page.start_step(f"查找菜单项 {menu_item_text}")
                    commodity_page.end_step(f"查找菜单项 {menu_item_text}", "failed", f"未找到菜单项: {menu_item_text}")
                    continue
                
                # 进入子菜单页面
                step_name = f"进入{menu_item_text}页面"
                commodity_page.start_step(step_name)
                menu_element.click()
                page.wait_for_timeout(3000)  # 等待页面加载
                commodity_page.take_screenshot(step_name)
                commodity_page.end_step(step_name, "success")
                
                # 处理时间选择器
                step_name = f"处理{menu_item_text}时间选择器"
                commodity_page.start_step(step_name)
                has_date_picker = test_handler.handle_date_picker(commodity_page)
                commodity_page.take_screenshot(step_name)
                commodity_page.end_step(step_name, "success")
                
                # 执行查询
                step_name = f"执行{menu_item_text}查询"
                commodity_page.start_step(step_name)
                search_success = commodity_page.execute_search()
                commodity_page.take_screenshot(step_name)
                commodity_page.end_step(step_name, "success" if search_success else "failed")
                
                # 重新打开主数据菜单，准备下一个测试
                step_name = "返回主数据菜单"
                commodity_page.start_step(step_name)
                commodity_page.open_main_data_menu()
                page.wait_for_timeout(2000)
                commodity_page.take_screenshot(step_name)
                commodity_page.end_step(step_name, "success")
                
            except Exception as e:
                logger.error(f"进程 {process_id} 测试菜单项 {menu_item_text} 失败: {str(e)}")
                # 记录异常步骤
                step_name = f"{menu_item_text}测试异常"
                commodity_page.start_step(step_name)
                commodity_page.take_screenshot(f"{menu_item_text}_error")
                commodity_page.end_step(step_name, "failed", f"测试异常: {str(e)}")
                continue
    
    finally:
        # 收集测试结果
        test_results = {
            'test_steps': commodity_page.test_steps if 'commodity_page' in locals() and commodity_page else [],
            'screenshots': commodity_page.screenshot_manager.get_screenshots() if 'commodity_page' in locals() and commodity_page else [],
            'success': all(step['status'] == 'success' for step in commodity_page.test_steps) if 'commodity_page' in locals() and commodity_page else False
        }
        
        # 将结果存入共享字典
        return_dict[process_id] = test_results
        
        # 清理资源
        if browser:
            browser.close()
        if playwright:
            playwright.stop()
        
        logger.info(f"进程 {process_id} 测试结束")

class TestMainDataPages:
    def __init__(self):
        """初始化测试处理器"""
        self.playwright = None
        self.browser = None
        self.page = None
        self.commodity_page = None
        self.sku_skc_page = None
    
    def handle_date_picker(self, page_object):
        """处理时间选择器，使用精确的Playwright定位方式"""
        try:
            logger.info("开始处理时间选择器")
            
            page = page_object.page
            
            # 1. 查找开始时间选择器
            logger.info("查找开始时间选择器")
            try:
                # 使用get_by_role查找开始时间输入框
                start_date_input = page.get_by_role("textbox", name=lambda name: name and "开始" in name and ("时间" in name or "日期" in name))
                
                if start_date_input.count() > 0 and start_date_input.is_visible():
                    logger.info("找到开始时间选择器，准备点击")
                    start_date_input.click()
                    page.wait_for_timeout(1500)
                    
                    # 点击日期选择器中的特定日期
                    # 使用类似"-12-04"的格式查找今天或特定日期
                    today = datetime.now().strftime("-%m-%d")
                    start_date_element = page.get_by_title(today)
                    if start_date_element.count() > 0:
                        start_date_element.click()
                        page.wait_for_timeout(1000)
                        logger.info("成功选择开始日期")
            except Exception as e:
                logger.debug(f"处理开始时间选择器失败: {str(e)}")
            
            # 2. 查找结束时间选择器
            logger.info("查找结束时间选择器")
            try:
                # 使用get_by_role查找结束时间输入框
                end_date_input = page.get_by_role("textbox", name=lambda name: name and "结束" in name and ("时间" in name or "日期" in name))
                
                if end_date_input.count() > 0 and end_date_input.is_visible():
                    logger.info("找到结束时间选择器，准备点击")
                    end_date_input.click()
                    page.wait_for_timeout(1500)
                    
                    # 选择结束日期（例如当前日期后24天）
                    end_date = (datetime.now() + timedelta(days=24)).strftime("-%m-%d")
                    end_date_element = page.get_by_title(end_date)
                    if end_date_element.count() > 0:
                        end_date_element.click()
                        page.wait_for_timeout(1000)
                        logger.info("成功选择结束日期")
            except Exception as e:
                logger.debug(f"处理结束时间选择器失败: {str(e)}")
            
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
            
            # 使用更简单的方式获取所有可点击的链接子菜单项
            logger.info("使用get_by_role定位所有子菜单项链接")
            
            # 获取所有可见的链接元素
            link_elements = self.page.get_by_role("link").all()
            
            # 过滤出主数据相关的子菜单项
            for element in link_elements:
                if element.is_visible():
                    try:
                        text = element.text_content().strip()
                        if text and len(text) > 1:
                            # 检查是否为主数据相关菜单
                            main_data_keywords = ["商品", "SKU", "SKC", "国家", "地区", "品牌", "供应商", 
                                               "采购", "物料", "计量", "币种", "分类", "属性", 
                                               "特性", "包装", "销售", "仓库", "物流", "运输", 
                                               "支付", "银行", "成本", "利润", "公司", "工厂", 
                                               "库存", "存储", "批次", "序列号", "尺码"]
                            
                            if any(keyword in text for keyword in main_data_keywords):
                                main_data_menu_items.append({
                                    'element': element,
                                    'text': text
                                })
                                logger.info(f"找到主数据子菜单项: {text}")
                    except Exception as e:
                        logger.debug(f"获取链接文本失败: {str(e)}")
            
            # 如果找不到足够的链接，尝试查找所有可点击的元素
            if len(main_data_menu_items) < 5:
                logger.info("链接元素不足，尝试查找所有可点击元素")
                clickable_elements = self.page.get_by_role("button").all() + self.page.locator("*[class*='menu-item']").all()
                
                for element in clickable_elements:
                    if element.is_visible():
                        try:
                            text = element.text_content().strip()
                            if text and len(text) > 1 and text not in [item['text'] for item in main_data_menu_items]:
                                if any(keyword in text for keyword in main_data_keywords):
                                    main_data_menu_items.append({
                                        'element': element,
                                        'text': text
                                    })
                                    logger.info(f"找到主数据子菜单项: {text}")
                        except Exception as e:
                            logger.debug(f"获取可点击元素文本失败: {str(e)}")
            
            logger.info(f"找到主数据下的 {len(main_data_menu_items)} 个子菜单项")
            for item in main_data_menu_items:
                logger.info(f"主数据子菜单项: {item['text']}")
            
            return main_data_menu_items
            
        except Exception as e:
            logger.error(f"获取主数据子菜单项失败: {str(e)}")
            return []
    
    def get_all_main_data_menu_items(self):
        """获取所有主数据菜单项文本列表"""
        # 初始化实例变量
        playwright = None
        browser = None
        page = None
        commodity_page = None
        sku_skc_page = None
        
        try:
            # 创建Playwright浏览器实例
            playwright = sync_playwright().start()
            browser = playwright.chromium.launch(headless=False)
            page = browser.new_page()
            
            # 初始化页面对象
            commodity_page = CommodityPage(page)
            sku_skc_page = SkuSkcPage(page)
            
            # 初始化管理器
            commodity_page._init_managers()
            sku_skc_page._init_managers()
            
            # 登录系统
            logger.info("登录系统以获取菜单项")
            login_success = commodity_page.login()
            if not login_success:
                logger.error("登录失败，无法获取菜单项")
                return []
            
            # 打开主数据菜单
            logger.info("打开主数据菜单")
            menu_success = commodity_page.open_main_data_menu()
            if not menu_success:
                logger.error("打开主数据菜单失败，无法获取菜单项")
                return []
            
            page.wait_for_timeout(3000)  # 等待菜单完全展开
            
            # 保存页面引用
            self.page = page
            self.commodity_page = commodity_page
            
            # 获取主数据菜单项
            menu_items = self.get_main_data_submenu_items()
            
            # 提取菜单项文本
            menu_item_texts = [item['text'] for item in menu_items]
            
            logger.info(f"成功获取 {len(menu_item_texts)} 个主数据菜单项")
            for text in menu_item_texts:
                logger.info(f"菜单项: {text}")
            
            return menu_item_texts
            
        finally:
            # 清理资源
            if browser:
                browser.close()
            if playwright:
                playwright.stop()

if __name__ == "__main__":
    """主函数：启动4个浏览器进程并行执行测试"""
    logger.info("开始并行主数据页面测试")
    
    # 1. 首先获取所有主数据菜单项
    test = TestMainDataPages()
    all_menu_items = test.get_all_main_data_menu_items()
    
    if not all_menu_items:
        logger.error("未获取到任何主数据菜单项，测试结束")
        sys.exit(1)
    
    # 2. 将菜单项平均分配给4个进程
    num_processes = 4
    chunk_size = len(all_menu_items) // num_processes
    menu_item_chunks = []
    
    for i in range(num_processes):
        start_idx = i * chunk_size
        end_idx = (i + 1) * chunk_size if i < num_processes - 1 else len(all_menu_items)
        menu_item_chunks.append(all_menu_items[start_idx:end_idx])
    
    logger.info(f"将 {len(all_menu_items)} 个菜单项分配给 {num_processes} 个进程")
    for i, chunk in enumerate(menu_item_chunks):
        logger.info(f"进程 {i+1} 将处理 {len(chunk)} 个菜单项")
    
    # 3. 使用Manager共享测试结果
    with Manager() as manager:
        # 使用字典共享每个进程的测试结果
        return_dict = manager.dict()
        
        # 4. 创建并启动进程
        processes = []
        for i, chunk in enumerate(menu_item_chunks):
            p = multiprocessing.Process(
                target=run_browser_test,
                args=(chunk, i+1, return_dict)
            )
            processes.append(p)
            p.start()
        
        # 5. 等待所有进程完成
        for p in processes:
            p.join()
        
        # 6. 汇总所有测试结果
        logger.info("所有进程测试完成，开始汇总结果")
        
        # 合并所有进程的测试步骤和截图
        all_test_steps = []
        all_screenshots = []
        all_success = True
        
        for process_id in return_dict:
            process_results = return_dict[process_id]
            all_test_steps.extend(process_results['test_steps'])
            all_screenshots.extend(process_results['screenshots'])
            all_success = all_success and process_results['success']
        
        # 统计成功和失败数量
        success_count = sum(1 for step in all_test_steps if step['status'] == 'success')
        failure_count = len(all_test_steps) - success_count
        
        logger.info(f"测试结果：总步骤 {len(all_test_steps)} 个，成功 {success_count} 个，失败 {failure_count} 个")
        
        # 打印失败的测试步骤
        if failure_count > 0:
            logger.info("失败的测试步骤：")
            for step in all_test_steps:
                if step['status'] == 'failed':
                    logger.info(f"  - {step['name']}: {step.get('result', '未知错误')}")
        
        # 7. 生成HTML格式的汇总测试报告
        logger.info("生成HTML格式汇总测试报告")
        
        # 导入ReportGenerator
        from common.report_generator import ReportGenerator
        
        # 创建报告生成器
        report_generator = ReportGenerator()
        
        # 生成HTML报告
        report_path = report_generator.generate_html_report(
            test_steps=all_test_steps,
            screenshots=all_screenshots,
            test_passed=all_success,
            start_time=datetime.now(),
            end_time=datetime.now()
        )
        
        logger.info(f"HTML汇总测试报告已生成：{report_path}")
        logger.info("并行主数据页面测试完成")
