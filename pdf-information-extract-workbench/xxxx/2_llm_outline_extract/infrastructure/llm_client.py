"""LLM客户端封装"""

from langchain_openai import ChatOpenAI
from langchain.messages import HumanMessage


class LLMClient:
    """LLM客户端"""

    def __init__(
        self,
        model: str = "Qwen3-4B-Instruct-2507-outline-sft",
        base_url: str = "http://localhost:8000/v1",
        api_key: str = "empty",
        max_tokens: int = 10240 + 512,
        temperature: float = 0.1,
    ):
        """初始化LLM客户端

        Args:
            model: 模型名称
            base_url: API地址
            api_key: API密钥
            max_tokens: 最大输出token数
            temperature: 温度参数
        """
        self.model_name = model
        self.client = ChatOpenAI(
            model=model,
            api_key=api_key,
            base_url=base_url,
            max_tokens=max_tokens,
            temperature=temperature,
        )

    def invoke(self, prompt: str) -> str:
        """调用LLM

        Args:
            prompt: 提示词

        Returns:
            模型输出
        """
        messages = [HumanMessage(content=prompt)]
        return self.client.invoke(messages).content
