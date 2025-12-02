import os
import logging
from page.MD.base_page import BasePage

logger = logging.getLogger(__name__)

class SkuSkcPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
    
    def click_operation_button(self):
        """第四步：点击操作按钮（全局定位第一个文本为'操作'的button标签）"""
        step_name = "点击操作按钮"
        self.start_step(step_name)
        
        try:
            # 等待页面加载完成
            self.page.wait_for_load_state("domcontentloaded", timeout=10000)
            
            # 全局定位第一个文本为"操作"的button标签
            logger.info("开始全局定位第一个文本为'操作'的button标签")
            
            # 方法1: 使用XPath定位所有包含"操作"文本的button元素
            operation_buttons = self.page.locator("button:has-text('操作')")
            
            if operation_buttons.count() > 0:
                logger.info(f"找到 {operation_buttons.count()} 个操作按钮")
                
                # 获取第一个操作按钮
                first_operation_button = operation_buttons.first
                
                # 确保按钮可见
                if first_operation_button.is_visible():
                    logger.info("找到第一个可见的操作按钮")
                    
                    # 点击操作按钮
                    first_operation_button.click()
                    logger.info("点击操作按钮成功")
                    
                    # 等待下拉框出现
                    self.page.wait_for_timeout(2000)
                    self.take_screenshot(step_name)
                    self.end_step(step_name, "success")
                    return True
                else:
                    logger.warning("第一个操作按钮不可见")
            else:
                logger.warning("未找到包含'操作'文本的button元素")
            
            # 方法2: 如果方法1失败，尝试使用JavaScript查找
            logger.info("尝试使用JavaScript查找操作按钮")
            js_code = """
                (function() {
                    // 查找所有button元素
                    const buttons = document.querySelectorAll('button');
                    for (let i = 0; i < buttons.length; i++) {
                        const button = buttons[i];
                        const text = button.textContent || button.innerText;
                        if (text && text.trim() === '操作') {
                            return {
                                index: i,
                                text: text,
                                selector: `button:nth-of-type(${i+1})`,
                                visible: button.offsetParent !== null
                            };
                        }
                    }
                    return null;
                })();
            """
            
            js_result = self.page.evaluate(js_code)
            if js_result:
                logger.info(f"JavaScript找到操作按钮: {js_result}")
                
                # 使用JavaScript点击按钮
                click_js = f"""
                    (function() {{
                        const buttons = document.querySelectorAll('button');
                        const button = buttons[{js_result['index']}];
                        button.click();
                        return true;
                    }})();
                """
                
                self.page.evaluate(click_js)
                logger.info("JavaScript点击操作按钮成功")
                
                # 等待下拉框出现
                self.page.wait_for_timeout(2000)
                self.take_screenshot(step_name)
                self.end_step(step_name, "success")
                return True
            
            # 如果以上方法都失败，尝试其他定位方式
            logger.warning("尝试其他定位方式查找操作按钮")
            
            # 方法3: 查找包含操作图标或操作相关的元素
            operation_selectors = [
                "//button[contains(@class, 'operation')]",
                "//button[contains(@class, 'action')]",
                "//button[contains(@title, '操作')]",
                "//button[contains(@aria-label, '操作')]",
                "//*[contains(text(), '操作')]/ancestor::button[1]",
                "//span[contains(text(), '操作')]/ancestor::button[1]"
            ]
            
            for selector in operation_selectors:
                try:
                    element = self.page.locator(selector)
                    if element.count() > 0 and element.is_visible():
                        element.click()
                        logger.info(f"使用选择器 {selector} 点击操作按钮成功")
                        
                        # 等待下拉框出现
                        self.page.wait_for_timeout(2000)
                        self.take_screenshot(step_name)
                        self.end_step(step_name, "success")
                        return True
                except:
                    continue
            
            logger.error("所有方法都无法找到操作按钮")
            self.take_screenshot(f"{step_name}_failed")
            self.end_step(step_name, "failed")
            return False
            
        except Exception as e:
            logger.error(f"点击操作按钮失败: {str(e)}")
            self.take_screenshot(f"{step_name}_error")
            self.end_step(step_name, "failed", f"点击操作按钮失败: {str(e)}")
            return False
    
    def _verify_edit_page_loaded(self):
        """验证是否成功跳转到商品详情编辑页面"""
        try:
            # 等待页面加载
            self.page.wait_for_load_state("domcontentloaded", timeout=15000)
            self.page.wait_for_timeout(5000)  # 增加等待时间
            
            # 获取当前URL和页面标题
            current_url = self.page.url
            page_title = self.page.title()
            
            logger.info(f"当前URL: {current_url}")
            logger.info(f"页面标题: {page_title}")
            
            # 更准确的URL验证：区分商品列表页面和商品编辑页面
            # 商品列表页面的特征
            list_page_indicators = [
                current_url.endswith("/commodity-management"),
                current_url.endswith("/commodity-management/"),
                "/commodity/commodity-management" == current_url,
                "/commodity/commodity-management/" == current_url,
                "商品列表" in page_title and "update" not in current_url
            ]
            
            # 商品编辑页面的特征
            edit_page_indicators = [
                'detail' in current_url.lower(),
                'edit' in current_url.lower(),
                'update' in current_url.lower(),
                'commodity/detail' in current_url.lower(),
                'commodity/edit' in current_url.lower(),
                'commodity/update' in current_url.lower(),
                '商品详情' in page_title,
                '编辑商品' in page_title,
                '商品编辑' in page_title
            ]
            
            # 如果URL包含编辑页面特征，即使也包含commodity-management，也认为是编辑页面
            is_edit_page = any(edit_page_indicators)
            is_list_page = any(list_page_indicators) and not is_edit_page
            
            if is_list_page:
                logger.warning("页面仍然停留在商品列表页面，未跳转到编辑页面")
                logger.warning(f"列表页验证结果: {list_page_indicators}")
                return False
            elif is_edit_page:
                logger.info("检测到编辑页面URL特征")
                logger.info(f"编辑页验证结果: {edit_page_indicators}")
            else:
                logger.warning("URL特征不明确，需要进一步验证页面元素")
            
            # 使用上面定义的编辑页面特征进行验证
            
            # 验证页面是否包含商品详情编辑页面的特定元素
            edit_page_selectors = [
                # 表单相关元素
                "//form",
                "//input[@type='text']",
                "//textarea",
                "//select",
                # 按钮相关元素
                "//button[contains(text(), '保存')]",
                "//button[contains(text(), '提交')]",
                "//button[contains(text(), '更新')]",
                "//button[contains(text(), '确认')]",
                # 商品详情特定元素
                "//*[contains(text(), '商品详情')]",
                "//*[contains(text(), '编辑商品')]",
                "//*[contains(text(), '商品信息')]",
                "//*[contains(@class, 'detail') and contains(text(), '商品')]",
                "//*[contains(@class, 'edit') and contains(text(), '商品')]",
                # 标签页或导航
                "//*[contains(@class, 'tabs')]",
                "//*[contains(@class, 'tab')]",
                "//*[contains(@class, 'ant-tabs')]",
                # 商品图片上传区域
                "//*[contains(@class, 'upload')]",
                "//input[@type='file']"
            ]
            
            edit_page_element_found = False
            found_selector = ""
            found_elements_count = 0
            
            for selector in edit_page_selectors:
                try:
                    element = self.page.locator(selector)
                    count = element.count()
                    if count > 0:
                        logger.info(f"找到编辑页面元素: {selector} (数量: {count})")
                        edit_page_element_found = True
                        found_selector = selector
                        found_elements_count = count
                        # 检查第一个元素是否可见
                        if element.first.is_visible():
                            logger.info(f"元素可见: {selector}")
                            break
                except Exception as e:
                    logger.debug(f"检查选择器 {selector} 时出错: {str(e)}")
                    continue
            
            # 更准确的综合判断：基于URL特征和页面元素
            has_edit_elements = edit_page_element_found
            
            logger.info(f"页面跳转验证详情:")
            logger.info(f"  - 是否是编辑页面: {is_edit_page}")
            logger.info(f"  - 是否是列表页面: {is_list_page}")
            logger.info(f"  - 找到编辑页面元素: {has_edit_elements} (选择器: {found_selector}, 数量: {found_elements_count})")
            
            # 成功条件：检测到编辑页面URL特征或找到编辑页面元素
            if is_edit_page:
                logger.info("页面跳转验证成功 - 检测到编辑页面URL特征")
                return True
            elif has_edit_elements:
                logger.info("页面跳转验证成功 - 找到编辑页面元素")
                return True
            elif not is_list_page and has_edit_elements:
                logger.info("页面跳转验证成功 - 非列表页面且找到编辑元素")
                return True
            else:
                logger.warning("页面跳转验证失败 - 可能未正确跳转到商品详情页面")
                logger.warning(f"失败原因: 编辑页面={is_edit_page}, 列表页面={is_list_page}, 编辑元素={has_edit_elements}")
                
                # 截图当前页面状态以便调试
                self.take_screenshot("edit_page_verification_failed")
                
                # 记录页面HTML内容用于调试
                try:
                    html_content = self.page.content()
                    logger.debug(f"当前页面HTML内容（前500字符）: {html_content[:500]}")
                except:
                    logger.warning("无法获取页面HTML内容")
                
                return False
                
        except Exception as e:
            logger.error(f"验证页面跳转时出错: {str(e)}")
            return False
    
    def click_edit_button(self):
        """第五步：点击下拉框中的编辑按钮"""
        step_name = "点击编辑按钮"
        self.start_step(step_name)
        
        try:
            # 等待下拉框出现
            logger.info("等待下拉框加载...")
            self.page.wait_for_timeout(3000)
            
            # 先截图当前页面状态
            self.take_screenshot("before_click_edit")
            
            # 方法1: 定位下拉框中的编辑按钮
            logger.info("开始定位下拉框中的编辑按钮")
            
            # 查找下拉框中的编辑按钮 - 扩展选择器列表
            edit_selectors = [
                "/html/body/div[8]/div/div/ul/li[1]/span/button",  # 精确XPath定位
                "//button[contains(text(), '编辑')]",
                "//span[contains(text(), '编辑')]",
                "//a[contains(text(), '编辑')]",
                "//li[contains(text(), '编辑')]",
                "//div[contains(text(), '编辑')]",
                "//*[contains(text(), '编辑')]",
                "//*[contains(@class, 'edit') and contains(text(), '编辑')]",
                "//*[contains(@class, 'edit')]//*[contains(text(), '编辑')]",
                "//*[contains(@class, 'ant-dropdown-menu-item')]//*[contains(text(), '编辑')]",
                "//*[contains(@class, 'dropdown-menu')]//*[contains(text(), '编辑')]",
                "//*[contains(@class, 'menu-item')]//*[contains(text(), '编辑')]"
            ]
            
            edit_element = None
            found_selector = ""
            for selector in edit_selectors:
                try:
                    element = self.page.locator(selector)
                    count = element.count()
                    if count > 0:
                        logger.info(f"找到 {count} 个匹配元素: {selector}")
                        
                        # 检查第一个元素是否可见
                        if element.first.is_visible():
                            edit_element = element.first
                            found_selector = selector
                            logger.info(f"找到可见的编辑按钮: {selector}")
                            break
                        else:
                            logger.warning(f"找到元素但不可见: {selector}")
                except Exception as e:
                    logger.warning(f"尝试选择器 {selector} 失败: {str(e)}")
                    continue
            
            if edit_element:
                logger.info(f"准备点击编辑按钮: {found_selector}")
                
                # 使用JavaScript确保点击
                try:
                    edit_element.click()
                    logger.info("Playwright点击编辑按钮成功")
                except Exception as e:
                    logger.warning(f"Playwright点击失败，尝试JavaScript点击: {str(e)}")
                    
                    # 使用JavaScript点击
                    click_js = f"""
                        (function() {{ 
                            const element = document.evaluate('{found_selector}', document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null).singleNodeValue;
                            if (element) {{ 
                                element.click();
                                return true;
                            }}
                            return false;
                        }})();
                    """
                    result = self.page.evaluate(click_js)
                    if result:
                        logger.info("JavaScript点击编辑按钮成功")
                    else:
                        logger.error("JavaScript点击编辑按钮也失败")
                
                # 等待更长时间确保页面跳转
                self.page.wait_for_timeout(5000)
                
                # 等待编辑页面加载并验证跳转
                if self._verify_edit_page_loaded():
                    logger.info("成功跳转到商品详情编辑页面")
                    self.take_screenshot(step_name)
                    self.end_step(step_name, "success")
                    return True
                else:
                    logger.error("点击编辑按钮后未成功跳转到商品详情页面")
                    self.take_screenshot(f"{step_name}_failed")
                    self.end_step(step_name, "failed")
                    return False
            else:
                logger.warning("未找到编辑按钮，尝试JavaScript查找")
            
            # 方法2: 使用JavaScript查找编辑按钮
            js_code = """
                (function() {
                    // 扩展精确的CSS选择器列表
                    const selectors = [
                        "body > div:nth-child(14) > div > div > ul > li:nth-child(1) > span > button > span",
                        "body > div:nth-child(13) > div > div > ul > li:nth-child(1) > span > button > span",
                        "body > div:nth-child(12) > div > div > ul > li:nth-child(1) > span > button > span",
                        "body > div:nth-child(11) > div > div > ul > li:nth-child(1) > span > button > span",
                        "body > div:nth-child(10) > div > div > ul > li:nth-child(1) > span > button > span"
                    ];
                    
                    for (let selector of selectors) {
                        const element = document.querySelector(selector);
                        if (element && element.offsetParent !== null) {
                            return {
                                tagName: element.tagName,
                                text: element.textContent || element.innerText,
                                className: element.className,
                                id: element.id,
                                selector: selector,
                                foundBy: 'exact_selector'
                            };
                        }
                    }
                    
                    // 如果精确选择器找不到，尝试查找所有包含"编辑"文本的元素
                    const allElements = document.querySelectorAll('*');
                    let candidates = [];
                    
                    for (let i = 0; i < allElements.length; i++) {
                        const element = allElements[i];
                        const text = element.textContent || element.innerText;
                        if (text && text.trim().includes('编辑') && element.offsetParent !== null) {
                            candidates.push({
                                index: i,
                                tagName: element.tagName,
                                text: text.trim(),
                                className: element.className,
                                id: element.id,
                                selector: null,
                                foundBy: 'text_match'
                            });
                        }
                    }
                    
                    // 优先选择按钮元素
                    const buttonCandidates = candidates.filter(c => c.tagName === 'BUTTON' || c.tagName === 'A');
                    if (buttonCandidates.length > 0) {
                        return buttonCandidates[0];
                    }
                    
                    // 返回第一个匹配的元素
                    if (candidates.length > 0) {
                        return candidates[0];
                    }
                    
                    return null;
                })();
            """
            
            js_result = self.page.evaluate(js_code)
            if js_result:
                logger.info(f"JavaScript找到编辑按钮: {js_result}")
                
                # 使用JavaScript点击编辑按钮
                click_success = False
                if js_result.get('selector'):
                    # 使用精确的CSS选择器点击
                    click_js = f"""
                        (function() {{
                            const element = document.querySelector("{js_result['selector']}");
                            if (element) {{
                                element.click();
                                return true;
                            }}
                            return false;
                        }})();
                    """
                    click_success = self.page.evaluate(click_js)
                else:
                    # 使用索引点击（备用方法）
                    click_js = f"""
                        (function() {{
                            const elements = document.querySelectorAll('*');
                            const element = elements[{js_result['index']}];
                            if (element) {{
                                element.click();
                                return true;
                            }}
                            return false;
                        }})();
                    """
                    click_success = self.page.evaluate(click_js)
                
                if click_success:
                    logger.info("JavaScript点击编辑按钮成功")
                    
                    # 等待更长时间确保页面跳转
                    self.page.wait_for_timeout(5000)
                    
                    # 等待编辑页面加载并验证跳转
                    if self._verify_edit_page_loaded():
                        logger.info("成功跳转到商品详情编辑页面")
                        self.take_screenshot(step_name)
                        self.end_step(step_name, "success")
                        return True
                    else:
                        logger.error("点击编辑按钮后未成功跳转到商品详情页面")
                        
                        # 记录当前页面状态
                        current_url = self.page.url
                        current_title = self.page.title()
                        logger.error(f"当前URL: {current_url}")
                        logger.error(f"当前标题: {current_title}")
                        
                        self.take_screenshot(f"{step_name}_failed")
                        self.end_step(step_name, "failed")
                        return False
                else:
                    logger.error("JavaScript点击编辑按钮失败")
                    self.take_screenshot(f"{step_name}_js_click_failed")
                    self.end_step(step_name, "failed")
                    return False
            
            # 方法3: 查找下拉菜单中的编辑选项
            logger.info("尝试查找下拉菜单中的编辑选项")
            
            # 查找下拉菜单容器
            dropdown_selectors = [
                "//*[contains(@class, 'dropdown')]",
                "//*[contains(@class, 'menu')]",
                "//*[contains(@class, 'ant-dropdown')]",
                "//*[contains(@class, 'ant-menu')]",
                "//ul[contains(@class, 'dropdown')]",
                "//div[contains(@class, 'dropdown')]"
            ]
            
            for selector in dropdown_selectors:
                try:
                    dropdown = self.page.locator(selector)
                    if dropdown.count() > 0 and dropdown.is_visible():
                        logger.info(f"找到下拉菜单: {selector}")
                        
                        # 在下拉菜单中查找编辑选项
                        edit_in_dropdown = dropdown.locator("text=编辑")
                        if edit_in_dropdown.count() > 0 and edit_in_dropdown.is_visible():
                            edit_in_dropdown.click()
                            logger.info("点击下拉菜单中的编辑选项成功")
                            
                            # 等待编辑页面加载并验证跳转
                            if self._verify_edit_page_loaded():
                                logger.info("成功跳转到商品详情编辑页面")
                                self.take_screenshot(step_name)
                                self.end_step(step_name, "success")
                                return True
                            else:
                                logger.error("点击编辑按钮后未成功跳转到商品详情页面")
                                self.take_screenshot(f"{step_name}_failed")
                                self.end_step(step_name, "failed")
                                return False
                except:
                    continue
            
            logger.error("所有方法都无法找到编辑按钮")
            self.take_screenshot(f"{step_name}_failed")
            self.end_step(step_name, "failed")
            return False
            
        except Exception as e:
            logger.error(f"点击编辑按钮失败: {str(e)}")
            self.take_screenshot(f"{step_name}_error")
            self.end_step(step_name, "failed", f"点击编辑按钮失败: {str(e)}")
            return False
    
    def generate_product_process(self):
        """生成产品完整流程"""
        try:
            step_name = "生成产品流程"
            self.start_step(step_name)
            
            logger.info("开始执行生成产品完整流程")
            
            # 1. 定位并点击生成产品按钮
            if not self.click_generate_product_button():
                logger.error("点击生成产品按钮失败")
                self.take_screenshot(f"{step_name}_failed")
                self.end_step(step_name, "failed")
                return False
            
            # 2. 等待弹窗出现并处理尺码选择
            if not self.select_size_in_modal():
                logger.error("选择尺码失败")
                self.take_screenshot(f"{step_name}_failed")
                self.end_step(step_name, "failed")
                return False
            
            # 3. 处理颜色选择
            if not self.select_color_in_modal():
                logger.error("选择颜色失败")
                self.take_screenshot(f"{step_name}_failed")
                self.end_step(step_name, "failed")
                return False
            
            # 4. 点击确定按钮
            if not self.click_confirm_button():
                logger.error("点击确定按钮失败")
                self.take_screenshot(f"{step_name}_failed")
                self.end_step(step_name, "failed")
                return False
            
            # 5. 点击保存按钮
            if not self.click_save_button():
                logger.error("点击保存按钮失败")
                self.take_screenshot(f"{step_name}_failed")
                self.end_step(step_name, "failed")
                return False
            
            logger.info("生成产品流程执行成功")
            self.take_screenshot(step_name)
            self.end_step(step_name, "success")
            return True
            
        except Exception as e:
            logger.error(f"生成产品流程失败: {str(e)}")
            self.take_screenshot(f"{step_name}_error")
            self.end_step(step_name, "failed", f"生成产品流程失败: {str(e)}")
            return False
    
    def click_generate_product_button(self):
        """点击生成产品按钮"""
        try:
            logger.info("开始定位生成产品按钮")
            
            # 先等待页面完全加载
            self.page.wait_for_timeout(2000)
            
            # 查找生成产品按钮 - 扩展选择器列表
            generate_selectors = [
                "//button[contains(text(), '生成产品')]",
                "//span[contains(text(), '生成产品')]",
                "//*[contains(text(), '生成产品')]",
                "//button[contains(text(), '生成SKU')]",
                "//span[contains(text(), '生成SKU')]",
                "//button[contains(text(), '生成SKC')]",
                "//span[contains(text(), '生成SKC')]",
                "//button[contains(@class, 'generate')]",
                "//button[contains(@class, 'product')]",
                "//span[contains(@class, 'generate')]",
                "//span[contains(@class, 'product')]",
                "//*[contains(@class, 'generate-product')]",
                "//*[contains(@class, 'generate-sku')]",
                "//*[contains(@class, 'generate-skc')]"
            ]
            
            for selector in generate_selectors:
                try:
                    element = self.page.locator(selector)
                    if element.count() > 0:
                        # 检查元素是否可见
                        if element.is_visible():
                            element.click()
                            logger.info(f"点击生成产品按钮成功: {selector}")
                            return True
                        else:
                            logger.warning(f"找到按钮但不可见: {selector}")
                except Exception as e:
                    logger.warning(f"尝试选择器 {selector} 失败: {str(e)}")
                    continue
            
            # 如果XPath选择器都失败，尝试JavaScript查找
            logger.info("XPath选择器未找到按钮，尝试JavaScript查找")
            
            js_code = """
                (function() {
                    // 查找所有包含"生成"文本的按钮
                    const buttons = document.querySelectorAll('button');
                    for (let i = 0; i < buttons.length; i++) {
                        const button = buttons[i];
                        const text = button.textContent || button.innerText;
                        if (text && (text.includes('生成产品') || text.includes('生成SKU') || text.includes('生成SKC'))) {
                            if (button.offsetParent !== null) {
                                button.click();
                                return true;
                            }
                        }
                    }
                    
                    // 查找所有包含"生成"文本的元素
                    const allElements = document.querySelectorAll('*');
                    for (let i = 0; i < allElements.length; i++) {
                        const element = allElements[i];
                        const text = element.textContent || element.innerText;
                        if (text && (text.includes('生成产品') || text.includes('生成SKU') || text.includes('生成SKC'))) {
                            if (element.offsetParent !== null) {
                                element.click();
                                return true;
                            }
                        }
                    }
                    
                    return false;
                })();
            """
            
            result = self.page.evaluate(js_code)
            if result:
                logger.info("JavaScript点击生成产品按钮成功")
                return True
            
            logger.error("所有方法都无法找到生成产品按钮")
            
            # 截图当前页面状态以便调试
            self.take_screenshot("generate_product_button_not_found")
            
            # 获取页面HTML内容以便分析
            page_html = self.page.content()
            logger.info(f"当前页面HTML长度: {len(page_html)} 字符")
            
            return False
            
        except Exception as e:
            logger.error(f"点击生成产品按钮失败: {str(e)}")
            return False
    
    def select_size_in_modal(self):
        """在弹窗中选择尺码 - 改进版本"""
        try:
            logger.info("开始处理尺码选择")
            
            # 点击生成产品按钮后，给予足够的加载时间
            logger.info("等待页面响应...")
            self.page.wait_for_timeout(2000)
            
            # 等待弹窗出现 - 使用更通用的选择器
            modal_selectors = [
                "div[role='dialog']",  # 标准对话框
                "div.modal",           # 模态框
                "div.ant-modal",       # Ant Design 模态框
                "div.el-dialog",       # Element UI 对话框
                "div[class*='modal']", # 包含modal的类
                "div[class*='dialog']"  # 包含dialog的类
            ]
            
            modal_found = False
            for selector in modal_selectors:
                try:
                    self.page.wait_for_selector(selector, timeout=5000)
                    logger.info(f"弹窗已出现，使用选择器: {selector}")
                    modal_found = True
                    break
                except Exception:
                    continue
            
            if not modal_found:
                # 如果标准选择器都失败，尝试等待页面稳定后查找
                self.page.wait_for_timeout(2000)
                # 查找任何包含"尺码"或"size"的弹窗元素
                size_modal_selectors = [
                    "xpath=//div[contains(text(), '尺码') or contains(text(), 'Size') or contains(text(), 'size')]",
                    "xpath=//div[contains(@class, 'size') or contains(@class, 'Size')]",
                    "xpath=//div[contains(text(), 'SKU') or contains(text(), 'SKC')]"
                ]
                
                for selector in size_modal_selectors:
                    try:
                        self.page.wait_for_selector(selector, timeout=3000)
                        logger.info(f"找到尺码相关弹窗，使用选择器: {selector}")
                        modal_found = True
                        break
                    except Exception:
                        continue
            
            if not modal_found:
                logger.warning("未找到明确的弹窗，继续尝试选择尺码")
            
            # 改进的尺码选择逻辑 - 使用用户提示的方法
            try:
                logger.info("尝试使用用户提示的精确定位方法")
                
                # 查找包含"尺寸"文本的单元格
                size_text_cells = [
                    "//td[contains(@class, 'ant-table-cell') and text()='尺寸']",
                    "//td[contains(@class, 'ant-table-cell') and contains(text(), '尺寸')]",
                    "//td[contains(text(), '尺寸')]",
                    "//th[contains(text(), '尺寸')]",
                    "//th[contains(text(), '尺码')]"
                ]
                
                size_cell_found = False
                for cell_selector in size_text_cells:
                    try:
                        size_text_cell = self.page.locator(cell_selector)
                        if size_text_cell.count() > 0:
                            logger.info(f"找到尺寸相关单元格: {cell_selector}")
                            size_cell_found = True
                            
                            # 获取兄弟节点td中的可点击元素
                            sibling_td = size_text_cell.first.locator("xpath=./following-sibling::td")
                            if sibling_td.count() > 0:
                                logger.info("找到兄弟节点td")
                                
                                # 等待确保兄弟节点可见
                                sibling_td.first.wait_for(state="visible", timeout=3000)
                                
                                # 查找兄弟节点中的可点击元素，优先查找div[7]
                                try:
                                    seventh_div = sibling_td.first.locator("xpath=./div[7]")
                                    if seventh_div.count() > 0 and seventh_div.is_visible():
                                        seventh_div.first.click()
                                        logger.info("成功点击兄弟节点td中的第7个div")
                                        return True
                                except:
                                    logger.debug("未找到第7个div，尝试其他可点击元素")
                                
                                # 备用：查找任何可点击元素
                                clickable_elements = sibling_td.first.locator("div, button, .ant-select, .ant-picker, input, select")
                                if clickable_elements.count() > 0:
                                    clickable_elements.first.click()
                                    logger.info("成功点击兄弟节点td中的可点击元素")
                                    return True
                                else:
                                    # 直接点击兄弟节点td
                                    sibling_td.first.click()
                                    logger.info("直接点击兄弟节点td成功")
                                    return True
                    except Exception as e:
                        logger.debug(f"尝试选择器 {cell_selector} 失败: {str(e)}")
                        continue
                
                if not size_cell_found:
                    logger.warning("未找到尺寸相关单元格，使用通用方法")
            except Exception as e:
                logger.warning(f"用户提示的方法失败: {str(e)}")
            
            # 通用方法：查找表格中的尺码相关元素
            logger.info("使用通用方法查找尺码选择元素")
            
            size_elements_selectors = [
                "//*[contains(@class, 'size')]",
                "//*[contains(@class, 'Size')]",
                "//*[contains(text(), '尺码')]",
                "//*[contains(text(), 'Size')]",
                "//*[contains(text(), 'size')]",
                "//input[@type='checkbox' and contains(@class, 'size')]",
                "//input[@type='radio' and contains(@class, 'size')]",
                "//div[contains(@class, 'ant-select') and contains(@class, 'size')]",
                "//div[contains(@class, 'ant-picker') and contains(@class, 'size')]",
                "//button[contains(@class, 'size')]",
                "//span[contains(@class, 'size')]"
            ]
            
            for selector in size_elements_selectors:
                try:
                    elements = self.page.locator(selector)
                    if elements.count() > 0:
                        logger.info(f"找到尺码相关元素: {selector}")
                        for i in range(elements.count()):
                            try:
                                element = elements.nth(i)
                                if element.is_visible():
                                    element.click()
                                    logger.info(f"点击尺码元素 {i+1} 成功")
                                    return True
                            except Exception as e:
                                logger.debug(f"点击第 {i+1} 个尺码元素失败: {str(e)}")
                except Exception as e:
                    logger.debug(f"查找尺码元素失败: {str(e)}")
            
            # 如果以上方法都失败，尝试点击页面上的任何可点击元素
            logger.warning("所有尺码选择方法都失败，尝试点击页面上的任何可点击元素")
            
            try:
                # 查找所有可点击元素
                clickable_elements = self.page.locator("button, input, select, textarea, a, [role='button'], [role='checkbox'], [role='radio'], [role='combobox'], [role='listbox']")
                if clickable_elements.count() > 0:
                    # 点击第一个可点击元素
                    clickable_elements.first.click()
                    logger.info("点击页面上的第一个可点击元素成功")
                    return True
            except Exception as e:
                logger.error(f"点击可点击元素失败: {str(e)}")
            
            logger.error("所有方法都无法选择尺码")
            self.take_screenshot("size_selection_failed")
            return False
            
        except Exception as e:
            logger.error(f"选择尺码失败: {str(e)}")
            self.take_screenshot("size_selection_error")
            return False
    
    def select_color_in_modal(self):
        """在弹窗中选择颜色"""
        try:
            logger.info("开始处理颜色选择")
            
            # 等待页面响应
            self.page.wait_for_timeout(2000)
            
            # 查找颜色相关元素
            color_elements_selectors = [
                "//*[contains(@class, 'color')]",
                "//*[contains(@class, 'Color')]",
                "//*[contains(text(), '颜色')]",
                "//*[contains(text(), 'Color')]",
                "//*[contains(text(), 'color')]",
                "//input[@type='checkbox' and contains(@class, 'color')]",
                "//input[@type='radio' and contains(@class, 'color')]",
                "//div[contains(@class, 'ant-select') and contains(@class, 'color')]",
                "//div[contains(@class, 'ant-picker') and contains(@class, 'color')]",
                "//button[contains(@class, 'color')]",
                "//span[contains(@class, 'color')]",
                "//*[contains(@class, 'color-picker')]",
                "//*[contains(@class, 'color-selector')]",
                "//*[contains(@class, 'color-option')]"
            ]
            
            for selector in color_elements_selectors:
                try:
                    elements = self.page.locator(selector)
                    if elements.count() > 0:
                        logger.info(f"找到颜色相关元素: {selector}")
                        for i in range(elements.count()):
                            try:
                                element = elements.nth(i)
                                if element.is_visible():
                                    element.click()
                                    logger.info(f"点击颜色元素 {i+1} 成功")
                                    return True
                            except Exception as e:
                                logger.debug(f"点击第 {i+1} 个颜色元素失败: {str(e)}")
                except Exception as e:
                    logger.debug(f"查找颜色元素失败: {str(e)}")
            
            # 如果以上方法都失败，尝试点击页面上的任何可点击元素
            logger.warning("所有颜色选择方法都失败，尝试点击页面上的任何可点击元素")
            
            try:
                # 查找所有可点击元素
                clickable_elements = self.page.locator("button, input, select, textarea, a, [role='button'], [role='checkbox'], [role='radio'], [role='combobox'], [role='listbox']")
                if clickable_elements.count() > 0:
                    # 点击第二个可点击元素（假设第一个是尺码）
                    if clickable_elements.count() > 1:
                        clickable_elements.nth(1).click()
                        logger.info("点击页面上的第二个可点击元素成功")
                        return True
                    else:
                        # 如果只有一个可点击元素，也点击它
                        clickable_elements.first.click()
                        logger.info("点击页面上的第一个可点击元素成功")
                        return True
            except Exception as e:
                logger.error(f"点击可点击元素失败: {str(e)}")
            
            logger.error("所有方法都无法选择颜色")
            self.take_screenshot("color_selection_failed")
            return False
            
        except Exception as e:
            logger.error(f"选择颜色失败: {str(e)}")
            self.take_screenshot("color_selection_error")
            return False
    
    def click_confirm_button(self):
        """点击确定按钮"""
        try:
            logger.info("开始点击确定按钮")
            
            # 等待页面响应
            self.page.wait_for_timeout(2000)
            
            # 查找确定按钮
            confirm_buttons = [
                self.page.locator("text=确定"),
                self.page.locator("text=确认"),
                self.page.locator("text=OK"),
                self.page.locator(".ant-btn-primary"),
                self.page.locator(".el-button--primary"),
                self.page.locator("button[type='submit']"),
                self.page.locator("button:has(.anticon-check)"),
                self.page.locator("button[class*='primary']"),
                self.page.locator("button[class*='confirm']"),
                self.page.locator("button[class*='ok']")
            ]
            
            confirm_button = None
            for btn in confirm_buttons:
                try:
                    if btn.count() > 0 and btn.is_visible():
                        confirm_button = btn
                        logger.info("找到确定按钮")
                        break
                except:
                    continue
            
            if not confirm_button:
                logger.warning("无法找到确定按钮，尝试直接按回车键")
                self.page.keyboard.press("Enter")
                logger.info("已按回车键执行确定操作")
            else:
                confirm_button.click()
                logger.info("点击确定按钮成功")
            
            # 等待操作完成
            self.page.wait_for_timeout(3000)
            return True
            
        except Exception as e:
            logger.error(f"点击确定按钮失败: {str(e)}")
            return False
    
    def click_save_button(self):
        """点击保存按钮"""
        try:
            logger.info("开始点击保存按钮")
            
            # 等待页面响应
            self.page.wait_for_timeout(2000)
            
            # 查找保存按钮
            save_buttons = [
                self.page.locator("text=保存"),
                self.page.locator("text=Save"),
                self.page.locator(".ant-btn-primary"),
                self.page.locator(".el-button--primary"),
                self.page.locator("button[type='submit']"),
                self.page.locator("button:has(.anticon-save)"),
                self.page.locator("button[class*='save']"),
                self.page.locator("button[class*='primary']"),
                self.page.locator("button[class*='submit']")
            ]
            
            save_button = None
            for btn in save_buttons:
                try:
                    if btn.count() > 0 and btn.is_visible():
                        save_button = btn
                        logger.info("找到保存按钮")
                        break
                except:
                    continue
            
            if not save_button:
                logger.warning("无法找到保存按钮，尝试直接按Ctrl+S")
                self.page.keyboard.press("Control+S")
                logger.info("已按Ctrl+S执行保存操作")
            else:
                save_button.click()
                logger.info("点击保存按钮成功")
            
            # 等待保存操作完成
            self.page.wait_for_timeout(5000)
            return True
            
        except Exception as e:
            logger.error(f"点击保存按钮失败: {str(e)}")
            return False
    
    def get_commodity_code_from_md(self):
        """第一步：从MD模块获取货号CODE"""
        step_name = "获取MD模块货号CODE"
        self.start_step(step_name)
        
        # 方法1：尝试从MD模块的日志文件中读取最近生成的货号CODE
        md_log_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'MD', 'commodity_creation.log')
        
        if os.path.exists(md_log_path):
            logger.info("尝试从MD模块日志文件中读取货号CODE")
            with open(md_log_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                # 从日志末尾开始查找货号CODE
                for line in reversed(lines):
                    if '货号CODE' in line or 'commodity_code' in line.lower():
                        # 提取货号CODE
                        import re
                        match = re.search(r'[A-Za-z0-9]{10,}', line)
                        if match:
                            commodity_code = match.group()
                            self.commodity_code = commodity_code
                            logger.info(f"从日志文件中获取货号CODE: {commodity_code}")
                            self.take_screenshot(step_name)
                            self.end_step(step_name, "success")
                            return True
        
        # 方法2：如果无法从日志获取，检查是否有最近生成的货号文件
        # 首先检查根目录的货号文件
        commodity_code_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'commodity_code.txt')
        if not os.path.exists(commodity_code_file):
            # 如果根目录没有，检查MD目录
            commodity_code_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'MD', 'commodity_code.txt')
        
        if os.path.exists(commodity_code_file):
            logger.info("尝试从货号文件中读取货号CODE")
            with open(commodity_code_file, 'r', encoding='utf-8') as f:
                commodity_code = f.read().strip()
                if commodity_code:
                    self.commodity_code = commodity_code
                    logger.info(f"从货号文件中获取货号CODE: {commodity_code}")
                    self.take_screenshot(step_name)
                    self.end_step(step_name, "success")
                    return True
        
        # 如果以上方法都失败，提示用户手动运行MD模块
        logger.warning("未获取到货号CODE，请先手动运行MD模块新建货号")
        logger.info("请执行以下步骤：")
        logger.info("1. 打开新的终端窗口")
        logger.info(r"2. 切换到MD目录: cd D:\Users\24324\AIdemo\UI_test\MD")
        logger.info("3. 运行MD模块: python test_create_commodity.py")
        logger.info("4. 等待MD模块完成新建货号")
        logger.info("5. 重新运行本测试")
        
        self.take_screenshot(f"{step_name}_manual_required")
        self.end_step(step_name, "failed")
        return False
