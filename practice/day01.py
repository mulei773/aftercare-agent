"""练习用副本。先把下面两个函数补全，再运行此文件自测。"""


def build_messages(question):
    # TODO 1：返回两个字典组成的列表。第一条是 system，第二条是 user。
    # 把用户问题两端的空格清掉。系统消息自己写一句即可。
    question = question.strip()
    system_message = {"role": "system", "content": "你是一个专业的客服助手,简短地用中文回答。目前没有接入订单、政策或工单工具。请说明能力边界，不编造物流、保修期限或操作结果。"}
    user_message = {"role": "user", "content": question}
    return [system_message, user_message]


def chat(messages):
    # TODO 2：模拟模式不读取订单，不连接网络。
    # 空列表或空问题抛出 ValueError，否则固定回复「尚未接入订单系统」。
    if not messages or not messages[1]["content"]:
        raise ValueError("问题不能为空")
    return "尚未接入订单系统"


if __name__ == "__main__":
    messages = build_messages(" 帮我查 A001 的物流 ")
    assert len(messages) == 2, "先让 build_messages 返回两条消息"
    assert messages[0]["role"] == "system" and messages[0]["content"].strip()
    assert messages[1] == {"role": "user", "content": "帮我查 A001 的物流"}
    assert chat(messages) == "尚未接入订单系统", "检查固定回复"
    for bad in ([], build_messages("   ")):
        try:
            chat(bad)
        except ValueError:
            continue
        raise AssertionError("还要处理空列表和全是空格的问题")
    print("练习通过。再想想，切换到真实模型后，哪段代码需要改？")
