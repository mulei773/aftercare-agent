"""在项目根目录运行 python -m app.main。"""
import argparse
import json
import sys
from .model import ChatError, chat

SYSTEM_PROMPT = (
    "你是练习用售后助手，简短地用中文回答。"
    "目前没有接入订单、政策或工单工具。"
    "请说明能力边界，不编造物流、保修期限或操作结果。"
)


def build_messages(question: str) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question.strip()},
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="售后助手 · Day 1 单轮对话")
    parser.add_argument("question", nargs="?", help="省略时从键盘读取")
    parser.add_argument("--real", action="store_true", help="读取 .env，向指定服务发送消息，可能产生费用")
    parser.add_argument("--show-messages", action="store_true", help="打印发送前的消息，仅用于虚构示例")
    args = parser.parse_args()
    question = args.question if args.question is not None else input("你 > ")
    messages = build_messages(question)
    if args.show_messages:
        print(json.dumps(messages, indent=2, ensure_ascii=False))
    print("[真实接口]" if args.real else "[离线模拟]")
    try:
        answer = chat(messages, real=args.real)
    except ChatError as exc:
        print(exc, file=sys.stderr)
        return 1
    except Exception as exc:
        print("调用失败，错误类型为", type(exc).__name__, file=sys.stderr)
        return 1
    print("助手 >", answer)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
