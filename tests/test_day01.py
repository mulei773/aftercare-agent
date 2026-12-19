"""所有测试均离线。用合成 HTTP 响应验证模型客户端，不访问模型提供商。"""
import json
import unittest
from collections import Counter
from unittest.mock import patch

from app.main import build_messages
from app.model import ROOT, chat, ChatError, MOCK_REPLY


class DayOne(unittest.TestCase):
    def test_message_format(self):
        messages = build_messages("  查 A001 ")
        self.assertEqual([m["role"] for m in messages], ["system", "user"])
        self.assertEqual(messages[-1]["content"], "查 A001")

    def test_no_empty_input(self):
        for messages in ([], build_messages("  "), [{"role":"system","content":"测试"}]):
            with self.assertRaises(ChatError):
                chat(messages)

    def test_mock_without_network_or_data(self):
        with patch("socket.socket.connect", side_effect=AssertionError("禁止联网")),              patch("pathlib.Path.read_text", side_effect=AssertionError("禁止读文件")):
            for question in ("查 A001", "给我申请保修", "帮我查 B003"):
                self.assertEqual(chat(build_messages(question)), MOCK_REPLY)

    def test_order_fixtures(self):
        orders = json.loads((ROOT / "data/orders.json").read_text("utf8"))
        self.assertEqual(len(orders), 6)
        self.assertEqual(len({o["order_id"] for o in orders}), 6)
        self.assertEqual(Counter(o["user_id"] for o in orders), {"u01":3, "u02":3})
        self.assertTrue(all(o["shipping"] and o["product"] and o["purchased_on"] for o in orders))

    def test_missing_settings(self):
        with patch("dotenv.dotenv_values", return_value={}):
            with self.assertRaisesRegex(ChatError, "AFTERCARE_MODEL"):
                chat(build_messages("测试"), real=True)

    def test_model_adapter_without_provider(self):
        import httpx
        settings = {"AFTERCARE_BASE_URL":"https://mock.invalid/v1",
                    "AFTERCARE_MODEL":"demo", "AFTERCARE_API_KEY":"dummy"}
        payload = {"id":"chatcmpl-local","model":"demo","object":"chat.completion",
                   "created":1,"choices":[{"index":0,"finish_reason":"stop",
                   "message":{"role":"assistant","content":"本地合成的回答"}}]}
        sample = build_messages("查询物流")
        with patch("dotenv.dotenv_values", return_value=settings),              patch("socket.socket.connect", side_effect=AssertionError("禁止联网")),              patch.object(httpx.HTTPTransport, "handle_request",
                          return_value=httpx.Response(200,json=payload)) as send:
            self.assertEqual(chat(sample,real=True), "本地合成的回答")
            request = send.call_args.args[-1]
            self.assertEqual(request.url.path, "/v1/chat/completions")
            self.assertEqual(json.loads(request.content)["messages"], sample)


if __name__ == "__main__":
    unittest.main()
