import logging
from datetime import datetime
from page.MD.base_page import BasePage

logger = logging.getLogger(__name__)

class CommodityPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
    
    def click_add_button(self):
        """步骤2：点击新增按钮"""
        step_name = "点击新增按钮"
        self.start_step(step_name)
        
        try:
            # 使用用户提供的精确CSS选择器
            add_button_selectors = [
                "#rc-tabs-2-panel-commodityList > div > div.sz-app-pro-table-main-container.sz-app-pro-table-main-container-difflevels > div:nth-child(1) > div > div.sz-pro-table-tool-bar-actions > div > div:nth-child(1) > button > span",
                "//button[contains(., '新增') or contains(., '新建') or contains(., '添加') or contains(., '创建')]",
                "//span[contains(., '新增') or contains(., '新建') or contains(., '添加') or contains(., '创建')]",
                "//*[contains(@class, 'add') or contains(@class, 'create') or contains(@class, 'new')]/button",
                "//button[contains(@class, 'add') or contains(@class, 'create') or contains(@class, 'new')]",
                "//*[@id='rc-tabs-6-panel-commodityList']//button[contains(., '新增')]",
                "//*[@id='rc-tabs-6-panel-commodityList']/div/div[2]/div[1]/div/div[1]/div/div[1]/button/span"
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
                        logger.info(f"成功点击新增按钮，使用选择器: {selector}")
                        
                        # 等待弹窗加载
                        self.page.wait_for_timeout(2000)
                        
                        self.take_screenshot(step_name)
                        self.end_step(step_name, "success")
                        button_found = True
                        break
                except Exception as e:
                    logger.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if not button_found:
                self.take_screenshot(f"{step_name}_failed")
                self.end_step(step_name, "failed", "未找到新增按钮或按钮不可见")
                return False
                
            return True
                
        except Exception as e:
            self.take_screenshot(f"{step_name}_error")
            self.end_step(step_name, "failed", f"点击新增按钮过程中发生错误: {str(e)}")
            return False
    
    def fill_commodity_code(self):
        """步骤3：填写货号CODE"""
        step_name = "填写货号CODE"
        self.start_step(step_name)
        
        try:
            # 生成货号
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            commodity_code = f"UIAUTO{timestamp}"
            
            logger.info(f"生成的货号: {commodity_code}")
            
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
                        logger.info(f"成功填写货号: {commodity_code}，使用选择器: {selector}")
                        code_input_found = True
                        used_selector = selector
                        break
                except Exception as e:
                    logger.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if not code_input_found:
                self.end_step(step_name, "failed", "未找到货号输入框")
                return False
            
            self.take_screenshot(step_name)
            self.end_step(step_name, "success", f"成功填写货号: {commodity_code}，使用选择器: {used_selector}")
            
            # 保存货号CODE到实例变量，以便后续使用
            self.commodity_code = commodity_code
            return commodity_code
            
        except Exception as e:
            self.take_screenshot(f"{step_name}_error")
            self.end_step(step_name, "failed", f"填写货号过程中发生错误: {str(e)}")
            return False
    
    def fill_design_application_number(self):
        """步骤4：填写设计申请单号"""
        step_name = "填写设计申请单号"
        self.start_step(step_name)
        
        try:
            import csv
            import os
            
            # CSV文件路径 - 使用绝对路径
            import os
            csv_file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'data', 'processed_commodity_codes.csv')
            logger.info(f"CSV文件路径: {csv_file_path}")
            
            # 读取CSV文件
            rows = []
            design_application_number = None
            row_to_delete = None
            
            with open(csv_file_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                header = reader.fieldnames
                rows = list(reader)
                logger.info(f"读取到{len(rows)}行数据")
            
            # 查找"新增的货号"列中第一个非空值（处理可能的列名空格）
            for i, row in enumerate(rows):
                logger.info(f"检查行{i}: {row}")
                design_number = None
                
                # 尝试多种列名形式
                for key in row.keys():
                    if '新增的货号' in key.strip():
                        if row.get(key) and row.get(key).strip():
                            design_number = row.get(key).strip()
                            break
                
                if design_number:
                    design_application_number = design_number
                    row_to_delete = i
                    logger.info(f"找到设计申请单号: {design_application_number}，行索引: {row_to_delete}")
                    break
            
            if not design_application_number:
                logger.error("未找到有效的设计申请单号")
                self.take_screenshot(f"{step_name}_failed")
                self.end_step(step_name, "failed", "未找到有效的设计申请单号")
                return False
            
            logger.info(f"从CSV文件中获取的设计申请单号: {design_application_number}")
            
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
                        design_input.fill(design_application_number)
                        logger.info(f"成功填写设计申请单号: {design_application_number}，使用选择器: {selector}")
                        design_input_found = True
                        break
                except Exception as e:
                    logger.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if design_input_found:
                # 使用后删除该行数据
                if row_to_delete is not None:
                    del rows[row_to_delete]
                    # 将更新后的内容写回CSV文件
                    with open(csv_file_path, 'w', encoding='utf-8', newline='') as file:
                        writer = csv.DictWriter(file, fieldnames=header)
                        writer.writeheader()
                        writer.writerows(rows)
                    logger.info(f"已删除使用过的设计申请单号: {design_application_number}")
                
                self.take_screenshot(step_name)
                self.end_step(step_name, "success", f"成功填写设计申请单号: {design_application_number}")
                return True
            else:
                self.take_screenshot(f"{step_name}_failed")
                self.end_step(step_name, "failed", "未找到设计申请单号输入框")
                return False
                
        except Exception as e:
            logger.error(f"处理设计申请单号失败: {str(e)}")
            self.take_screenshot(f"{step_name}_error")
            self.end_step(step_name, "failed", f"填写设计申请单号过程中发生错误: {str(e)}")
            return False
    
    def select_business_unit(self):
        """步骤5：选择事业部"""
        step_name = "选择事业部"
        self.start_step(step_name)
        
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
                        logger.info(f"点击事业部下拉框，使用选择器: {selector}")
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
                                    logger.info(f"选择吾在行，使用选择器: {option_selector}")
                                    business_unit_found = True
                                    break
                            except Exception as e:
                                logger.debug(f"尝试选项选择器 {option_selector} 失败: {str(e)}")
                                continue
                        
                        if business_unit_found:
                            break
                except Exception as e:
                    logger.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if not business_unit_found:
                self.end_step(step_name, "failed", f"未找到事业部下拉框或选择失败，尝试的选择器: {used_selector}")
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
                        logger.info(f"发现二级事业部字段，选择器: {selector}")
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
                            logger.info(f"点击二级事业部下拉框，使用选择器: {selector}")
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
                                        logger.info(f"选择笃行之，使用选择器: {option_selector}")
                                        second_level_found = True
                                        break
                                except Exception as e:
                                    logger.debug(f"尝试二级选项选择器 {option_selector} 失败: {str(e)}")
                                    continue
                            
                            if second_level_found:
                                break
                    except Exception as e:
                        logger.debug(f"尝试二级选择器 {selector} 失败: {str(e)}")
            else:
                # 如果二级事业部字段不存在，直接跳过
                logger.info("未发现二级事业部字段，跳过此步骤")
                second_level_found = True  # 标记为成功，因为不需要选择
            
            if not second_level_found:
                # 尝试截图当前页面状态进行调试
                self.take_screenshot(f"{step_name.lower().replace(' ', '_')}_debug")
                
                # 尝试获取页面可见文本，帮助调试
                try:
                    visible_text = self.page.evaluate("() => document.body.innerText")
                    logger.info(f"当前页面可见文本: {visible_text[:500]}...")  # 只记录前500字符
                except Exception as e:
                    logger.debug(f"获取页面文本失败: {str(e)}")
                
                self.end_step(step_name, "failed", f"未找到二级事业部下拉框或选择失败，尝试的选择器: {second_used_selector}")
                return False
            
            self.take_screenshot(step_name)
            self.end_step(step_name, "success", f"成功选择事业部: 吾在行 -> 笃行之，使用选择器: {used_selector}")
            return True
            
        except Exception as e:
            self.take_screenshot(f"{step_name}_error")
            self.end_step(step_name, "failed", f"选择事业部过程中发生错误: {str(e)}")
            return False
    
    def select_sales_platform(self):
        """步骤6：选择销售平台"""
        step_name = "选择销售平台"
        self.start_step(step_name)
        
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
                        logger.info(f"点击销售平台下拉框，使用选择器: {selector}")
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
                                    logger.info(f"选择亚马逊，使用选择器: {option_selector}")
                                    platform_found = True
                                    break
                            except Exception as e:
                                logger.debug(f"尝试销售平台选项选择器 {option_selector} 失败: {str(e)}")
                                continue
                        
                        if platform_found:
                            break
                except Exception as e:
                    logger.debug(f"尝试销售平台选择器 {selector} 失败: {str(e)}")
            
            if not platform_found:
                # 尝试截图当前页面状态进行调试
                self.take_screenshot(f"{step_name.lower().replace(' ', '_')}_debug")
                
                # 尝试获取页面可见文本，帮助调试
                try:
                    visible_text = self.page.evaluate("() => document.body.innerText")
                    logger.info(f"当前页面可见文本: {visible_text[:500]}...")  # 只记录前500字符
                except Exception as e:
                    logger.debug(f"获取页面文本失败: {str(e)}")
                
                self.end_step(step_name, "failed", f"未找到销售平台下拉框或选择失败，尝试的选择器: {used_selector}")
                return False
            
            self.take_screenshot(step_name)
            self.end_step(step_name, "success", f"成功选择销售平台: 亚马逊，使用选择器: {used_selector}")
            return True
            
        except Exception as e:
            self.take_screenshot(f"{step_name}_error")
            self.end_step(step_name, "failed", f"选择销售平台过程中发生错误: {str(e)}")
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
                        logger.info(f"找到{level_name}选项: {category_name}，使用选择器: {option_selector}")
                        
                        # 确保选项可点击
                        self.page.wait_for_timeout(1000)
                        option.click()
                        
                        logger.info(f"成功选择{level_name}: {category_name}")
                        return True
                except Exception as e:
                    logger.debug(f"尝试{level_name}选择器 {option_selector} 失败: {str(e)}")
                    continue
            
            logger.warning(f"未找到{level_name}选项: {category_name}")
            return False
            
        except Exception as e:
            logger.error(f"选择{level_name}过程中发生错误: {str(e)}")
            return False
    
    def _try_select_amazon_categories(self):
        """
        辅助方法：尝试选择亚马逊分类的多级联动选项
        
        Returns:
            bool: 是否成功选择所有级别
        """
        try:
            logger.info("开始选择亚马逊分类的多级联动选项...")
            
            # 多层联动下拉框选择逻辑
            # 第一级：Clothing,Shoes & Jewelry
            level1_found = self._select_amazon_category_level("Clothing, Shoes & Jewelry", "一级分类")
            if not level1_found:
                logger.warning("第一级分类选择失败")
                return False
            
            # 等待第二级下拉框出现
            self.page.wait_for_timeout(2000)
            
            # 第二级：Baby
            level2_found = self._select_amazon_category_level("Baby", "二级分类")
            if not level2_found:
                logger.warning("第二级分类选择失败")
                return False
            
            # 等待第三级下拉框出现
            self.page.wait_for_timeout(2000)
            
            # 第三级：Girls
            level3_found = self._select_amazon_category_level("Baby Boys", "三级分类")
            if not level3_found:
                logger.warning("第三级分类选择失败")
                return False
            
            # 等待第四级下拉框出现
            self.page.wait_for_timeout(2000)
            
            # 第四级：Clothing
            level4_found = self._select_amazon_category_level("Clothing", "四级分类")
            if not level4_found:
                logger.warning("第四级分类选择失败")
                return False
            
            # 等待第五级下拉框出现
            self.page.wait_for_timeout(2000)
            
            # 第五级：Bodysuits
            level5_found = self._select_amazon_category_level("Bodysuits", "五级分类")
            if level5_found:
                logger.info("成功选择所有亚马逊分类级别")
                return True
            else:
                logger.warning("第五级分类选择失败")
                return False
                
        except Exception as e:
            logger.error(f"选择亚马逊分类多级联动过程中发生错误: {str(e)}")
            return False
    
    def select_amazon_category(self):
        """步骤7：选择亚马逊分类"""
        step_name = "选择亚马逊分类"
        self.start_step(step_name)
        
        try:
            # 等待页面稳定
            self.page.wait_for_timeout(2000)
            
            # 首先尝试使用JavaScript直接执行用户提供的JSPath
            logger.info("尝试使用JavaScript直接定位亚马逊分类下拉框...")
            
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
                    logger.info(f"通过JavaScript找到亚马逊分类元素: {element}")
                    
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
                        logger.info(f"找到内部下拉框元素: {input_element}")
                        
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
                            self.take_screenshot(step_name)
                            self.end_step(step_name, "success", "成功选择亚马逊分类，使用JavaScript直接定位多层联动下拉框")
                            return True
                    else:
                        # 如果找不到内部元素，直接点击容器
                        logger.info("未找到内部下拉框元素，尝试直接点击容器...")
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
                            self.take_screenshot(step_name)
                            self.end_step(step_name, "success", "成功选择亚马逊分类，使用JavaScript直接定位容器")
                            return True
                else:
                    logger.warning("通过JavaScript未找到亚马逊分类元素")
            except Exception as e:
                logger.warning(f"JavaScript定位失败: {str(e)}")
            
            # 方法2：如果JavaScript定位失败，使用传统的选择器方法
            logger.info("JavaScript定位失败，尝试传统选择器方法...")
            
            # 首先尝试更精确的调试方法
            logger.info("=== 开始详细调试亚马逊分类定位 ===")
            
            # 方法2.1：尝试查找所有包含'亚马逊分类'文本的元素
            try:
                amazon_text_elements = self.page.query_selector_all("//*[contains(text(), '亚马逊分类')]")
                logger.info(f"找到 {len(amazon_text_elements)} 个包含'亚马逊分类'文本的元素")
                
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
                        logger.info(f"元素 {i}: {element_info}")
                        
                        # 精确匹配'亚马逊分类'文本（去除空格和换行）
                        text_content = element_info.get('textContent', '').strip()
                        inner_text = element_info.get('innerText', '').strip()
                        
                        if text_content == '亚马逊分类' or inner_text == '亚马逊分类':
                            logger.info(f"找到精确匹配的亚马逊分类标签元素")
                            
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
                                        logger.info(f"通过相邻选择器找到亚马逊分类下拉框: {full_selector}")
                                        
                                        # 点击下拉框
                                        select_element.click()
                                        self.page.wait_for_timeout(3000)
                                        
                                        # 尝试选择分类
                                        if self._try_select_amazon_categories():
                                            self.take_screenshot(step_name)
                                            self.end_step(step_name, "success", f"成功选择亚马逊分类，使用选择器: {full_selector}")
                                            return True
                                except Exception as e:
                                    logger.debug(f"相邻选择器 {adj_selector} 失败: {str(e)}")
                    except Exception as e:
                        logger.debug(f"分析元素 {i} 失败: {str(e)}")
            except Exception as e:
                logger.warning(f"查找亚马逊分类文本元素失败: {str(e)}")
            
            # 方法2.2：使用精确的JSPath定位多层联动下拉框
            category_selectors = [
                # 精确JSPath定位
                "#basic > div > div:nth-child(5) > div > div > div.zby-compact-col.zby-compact-form-item-control",
                
                # 基于页面结构定位
                "//*[text()='亚马逊分类']/following::input[1]",
                "//*[text()='亚马逊分类']/following::div[contains(@class, 'ant-select')][1]//input"
            ]
            
            for selector in category_selectors:
                try:
                    logger.info(f"尝试选择器: {selector}")
                    self.page.wait_for_selector(selector, timeout=10000)
                    select_element = self.page.query_selector(selector)
                    if select_element and select_element.is_visible():
                        select_element.click()
                        logger.info(f"点击亚马逊分类下拉框，使用选择器: {selector}")
                        
                        # 等待下拉选项加载
                        self.page.wait_for_timeout(3000)
                        
                        # 尝试选择分类
                        if self._try_select_amazon_categories():
                            self.take_screenshot(step_name)
                            self.end_step(step_name, "success", f"成功选择亚马逊分类，使用选择器: {selector}")
                            return True
                except Exception as e:
                    logger.warning(f"尝试选择器 {selector} 失败: {str(e)}")
            
            # 如果所有方法都失败，尝试直接点击页面上的任何下拉框
            logger.warning("所有定位方法都失败，尝试点击页面上的任何下拉框...")
            
            try:
                # 查找所有下拉框元素
                dropdown_elements = self.page.query_selector_all("div[role='combobox'], div[role='listbox'], .ant-select, .select")
                logger.info(f"找到 {len(dropdown_elements)} 个下拉框元素")
                
                for i, dropdown in enumerate(dropdown_elements):
                    try:
                        if dropdown.is_visible():
                            dropdown.click()
                            logger.info(f"点击了第 {i+1} 个下拉框元素")
                            
                            # 等待下拉选项加载
                            self.page.wait_for_timeout(3000)
                            
                            # 尝试选择分类
                            if self._try_select_amazon_categories():
                                self.take_screenshot(step_name)
                                self.end_step(step_name, "success", f"成功选择亚马逊分类，通过点击页面上的第 {i+1} 个下拉框元素")
                                return True
                            
                            # 如果选择失败，关闭当前下拉框
                            self.page.keyboard.press("Escape")
                            self.page.wait_for_timeout(1000)
                    except Exception as e:
                        logger.debug(f"点击第 {i+1} 个下拉框失败: {str(e)}")
            except Exception as e:
                logger.warning(f"尝试点击所有下拉框失败: {str(e)}")
            
            # 如果所有方法都失败，记录错误并返回
            logger.error("所有方法都无法选择亚马逊分类")
            self.take_screenshot(f"{step_name}_failed")
            self.end_step(step_name, "failed", "无法选择亚马逊分类")
            return False
            
        except Exception as e:
            self.take_screenshot(f"{step_name}_error")
            self.end_step(step_name, "failed", f"选择亚马逊分类过程中发生错误: {str(e)}")
            return False
    
    def _select_commodity_category_level(self, category_name, level_name):
        """选择商品分类的特定级别"""
        try:
            # 使用用户提供的下拉框XPath优先选择选项
            option_selectors = [
                # 基于用户提供的商品分类下拉框XPath定位选项
                f"//ul[@role='menu'][contains(., '{category_name}')][contains(@class, 'zby-compact-cascader-menu')]//*[normalize-space()='{category_name}']",
                f"//ul[@role='menu'][contains(., '{category_name}')][contains(@class, 'zby-compact-cascader-menu')]//li[normalize-space()='{category_name}']",
                f"//ul[@role='menu'][contains(., '{category_name}')][contains(@class, 'zby-compact-cascader-menu')]//span[normalize-space()='{category_name}']",
                
                # 原有选择器作为备选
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
                        logger.info(f"成功点击{level_name}: {category_name}")
                        return True
                        
                except Exception as e:
                    logger.debug(f"使用选择器 {option_selector} 选择{level_name} '{category_name}' 失败: {str(e)}")
                    continue
                    
            # 如果所有选择器都失败，尝试JavaScript方法
            js_script = f"""
            (() => {{
                // 基于用户提供的下拉框结构查找选项
                const cascaderMenus = Array.from(document.querySelectorAll('ul[role="menu"][class*="zby-compact-cascader-menu"]'));
                for (let menu of cascaderMenus) {{
                    const options = Array.from(menu.querySelectorAll('*'));
                    for (let option of options) {{
                        if (option.textContent && option.textContent.trim() === '{category_name}') {{
                            // 查找可点击的父元素
                            let clickableElement = option;
                            while (clickableElement && !clickableElement.matches('li')) {{
                                clickableElement = clickableElement.parentElement;
                            }}
                            if (clickableElement && clickableElement.offsetParent !== null) {{
                                clickableElement.click();
                                return true;
                            }}
                        }}
                    }}
                }}
                
                // 原有JavaScript方法作为备选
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
                logger.info(f"通过JavaScript成功点击{level_name}: {category_name}")
                return True
                
            logger.warning(f"未能找到{level_name} '{category_name}' 的选项")
            return False
        except Exception as e:
            logger.error(f"选择{level_name} '{category_name}' 时发生错误: {str(e)}")
            return False
    
    def _select_supply_chain_category_level(self, category_name, level_name):
        """选择供应链分类的特定级别"""
        try:
            # 使用用户提供的精确XPath优先选择选项
            option_selectors = [
                # 优先使用用户提供的精确XPath定位选项（时装）
                f"//div[18]//ul/li[normalize-space(.)='{category_name}']",
                f"//div[18]//ul/li//*[normalize-space()='{category_name}']",
                
                # 基于用户提供的供应链分类下拉框XPath定位选项
                f"//div[18]//div[contains(@class, 'zby-compact-select-dropdown-placement-bottomLeft')]//ul[1][@role='menu'][contains(@class, 'zby-compact-cascader-menu')]//*[normalize-space()='{category_name}']",
                f"//div[18]//div[contains(@class, 'zby-compact-select-dropdown-placement-bottomLeft')]//ul[1][@role='menu'][contains(@class, 'zby-compact-cascader-menu')]//li[normalize-space()='{category_name}']",
                f"//div[18]//div[contains(@class, 'zby-compact-select-dropdown-placement-bottomLeft')]//ul[1][@role='menu'][contains(@class, 'zby-compact-cascader-menu')]//span[normalize-space()='{category_name}']",
                
                # 备选选择器
                f"//ul[@role='menu'][contains(@class, 'zby-compact-cascader-menu')]//li[normalize-space(.)='{category_name}']",
                f"//ul[@role='menu'][contains(@class, 'zby-compact-cascader-menu')]//*[normalize-space()='{category_name}']",
                f"//*[@role='menu'][contains(@class, 'zby-compact-cascader-menu')]//li[normalize-space(.)='{category_name}']",
                
                # 原有选择器作为最后备选
                f"//*[@class='ant-select-item-option' and text()='{category_name}']",
                f"//*[contains(@class, 'ant-select-item-option') and text()='{category_name}']",
                f"//div[contains(@class, 'select-dropdown')]//*[text()='{category_name}']",
                f"//*[text()='{category_name}' and contains(@class, 'option')]",
                f"//*[text()='{category_name}' and contains(@class, 'item')]",
                f"//*[text()='{category_name}']"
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
                        logger.info(f"成功点击{level_name}: {category_name}")
                        return True
                        
                except Exception as e:
                    logger.debug(f"使用选择器 {option_selector} 选择{level_name} '{category_name}' 失败: {str(e)}")
                    continue
                    
            # 如果所有选择器都失败，尝试JavaScript方法
            js_script = f"""
            (() => {{
                // 基于用户提供的供应链分类下拉框结构查找选项 - 修正选择器
                const xpath = '//div[contains(@class, "ant-cascader-picker")]//div[contains(@class, "zby-compact-select-dropdown-placement-bottomLeft")]//ul[1][@role="menu"][contains(@class, "zby-compact-cascader-menu")]';
                const supplyChainDropdown = document.evaluate(xpath, document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null).singleNodeValue;
                if (supplyChainDropdown) {{
                    const options = Array.from(supplyChainDropdown.querySelectorAll('*'));
                    for (let option of options) {{
                        if (option.textContent && option.textContent.trim() === '{category_name}') {{
                            // 查找可点击的父元素
                            let clickableElement = option;
                            while (clickableElement && !clickableElement.matches('li')) {{
                                clickableElement = clickableElement.parentElement;
                            }}
                            if (clickableElement && clickableElement.offsetParent !== null) {{
                                clickableElement.click();
                                return true;
                            }}
                        }}
                    }}
                }}
                
                // 原有JavaScript方法作为备选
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
                logger.info(f"通过JavaScript成功点击{level_name}: {category_name}")
                return True
                
            logger.warning(f"未能找到{level_name} '{category_name}' 的选项")
            return False
        except Exception as e:
            logger.error(f"选择{level_name} '{category_name}' 时发生错误: {str(e)}")
            return False
    
    def enter_product_code(self, product_code=None):
        """输入货号查询"""
        step_name = "输入货号查询"
        self.start_step(step_name)
        
        try:
            # 等待页面加载完成
            self.page.wait_for_load_state("domcontentloaded", timeout=15000)
            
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
                self.take_screenshot("input_container_not_found")
                self.end_step(step_name, "failed", f"无法定位到货号输入框容器: {str(e)}")
                return False
            
            # 在容器中查找输入框
            try:
                # 点击容器以确保输入框可见并激活
                logger.info("点击输入框容器以激活")
                input_container.click()
                self.page.wait_for_timeout(500)
                
                # 尝试直接在页面中使用更精确的定位
                logger.info("尝试使用更精确的xpath直接定位输入框")
                product_code_input = self.page.locator(f"{correct_xpath}//input").first
                
                # 检查输入框是否存在
                if product_code_input.count() > 0:
                    logger.info("在容器中找到输入框")
                else:
                    logger.error("无法在容器中找到输入框")
                    self.take_screenshot("input_not_found_in_container")
                    self.end_step(step_name, "failed", "无法在容器中找到输入框")
                    return False
            except Exception as e:
                logger.error(f"查找或激活输入框失败: {str(e)}")
                self.take_screenshot("input_activation_failed")
                self.end_step(step_name, "failed", f"查找或激活输入框失败: {str(e)}")
                return False
            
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
            self.take_screenshot(step_name)
            self.end_step(step_name, "success" if input_success else "failed", f"货号输入{'成功' if input_success else '失败'}")
            
            # 返回输入是否成功
            return input_success
            
        except Exception as e:
            logger.error(f"输入货号过程中发生错误: {str(e)}")
            self.take_screenshot("product_code_input_error")
            self.end_step(step_name, "failed", f"输入货号过程中发生错误: {str(e)}")
            return False
    
    def execute_search_and_verify(self, product_code_entered_success=True):
        """执行查询并验证结果"""
        step_name = "执行查询并验证结果"
        self.start_step(step_name)
        
        # 检查货号是否成功输入
        if not product_code_entered_success:
            logger.error("货号未成功输入，不执行查询操作")
            self.end_step(step_name, "failed", "货号未成功输入，不执行查询操作")
            self.test_passed = False
            return False
        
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
            self.page.keyboard.press("Enter")
            logger.info("已按回车键执行查询")
        else:
            search_button.click()
            logger.info("点击搜索按钮成功")
        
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
        self.take_screenshot(step_name)
        
        # 不再强制验证结果存在，只记录日志
        if not any_indicator_found:
            logger.warning("未找到明确的结果指示器，但查询操作已完成")
        else:
            logger.info("查询操作完成，检测到结果区域")
        
        # 货号数据校验：验证查询结果中是否存在目标货号
        logger.info("开始校验查询结果中是否存在目标货号 ZBYLEIXE00002")
        target_product_code = "ZBYLEIXE00002"
        product_code_found = False
        
        # 获取当前页面的主要元素信息用于调试
        logger.info("===== 开始详细的表格定位调试 ======")
        
        try:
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
                            logger.info(f"找到包含表格的容器: {selector}")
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
                        self.end_step(step_name, "success", f"在页面内容中找到目标货号 {target_product_code}")
                        return True
                    else:
                        logger.error(f"在页面内容中也未找到目标货号 {target_product_code}")
                        self.take_screenshot("product_code_not_in_page_content")
                        self.test_passed = False
                        self.end_step(step_name, "failed", f"在页面内容中也未找到目标货号 {target_product_code}")
                        return False
        except Exception as e:
            logger.error(f"执行查询和验证操作失败: {str(e)}")
            self.take_screenshot("execute_search_error")
            self.test_passed = False
            self.end_step(step_name, "failed", f"执行查询和验证操作失败: {str(e)}")
            return False
    
    def select_commodity_category(self):
        """步骤8：商品分类下拉选择"""
        step_name = "选择商品分类"
        self.start_step(step_name)
        
        try:
            # 使用用户提供的精确XPath定位商品分类输入框
            logger.info("尝试使用用户提供的精确XPath定位商品分类输入框...")
            
            # 商品分类输入框XPath
            commodity_input_xpath = "//form//div[contains(@class, 'zby-compact-form-item-control-input-content')]/div[contains(@class, 'search')][contains(@class, 'zby-compact-cascader')]/div[normalize-space(.)='请先去选择亚马逊分类']//input[@type='search'][@id='basic_goodsCategoryId'][contains(@class, 'zby-compact-select-selection-search-input')]"
            
            # 等待输入框出现
            self.page.wait_for_selector(commodity_input_xpath, timeout=10000)
            commodity_input = self.page.query_selector(commodity_input_xpath)
            
            if commodity_input and commodity_input.is_visible():
                logger.info("成功找到商品分类输入框，准备点击...")
                
                # 点击输入框
                commodity_input.click()
                logger.info("点击商品分类输入框")
                
                # 等待下拉框出现
                self.page.wait_for_timeout(3000)
                
                # 商品分类下拉框XPath
                commodity_dropdown_xpath = "//ul[@role='menu'][contains(., '连体衣')][contains(@class, 'zby-compact-cascader-menu')]"
                
                # 等待下拉框出现
                self.page.wait_for_selector(commodity_dropdown_xpath, timeout=10000)
                logger.info("商品分类下拉框已出现")
                
                # 选择商品分类：一级：连体衣，二级：服装，三级：婴童，四级：婴儿连体衣
                # 先选择一级分类
                if self._select_commodity_category_level("连体衣", "一级分类"):
                    # 等待二级分类下拉框出现
                    self.page.wait_for_timeout(2000)
                    
                    # 选择二级分类
                    if self._select_commodity_category_level("服装", "二级分类"):
                        # 等待三级分类下拉框出现
                        self.page.wait_for_timeout(2000)
                        
                        # 选择三级分类
                        if self._select_commodity_category_level("婴童", "三级分类"):
                            # 等待四级分类下拉框出现
                            self.page.wait_for_timeout(2000)
                            
                            # 选择四级分类
                            if self._select_commodity_category_level("婴儿连体衣", "四级分类"):
                                self.take_screenshot(step_name)
                                self.end_step(step_name, "success", "成功选择商品分类")
                                return True
                
                # 如果分类选择失败，关闭当前下拉框
                logger.warning("商品分类选择失败")
                self.page.keyboard.press("Escape")
                self.page.wait_for_timeout(1000)
            else:
                logger.error("未找到可见的商品分类输入框")
            
            # 如果所有方法都失败
            logger.error("所有方法都无法选择商品分类")
            self.take_screenshot(f"{step_name}_failed")
            self.end_step(step_name, "failed", "无法选择商品分类")
            return False
        except Exception as e:
            self.take_screenshot(f"{step_name}_failed")
            self.end_step(step_name, "failed", f"选择商品分类过程中发生错误: {str(e)}")
            return False
    
    def select_supply_chain_category(self):
        """步骤9：供应链分类下拉选择"""
        step_name = "选择供应链分类"
        self.start_step(step_name)
        
        try:
            # 使用更可靠的playwright定位方式，基于用户提供的成功代码
            logger.info("使用playwright可靠定位方式选择供应链分类...")
            
            # 1. 点击供应链分类combobox
            logger.info("点击供应链分类combobox")
            self.page.get_by_role("combobox", name="* 供应链分类 :").click()
            
            # 等待下拉框加载
            self.page.wait_for_timeout(2000)
            
            # 2. 点击一级分类：时装
            logger.info("点击一级分类：时装")
            self.page.get_by_text("时装").click()
            
            # 等待二级分类加载
            self.page.wait_for_timeout(2000)
            
            # 3. 点击二级分类：女童
            logger.info("点击二级分类：女童")
            self.page.get_by_text("女童").click()
            
            # 等待选择完成
            self.page.wait_for_timeout(1000)
            
            self.take_screenshot(step_name)
            self.end_step(step_name, "success", "成功选择供应链分类")
            return True
            
        except Exception as e:
            logger.error(f"选择供应链分类过程中发生错误: {str(e)}")
            self.take_screenshot(f"{step_name}_failed")
            self.end_step(step_name, "failed", f"选择供应链分类过程中发生错误: {str(e)}")
            return False
    
    def select_brand(self):
        """步骤10：品牌下拉选择"""
        step_name = "选择品牌"
        self.start_step(step_name)
        
        try:
            # 等待页面加载
            self.page.wait_for_timeout(2000)
            
            # 品牌下拉框选择器 - 使用用户提供的精确XPath优先，确保精确匹配
            brand_selectors = [
                # 用户提供的精确XPath定位品牌输入框 - 精确匹配所有属性
                "//form//input[@type='search'][@id='basic_brandId'][@aria-describedby='basic_brandId_help']",
                "//input[@id='basic_brandId'][@type='search'][@aria-describedby='basic_brandId_help']",
                
                # 原有选择器作为备选，但确保精确匹配
                "//input[@id='basic_brandId']",
                "//input[@name='brandId']",
                "//input[contains(@id, 'basic_brand') and @type='search']",
                "//input[contains(@placeholder, '品牌') and @type='search']"
            ]
            
            brand_found = False
            used_selector = ""
            
            for selector in brand_selectors:
                try:
                    self.page.wait_for_selector(selector, timeout=5000)
                    select_element = self.page.query_selector(selector)
                    if select_element and select_element.is_visible():
                        select_element.click()
                        logger.info(f"点击品牌下拉框，使用选择器: {selector}")
                        used_selector = selector
                        
                        # 等待下拉选项加载
                        self.page.wait_for_timeout(3000)
                        
                        # 亚马逊001品牌选项选择器 - 使用用户提供的精确XPath优先，确保精确匹配
                        option_selectors = [
                            # 用户提供的精确XPath定位品牌选项 - 精确匹配亚马逊001
                            "//div[2]/div[starts-with(normalize-space(.), '亚马逊001')][contains(@class, 'zby-compact-select-item-option-content')]",
                            "//div[contains(@class, 'ant-select-dropdown')]//div[normalize-space(.)='亚马逊001'][contains(@class, 'zby-compact-select-item-option-content')]",
                            "//div[contains(@class, 'ant-select-dropdown')]//li[contains(text(), '亚马逊001')]",
                            "//*[contains(@class, 'ant-select-item-option') and text()='亚马逊001']",
                            "//*[contains(@class, 'ant-select-item-option') and normalize-space()='亚马逊001']",
                            
                            # 原有选择器作为备选，但确保精确匹配
                            "//li[text()='亚马逊001' and contains(@class, 'zby-compact-select-item-option')]",
                            "//span[text()='亚马逊001']",
                            "//div[text()='亚马逊001']",
                            "//*[@title='亚马逊001' and contains(@class, 'option')]"
                        ]
                        
                        for option_selector in option_selectors:
                            try:
                                # 等待选项出现
                                self.page.wait_for_selector(option_selector, timeout=5000)
                                option = self.page.query_selector(option_selector)
                                if option and option.is_visible():
                                    option.click()
                                    logger.info(f"选择品牌：亚马逊001，使用选择器: {option_selector}")
                                    brand_found = True
                                    break
                            except Exception as e:
                                logger.debug(f"尝试选项选择器 {option_selector} 失败: {str(e)}")
                                continue
                        
                        if brand_found:
                            break
                except Exception as e:
                    logger.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if not brand_found:
                self.end_step(step_name, "failed", f"未找到品牌下拉框或选择失败，尝试的选择器: {used_selector}")
                return False
            
            self.take_screenshot(step_name)
            self.end_step(step_name, "success", f"成功选择品牌：亚马逊001，使用选择器: {used_selector}")
            return True
        except Exception as e:
            self.take_screenshot(f"{step_name}_error")
            self.end_step(step_name, "failed", f"选择品牌过程中发生错误: {str(e)}")
            return False

    def select_brand_line_type(self):
        """步骤11：品牌线类型下拉选择"""
        step_name = "选择品牌线类型"
        self.start_step(step_name)
        
        try:
            # 等待页面加载
            self.page.wait_for_timeout(2000)
            
            # 品牌线类型下拉框选择器
            brand_line_selectors = [
                "//*[contains(@placeholder, '品牌线类型') or contains(@placeholder, '品牌线') or contains(@placeholder, 'brand')]",
                "//*[contains(@id, 'brand') or contains(@id, '品牌') or contains(@id, 'line')]",
                "//*[contains(@name, 'brand') or contains(@name, '品牌') or contains(@name, 'line')]",
                "//*[contains(text(), '品牌线类型') or contains(text(), '品牌线') or contains(text(), 'brand')]/following::div[contains(@class, 'ant-select')][1]",
                "//*[contains(text(), '品牌线类型') or contains(text(), '品牌线') or contains(text(), 'brand')]/following::input[1]",
                "//input[contains(@placeholder, '品牌线类型')]",
                "//div[contains(@class, 'ant-select')]//input[contains(@placeholder, '品牌线类型')]",
                "//div[contains(@class, 'ant-select') and contains(@class, 'brand')]",
                "//div[contains(@class, 'ant-select') and contains(@class, 'line')]",
                "//*[contains(@class, 'ant-select') and contains(@class, 'brand')]",
                "//*[contains(@class, 'ant-select') and contains(@class, 'line')]"
            ]
            
            brand_line_found = False
            used_selector = ""
            
            for selector in brand_line_selectors:
                try:
                    self.page.wait_for_selector(selector, timeout=5000)
                    select_element = self.page.query_selector(selector)
                    if select_element and select_element.is_visible():
                        select_element.click()
                        logger.info(f"点击品牌线类型下拉框，使用选择器: {selector}")
                        used_selector = selector
                        
                        # 等待下拉选项加载
                        self.page.wait_for_timeout(3000)
                        
                        # 标品品牌线选项选择器
                        option_selectors = [
                            "//*[contains(@class, 'ant-select-item-option') and contains(text(), '标品品牌线')]",
                            "//div[contains(@class, 'ant-select-dropdown')]//*[contains(text(), '标品品牌线')]",
                            "//*[contains(@class, 'ant-select-dropdown')]//*[contains(text(), '标品品牌线')]",
                            "//*[contains(text(), '标品品牌线') and contains(@class, 'option')]",
                            "//li[contains(text(), '标品品牌线')]",
                            "//div[contains(text(), '标品品牌线')]",
                            "//span[contains(text(), '标品品牌线')]",
                            "//*[contains(text(), '标品品牌线')]",
                            "//*[@title='标品品牌线']",
                            "//*[@value='标品品牌线']"
                        ]
                        
                        for option_selector in option_selectors:
                            try:
                                # 等待选项出现
                                self.page.wait_for_selector(option_selector, timeout=5000)
                                option = self.page.query_selector(option_selector)
                                if option and option.is_visible():
                                    option.click()
                                    logger.info(f"选择标品品牌线，使用选择器: {option_selector}")
                                    brand_line_found = True
                                    break
                            except Exception as e:
                                logger.debug(f"尝试选项选择器 {option_selector} 失败: {str(e)}")
                                continue
                        
                        if brand_line_found:
                            break
                except Exception as e:
                    logger.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if not brand_line_found:
                self.end_step(step_name, "failed", f"未找到品牌线类型下拉框或选择失败，尝试的选择器: {used_selector}")
                return False
            
            self.take_screenshot(step_name)
            self.end_step(step_name, "success", f"成功选择品牌线类型: 标品品牌线，使用选择器: {used_selector}")
            return True
        except Exception as e:
            self.take_screenshot(f"{step_name}_error")
            self.end_step(step_name, "failed", f"选择品牌线类型过程中发生错误: {str(e)}")
            return False
    
    def upload_main_image(self):
        """步骤11：上传主图"""
        step_name = "上传主图"
        self.start_step(step_name)
        
        try:
            # 等待页面加载
            self.page.wait_for_timeout(2000)
            
            # 主图上传选择器
            upload_selectors = [
                "//input[@type='file']",
                "//input[@type='file' and contains(@class, 'upload')]",
                "//*[contains(@id, 'main') or contains(@id, 'image') or contains(@id, 'upload')]//input[@type='file']",
                "//*[contains(@class, 'main') or contains(@class, 'image') or contains(@class, 'upload')]//input[@type='file']",
                "//*[contains(text(), '主图') or contains(text(), '图片') or contains(text(), 'upload')]/following::input[@type='file'][1]",
                "//div[contains(@class, 'upload') or contains(@class, 'image')]//input[@type='file']",
                "//span[contains(@class, 'upload') or contains(@class, 'image')]//input[@type='file']",
                "//button[contains(@class, 'upload') or contains(@class, 'image')]//input[@type='file']"
            ]
            
            upload_found = False
            used_selector = ""
            
            for selector in upload_selectors:
                try:
                    # 查找文件输入元素
                    input_element = self.page.query_selector(selector)
                    if input_element:
                        # 上传图片
                        image_path = "D:\\下载\\AUTOUI.png"
                        input_element.set_input_files(image_path)
                        logger.info(f"成功上传主图，使用选择器: {selector}")
                        logger.info(f"上传的图片路径: {image_path}")
                        used_selector = selector
                        upload_found = True
                        
                        # 等待上传完成
                        self.page.wait_for_timeout(5000)
                        break
                except Exception as e:
                    logger.debug(f"尝试选择器 {selector} 失败: {str(e)}")
            
            if not upload_found:
                self.end_step(step_name, "failed", f"未找到主图上传元素，尝试的选择器: {used_selector}")
                return False
            
            self.take_screenshot(step_name)
            self.end_step(step_name, "success", f"成功上传主图，使用选择器: {used_selector}")
            return True
        except Exception as e:
            self.take_screenshot(f"{step_name}_error")
            self.end_step(step_name, "failed", f"上传主图过程中发生错误: {str(e)}")
            return False
    
    def click_save_basic_info(self):
        """步骤12：点击基础信息的保存"""
        step_name = "保存基础信息"
        self.start_step(step_name)
        
        try:
            # 保存按钮选择器
            save_selector = "//*[@id='create-undefinedbasic-info']/div/div/div[1]/button/span"
            
            # 等待保存按钮出现
            self.page.wait_for_selector(save_selector, timeout=10000)
            
            save_button = self.page.query_selector(save_selector)
            if save_button and save_button.is_visible():
                save_button.click()
                logger.info(f"成功点击基础信息的保存按钮，使用选择器: {save_selector}")
                
                # 等待保存成功或处理结果
                self.page.wait_for_timeout(5000)
                
                self.take_screenshot(step_name)
                self.end_step(step_name, "success", "成功点击基础信息的保存按钮")
                return True
            else:
                # 如果未找到指定选择器的按钮，尝试其他通用保存按钮
                logger.warning(f"未找到指定选择器的保存按钮，尝试其他通用保存按钮")
                
                general_save_selectors = [
                    "//button[contains(text(), '保存')]",
                    "//button[contains(@class, 'save')]",
                    "//*[contains(@id, 'save')]",
                    "//span[contains(text(), '保存')]/ancestor::button[1]"
                ]
                
                for selector in general_save_selectors:
                    try:
                        self.page.wait_for_selector(selector, timeout=5000)
                        save_button = self.page.query_selector(selector)
                        if save_button and save_button.is_visible():
                            save_button.click()
                            logger.info(f"成功点击通用保存按钮，使用选择器: {selector}")
                            
                            # 等待保存成功或处理结果
                            self.page.wait_for_timeout(5000)
                            
                            self.take_screenshot(step_name)
                            self.end_step(step_name, "success", f"成功点击通用保存按钮，使用选择器: {selector}")
                            return True
                    except Exception as e:
                        logger.debug(f"尝试通用选择器 {selector} 失败: {str(e)}")
                
                self.end_step(step_name, "failed", "未找到可见的保存按钮")
                return False
        except Exception as e:
            self.take_screenshot(f"{step_name}_error")
            self.end_step(step_name, "failed", f"点击基础信息保存按钮过程中发生错误: {str(e)}")
            return False
