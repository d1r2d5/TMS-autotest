import os
import yaml
import logging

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

class ConfigLoader:
    """配置加载器类，用于加载配置文件"""
    
    def __init__(self, config_dir=None):
        """
        初始化配置加载器
        
        Args:
            config_dir: 配置文件目录，如果为None则使用默认目录
        """
        if config_dir is None:
            self.config_dir = os.path.join(os.getcwd(), 'config')
        else:
            self.config_dir = config_dir
        
        # 存储加载的配置
        self.login_config = None
        self.environment_config = None
        
        # 加载配置文件
        self.load_configs()
    
    def load_configs(self):
        """加载所有配置文件"""
        self.load_login_config()
        self.load_environment_config()
    
    def load_login_config(self):
        """加载登录配置文件"""
        login_config_path = os.path.join(self.config_dir, 'login_config.yaml')
        try:
            with open(login_config_path, 'r', encoding='utf-8') as f:
                self.login_config = yaml.safe_load(f)
            logger.info(f"登录配置已加载: {login_config_path}")
        except Exception as e:
            logger.error(f"加载登录配置失败: {str(e)}")
            raise
    
    def load_environment_config(self):
        """加载环境配置文件"""
        environment_config_path = os.path.join(self.config_dir, 'environment_config.yaml')
        try:
            with open(environment_config_path, 'r', encoding='utf-8') as f:
                self.environment_config = yaml.safe_load(f)
            logger.info(f"环境配置已加载: {environment_config_path}")
        except Exception as e:
            logger.error(f"加载环境配置失败: {str(e)}")
            raise
    
    def get_login_config(self):
        """获取登录配置"""
        return self.login_config['login'] if self.login_config else None
    
    def get_environment_config(self, env='test'):
        """获取指定环境的配置"""
        if self.environment_config and 'environments' in self.environment_config:
            return self.environment_config['environments'].get(env, None)
        return None
    
    def get_config(self, env='test'):
        """获取完整配置，包括登录配置和指定环境的配置"""
        login_config = self.get_login_config()
        env_config = self.get_environment_config(env)
        
        if login_config and env_config:
            return {
                'login': login_config,
                'environment': env_config
            }
        return None