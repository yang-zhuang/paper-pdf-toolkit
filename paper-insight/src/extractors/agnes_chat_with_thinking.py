import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()

# 接口基础配置
AGNES_API_URL = "https://apihub.agnes-ai.com/v1/chat/completions"

# Agnes 模型分类
TEXT_MODELS = {
    "agnes-2.0-flash": "文本生成（快速）",
    "agnes-2.0-plus": "文本生成（增强）",
}
IMAGE_MODELS = {
    "agnes-image": "图片生成",
}
VIDEO_MODELS = {
    "agnes-video": "视频生成",
}


def _get_headers():
    api_key = os.getenv("AGNES_API_KEY")
    if not api_key:
        raise ValueError("AGNES_API_KEY is not set. Please set it in .env")
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }


def _check_model_type(model):
    """校验模型类型，仅允许文本生成模型"""
    if model in TEXT_MODELS:
        return "text"
    if model in IMAGE_MODELS:
        raise ValueError(
            f"Model '{model}' is an image generation model. "
            f"Use agnes_image_generate() instead."
        )
    if model in VIDEO_MODELS:
        raise ValueError(
            f"Model '{model}' is a video generation model. "
            f"Use agnes_video_generate() instead."
        )
    raise ValueError(
        f"Unknown model '{model}'. Available text models: {list(TEXT_MODELS.keys())}"
    )


def agnes_chat(
    content=None,
    messages=None,
    model="agnes-2.0-flash",
    enable_thinking=False,
    system_prompt=None,
):
    """调用 Agnes 文本生成模型。

    Args:
        content: 用户输入内容（字符串或多模态内容列表），与 messages 二选一
        messages: 完整的消息列表（支持多轮对话），与 content 二选一
        model: 模型名称，默认 "agnes-2.0-flash"
        enable_thinking: 是否开启思考模式，默认 False
        system_prompt: 可选的系统提示词（仅在传入 content 时生效）

    Returns:
        dict: {"thinking": 思考过程文本或None, "content": 回答内容}

    Raises:
        ValueError: 模型不是文本生成模型，或 API Key 未设置，或 content/messages 都未传
        requests.exceptions.RequestException: 请求失败
    """
    _check_model_type(model)
    headers = _get_headers()

    if messages is None:
        if content is None:
            raise ValueError("Either 'content' or 'messages' must be provided.")
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": content})

    payload = {
        "model": model,
        "messages": messages,
    }
    if enable_thinking:
        payload["chat_template_kwargs"] = {"enable_thinking": True}

    try:
        resp = requests.post(AGNES_API_URL, headers=headers, json=payload)
    except requests.exceptions.RequestException as err:
        try:
            resp = requests.post(AGNES_API_URL, headers=headers, json=payload, proxies={"http": None, "https": None})
        except requests.exceptions.RequestException as err:
            resp = requests.post(AGNES_API_URL, headers=headers, json=payload,
                                 proxies={"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"})


    resp.raise_for_status()
    res_data = resp.json()

    msg = res_data["choices"][0]["message"]
    return {
        "thinking": msg.get("reasoning_content"),
        "content": msg["content"],
    }


# ============ 以下为图片/视频生成预留接口（暂未实现） ============

def agnes_image_generate(prompt, model="agnes-image", **kwargs):
    """调用 Agnes 图片生成模型（预留接口，待实现）。"""
    raise NotImplementedError("Image generation is not yet implemented.")


def agnes_video_generate(prompt, model="agnes-video", **kwargs):
    """调用 Agnes 视频生成模型（预留接口，待实现）。"""
    raise NotImplementedError("Video generation is not yet implemented.")


# ============ 以下为原始 main() 演示 ============

def main():
    try:
        result = agnes_chat(
            content="你好，请介绍一下你自己。",
            enable_thinking=True,
        )

        if result["thinking"]:
            print("\n==== 模型思考过程 ====")
            print(result["thinking"])

        print("\n==== AI 正式回答 ====")
        print(result["content"])

    except requests.exceptions.RequestException as err:
        print(f"请求异常：{err}")


if __name__ == "__main__":
    main()
