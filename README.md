# aftercare-agent

## Day 1　从一句物流问题到模型接口

今天只验证一件事。给程序一条用户消息，它能构建模型输入，选择回复方式，最后在命令行打印一段文本。项目中的 6 笔订单是为第 3 天准备的。今天即使 A001 在文件中有记录，模型也看不到它。

## 先跑一次，再读代码

在 Windows PowerShell 打开本项目根目录。如果你在本机使用已经建好的项目，直接执行下面三行。

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m app.main "帮我查 A001 的物流" --show-messages
& $py -m app.main "B002 的耳机能保修吗？"
```

两次回复相同是正确的。第一条命令多打印了消息列表。试着找出其中的订单状态。这里仅有系统规则和你的问题。程序没有读过订单，因此不能声称“已经查到”。第二个问题里故意给了错误的商品类型，等第 3 天接入订单查询再纠正它。

## 在其他目录重建环境

若你下载了代码包，请先解压并进入包含 requirements.txt 的目录。使用 Python 3.11 以上版本，已在 Windows Python 3.13.12 验证。下列命令只在新目录中运行，无需激活环境。普通 Python 安装可以把第一条命令换成 python -m venv .venv。

```powershell
& "D:\program\anaconda3\envs\langchain1.2\python.exe" -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -m pip check
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
& $py -m app.main "你好"
```

- .venv 保存本项目的解释器与依赖，不要提交。VS Code 或 PyCharm 中选择 .venv\Scripts\python.exe。
- requirements.txt 列出两个直接依赖。requirements-lock.txt 保存这次验证使用的完整版本。在同平台重建相同环境时可用后者代替前者。
- PowerShell 的 & 执行变量中保存的程序路径。-m app.main 从项目根目录按模块启动，能让相对导入正常工作。
- 新解压的代码包不包含 Git 历史。要开始自己的提交，可执行 git init -b main。已搭好的本机项目可以直接 git status。
- 即便没有下载任何依赖，Python 也可以运行默认的离线问答和填空练习。跑完整测试和真实模型需要安装依赖。

## 今天的 3 小时

| 时间 | 动手内容 | 产出 |
|---|---|---|
| 00–30 分钟 | 跟读下面的 4 段资料，给流程图的每个动作举一个例子 | 一句话解释模型和 Agent 的差别 |
| 30–50 分钟 | 确认解释器位置，运行两条命令，对照系统消息和用户消息 | 一次离线输出 |
| 50–90 分钟 | 先独立写 practice/day01.py，再对照 app/main.py 和 app/model.py | 能处理空问题的固定回复函数 |
| 90–110 分钟 | 用 practice/tokens.py 测三条不同文本，读真实调用分支 | 知道字符、Token、消息的区别 |
| 110–150 分钟 | 对读 docs/spec.md 与 data/orders.json，在笔记中写一条缺订单号的处理规则、一个越权反例 | 三个场景和两个反例 |
| 150–180 分钟 | 跑测试，检查 Git，完成一次自己的提交 | 测试结果与提交记录 |

还有时间可以选做哈希表“两数之和”。今天不用安装向量数据库、开发接口或搭建 LangGraph。

## 阅读顺序

1. [AgentGuide · Agent 的最小闭环](https://github.com/adongwanai/AgentGuide/blob/71f6f0ad3ffd6ce7857b11e0a9e8b48937dc0877/docs/01-theory/01-what-is-agent.md#agent-的最小闭环)。从“收到查件请求”一路写到“拿到结果或继续追问”。今天只实现消息输入和回复输出。
2. [面试指南 · 大模型基础 §3 Tokenization](https://github.com/bcefghj/ai-agent-interview-guide/blob/9a987322f2d82ddabe4c1aabc7b4795749fa90a2/docs/01-面试八股文/07-大模型基础.md#3-tokenization)。理解文本如何编码为整数序列，先跳过算法推导。
3. [all-in-rag · 第 1 章第 2 节](https://github.com/datawhalechina/all-in-rag/blob/df20779771cedf72f74f2c2d83a8a706fe23a605/docs/chapter1/02_preparation.md#一大模型-api-配置)。关注地址、模型名和凭据。模拟模式不需要注册服务。
4. [LangChain 消息](https://docs.langchain.com/oss/python/langchain/messages) 和 [ChatOpenAI](https://docs.langchain.com/oss/python/integrations/chat/openai)。找出 invoke 接受的参数和返回对象。

## 把一次调用拆开

```text
终端问题 → build_messages(question) → chat(messages, real=...)
                                      ├─ False → 固定字符串
                                      └─ True  → 配置检查 → ChatOpenAI.invoke → reply.text
```

1. **提问**　app/main.py 读取终端输入。question.strip() 去掉首尾空格。系统消息描述助手职责及当前限制，用户消息携带问题。多轮历史还会包含 assistant 消息。以后的工具运行结果通常通过 tool 消息返回。
2. **传参**　messages 是 list，每一项是 dict。role 表示消息来源，content 放文本。本练习每次只构造两条消息，程序重新启动时不会自动记住上一轮。
3. **选择分支**　app/model.py 的星号要求 real 通过参数名传入。默认 real=False，return 立即结束函数，下面的配置读取和网络调用都不会发生。
4. **真实调用**　模型客户端负责组装请求并解析响应。invoke 返回一条 AIMessage，reply.text 是可显示文本。今天主动简化为字符串接口。后续工具调用时需要保留完整消息，才能读取 tool_calls 等结构化信息。
5. **事实来源**　提示词表达希望模型遵守的规则。真实的订单查询、授权检查和工单写入要用代码实现。即便模型猜对 A001，也不能证明查过订单。

## 两个小实验

```powershell
& $py practice\day01.py
& $py practice\tokens.py "A001" "帮我查 A001 的物流" "帮我查A001的物流"
```

第一个文件保留了两个 TODO。首次运行会出现 AssertionError，这是给你的练习提示。本项目的正式测试不会运行该文件。先补 build_messages，再补 chat，最后验证空输入。

第二个实验用 cl100k_base 作为示例分词器。新环境第一次需要联网下载公开词表，本机已缓存。把 Python 的 len(text) 和编码后 len(ids) 对比，再看删除空格的变化。这里仅测一条文本，系统消息、消息格式开销和模型回答都没有算入实际请求。不同模型的分词规则可能不同。

## 自愿连接真实模型

使用你信任且兼容 OpenAI Chat Completions 的服务。仅在本地 .env 文件填写三个对应值，不要将凭据发到聊天、截图或 Git。地址填写服务商给出的 API 基础地址，不要自行拼接 /chat/completions。本项目直接从 .env 读取 AFTERCARE_ 开头的字段。

```dotenv
AFTERCARE_BASE_URL=
AFTERCARE_MODEL=
AFTERCARE_API_KEY=
```

```powershell
& $py -m app.main "一句话说明你现在能做什么" --real
```

这条命令会把两条消息发送给你配置的服务，可能产生费用。没有密钥时请用离线模式。遇到认证失败检查密钥与地址是否配套，找不到模型时核对模型标识及权限，超时则检查网络与地址。避免在公开场合打印配置信息。

## 验收与第一次提交

```powershell
& $py -m unittest discover -s tests -v
git check-ignore .env .venv/Scripts/python.exe
git ls-files -- .env
git status --short
```

六项测试覆盖消息结构、非法输入、固定回复、订单数据、缺少配置和本地合成接口响应。最后一项实际经过模型客户端，但拦截 HTTP 请求并返回构造好的响应，无需真实账号。

git check-ignore 应显示两个被忽略的路径，git ls-files -- .env 应无输出。完成填空练习后建议只添加自己改过的文件。提交前检查差异。

```powershell
git add practice/day01.py
git diff --cached
git commit -m "Complete Day 1 message builder and offline reply"
```

若 Git 提示未配置提交身份，在本仓库用 git config user.name 和 git config user.email 设置自己的提交信息。提交不会自动上传。

## 闭卷自测

- 删除订单文件后，为什么离线问答仍然能跑？哪一项数据测试会失败？
- 收到“订单已签收”的回复，要看什么证据才能信任它？
- 用户只说“它到哪了”，没带订单号，也没有历史消息。下一步应该做什么？
- 如果不改变 chat 的调用方，怎样更换模型服务？到工具调用阶段，返回字符串会丢掉哪些信息？
