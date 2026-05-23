from dataclasses import dataclass

@dataclass
class Config:
    # MiMo API 配置
    api_key: str = ""
    api_base: str = "https://api.xiaomimimo.com/v1"
    model: str = "MiMo-7B-RL"

    # 执行配置
    max_retries: int = 3
    timeout: int = 60
    max_concurrent: int = 5

    # 存储配置
    log_dir: str = "./logs"
    output_dir: str = "./output"

config = Config()
