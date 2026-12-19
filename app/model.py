"""今天只做一轮文本对话。订单数据留到工具调用阶段使用。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MOCK_REPLY = "这是模拟回复。我还没有接入订单系统，无法确认物流状态。"


class ChatError(ValueError):
    """可安全展示给用户的输入或配置提示。"""


def chat(messages: list[dict[str, str]], *, real: bool = False) -> str:
    """接收按时间排列的消息，返回一段文本。默认不发送网络请求。"""
    if not messages or messages[-1].get("role") != "user":
        raise ChatError("最后一条消息必须来自用户。")
    if not messages[-1].get("content", "").strip():
        raise ChatError("问题不能为空。")

    # 先走这个分支。即便没有安装模型 SDK，也能使用模拟模式。
    if not real:
        return MOCK_REPLY

    # 只有显式选择 --real 才读取配置并创建客户端。
    from dotenv import dotenv_values
    from langchain_openai import ChatOpenAI

    config = dotenv_values(ROOT / ".env", interpolate=False)
    fields = ["AFTERCARE_BASE_URL", "AFTERCARE_MODEL", "AFTERCARE_API_KEY"]
    missing = [name for name in fields if not (config.get(name) or "").strip()]
    if missing:
        raise ChatError("请在项目 .env 中填写 " + "、".join(missing))

    model = ChatOpenAI(
        base_url=config["AFTERCARE_BASE_URL"],
        model=config["AFTERCARE_MODEL"],
        api_key=config["AFTERCARE_API_KEY"],
        timeout=30,
        max_retries=0,
    )
    reply = model.invoke(messages)
    if not reply.text.strip():
        raise ChatError("本次返回没有可显示的文本，请检查模型和接口。")
    return reply.text
