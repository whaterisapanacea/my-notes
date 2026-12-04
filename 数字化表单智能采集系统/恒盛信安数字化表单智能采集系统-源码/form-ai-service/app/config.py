"""配置都收在这儿，省得到处翻代码找常量。

我一开始是把这些值直接写死在业务代码里的，后来发现换台机器就得改一遍，
太蠢了。pydantic-settings 会自动去读 .env，字段名就是环境变量名，
大小写不敏感，别问为啥，它天生就这么干的。
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # 这行是告诉 pydantic：去当前目录找 .env 文件，用 utf-8 读，
    # 多余的环境变量别报错，直接忽略。
    # extra="ignore" 挺关键的，服务器上环境变量一大堆，
    # 不忽略的话服务启动就炸，我在这上面浪费过一下午。
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # 内部调用令牌。main.py 里会拿请求头跟这个比，对不上就 403。
    # 这个默认值只能本地开发用，上线必须换，千万别偷懒。
    ai_internal_token: str = "dev-internal-token-change-me"

    # 大模型接口地址，OpenAI 兼容的那种。留空就等于没配，服务会走降级。
    # 注意末尾带不带斜杠都行，detectors 里会 rstrip 一下再拼路径。
    llm_base_url: str = ""

    # 大模型 Key。跟上面一样，空着就走纯规则，不会报错。
    llm_api_key: str = ""

    # 模型名字。默认先写 qwen，反正接口兼容，换别的模型也能跑。
    llm_model: str = "qwen2.5-14b-instruct"

    # 超时时间，单位秒。3 秒是我拍脑袋定的，
    # 再长的话用户提交会明显卡顿，再短模型又经常来不及返回。
    llm_timeout_seconds: int = 3

    # 重试次数。注意 detectors 里是按 range(max(1, 这个值)) 来循环的，
    # 填 0 也至少会跑一次，别在那边改成花里胡哨的逻辑。
    llm_max_retries: int = 2

    # 提示词版本号，会原样塞进响应里，方便后面对账。
    # 改了提示词记得把这个也改一下，不然查问题的时候对不上号。
    prompt_version: str = "v1.0"


# 全局就这一个实例，别处都是 from .config import settings
settings = Settings()
