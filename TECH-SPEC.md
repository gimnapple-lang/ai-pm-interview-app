# AI 产品经理模拟面试 · 技术规范

本文记录当前实现、兼容约定和交接验收。页面结构以 [PAGE-FRAMEWORK.md](./PAGE-FRAMEWORK.md) 为准。业务规则分别维护在 [出题规则](./出题规则.md)、[错题记录规则](./错题记录规则.md) 和 [知识点掌握度规则](./知识点掌握度规则.md)。每次项目改动按 [开发核心共识](./开发核心共识.md) 同步更新对应规范和用例。

## 1. 运行方式与交付边界

- 当前入口是 [index.html](./index.html)。页面模板、CSS、JavaScript、题库和 Harness 都内嵌在该文件中。核心运行时使用原生 HTML、CSS、JavaScript 和 SVG，无 npm、构建步骤、CDN 或第三方图表库。Mac 语音转写可启用仅监听本机的原生辅助服务，网页其他功能继续静态运行。
- 根目录的 `app.js`、`questions.js`、`styles.css` 是早期拆分版本的遗留文件。当前入口不加载它们。修改功能时以现行 `index.html` 为准。`index.*.backup.html` 是历史备份。
- 基础功能可直接打开 HTML。开发和语音验收使用固定的本地 HTTP 地址。在项目目录运行以下命令，再打开 [本地原型](http://127.0.0.1:8765/)。

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

### 启动 Mac 本机语音

保留静态服务，在项目目录另开终端运行：

```sh
python3 local_voice_server.py
```

辅助服务仅适用于此 Mac 的本地预览。需要 Python 3、Apple Swift 命令行工具和 macOS 可用的普通话设备端语音引擎。打开 `http://127.0.0.1:8765/`，进入主观题，点击唯一的语音按钮。状态显示「正在录音（本机普通话）」即为本机路径。保持辅助服务运行。

静态托管时以 `index.html` 为入口。访问地址发生变化时，例如从 `127.0.0.1` 改为 `localhost`、修改端口或换域名，浏览器会使用另一份站点存储。交接前应记录用户实际使用的地址。

## 2. 代码结构与数据流

| 模块 | 入口与职责 |
| --- | --- |
| 题库与配置 | `QUESTIONS` 存放 240 道单选、多选题，选项可为 A–D 或 A–E。题目 ID 的题组前缀用于关联知识点。公司列表在 `companies`。独立主观题与参考要点维护在 `subjectiveQuestionBank`，共 10 道。 |
| 页面与会话 | `render` 分派首页、答题、结果和次级页面。 `changePage` 统一保存会话、渲染页面和设置焦点。页面顺序通过 `data-module` 对照页面框架文档。 |
| 选择题训练 | 新轮次 12 道题。 `appendAdaptiveQuestion` 和 `chooseNext` 处理目标难度、随机抽样、去重和补位。 `isCorrectAnswer` 统一判定选项集合。公司训练使用对应的固定题集。 |
| 主观题训练 | 独立入口每轮 2 题。 `renderSubjective` 显示录音、转写和编辑，提交后用 `renderVoiceResult` 回看。已有旧混合轮次可按原序续答。 |
| 统计与图表 | `recordResult` 保存客观题成绩和分项计数。成长曲线与能力雷达使用原生 SVG。主观题只在本轮回看，不修改历史成绩与统计。 |
| 开发自检 | `harnessCases` 声明固定输入和预期，`harnessAdapters` 调用实际逻辑，`runHarness` 深度比对并输出通过数、失败项及预期与实际。 |

提交选择题后先按统一判分规则处理错题，再按当前模式前进。完成客观题轮次时用轮次 ID 去重保存成绩。独立主观题提交仅更新当前会话里的回答，走完两题进入回看。

## 3. 本地存储与兼容

| 存储与键 | 结构及用途 |
| --- | --- |
| `localStorage` / `ai-pm-practice-history` | 根对象为 `{ version: 1, mistakes, results }`。跨同站点会话保留历史。 |
| `mistakes[]` | `{ questionId, count, lastAt, mastered, reviewStreak? }`。按题目 ID 关联现有题库。时间为毫秒时间戳。 |
| `results[]` | `{ id, at, company, score, correct, total, weakest, format?, abilities?, knowledge? }`。 `id` 为轮次 ID，`score` 为整数百分比，`correct / total` 保留实际分子和分母。领域和知识点计数均用 `{ correct, total }`。部分旧记录没有可选字段。 |
| `sessionStorage` / `ai-pm-interview` | 当前标签页的题序、题号、选择题答案、草稿和模式，以及本轮主观题文字。独立主观模式使用 `voiceOnly`，旧混合模式使用 `mixed`。新启动的独立主观轮次用 `voiceOrder` 保存 2 个题目 ID；旧会话缺少该字段时沿用原题序。 |

- 历史存储版本仍为 1。新增统计用可选字段，旧记录不回填。旧数字选项由判分入口按单元素数组读取。保留旧题 ID，避免历史错题失去关联。
- 新选择题记录分母为 12，旧混合轮次为 10，公司训练按各自题量。成绩详情保留分母。只有带对应分项计数的成绩参与累计能力或知识点统计。
- 无效会话回到首页。写存储失败时可在页面内继续，刷新后可能无法恢复。切换训练模式会替换当前未完成进度。应用未提供跨设备同步或自动迁移。
- 用户填写或识别出的文字在渲染前转义。音频不由 APP 保存，主观题回答不写入长期成绩记录。

## 4. 语音识别与故障排查

| 路径 | 实现与条件 |
| --- | --- |
| Mac 本机普通话 | `index.html` 通过 `getUserMedia` 录制 WAV，停录后发送给仅监听 `127.0.0.1:8766` 的 `local_voice_server.py`。服务在停顿处优先将长音频切为约 16–21 秒一段，通过 `local_voice.swift` 逐段调用 macOS 设备端语音引擎，再按录音顺序合并。必须切过连续语音时短暂重叠，消除可确认的重复。引擎最终回调为空或更短时，保留该段中最完整的识别文本。只允许本地预览的两个指定来源，录音临时文件处理后删除，无外部转写请求。 |
| 浏览器语音回退 | 页面只有一个语音入口。辅助服务不可用时使用 `SpeechRecognition` 或 `webkitSpeechRecognition`，语言为 `zh-CN`，需麦克风权限。优先选择设备端。浏览器没有提供设备端能力或语言包不可用时，使用浏览器的在线识别，并在录音状态标明「在线」。 |
| 设备端识别 | `prepareVoice` 先通过 `SpeechRecognition.available` 查询普通话语言包。支持下载时由用户点击触发 `install`，就绪后再次点击同一个按钮录音。设备端会设置 `processLocally = true`。首次下载需要网络，浏览器或设备也可能不支持普通话语言包。 |
| 无语音服务时 | 文本框继续支持操作系统听写或手动输入。空白文字不可提交，最终文字由用户核对并确认。 |

识别在产生文字前提前结束时最多自动重连两次。权限、设备和网络错误分开提示。识别过程中展示临时文字，停录确认后进入可编辑草稿。若没有收到最终回调，则保留已识别的文字供人工核对。没有可用文字时保留原草稿。若本机转写缺段，保留已识别文字并提示段号。每次录音最多 2 分钟，继续录音会将新文字追加到原草稿。离开题目时取消识别，防止旧回调写入另一题。

实测本机 macOS 引擎可识别普通话音频样本。交接时换用实际麦克风在目标浏览器里完成授权、开口、停录、核对文字和提交，并记录浏览器版本与测试结果。浏览器能力说明见 [Chrome 设备端识别文档](https://developer.chrome.com/release-notes/139)。

## 5. 维护与验收

1. **改业务规则**。先更新对应业务文档，修改实际函数后，在首页「运行自检」中检查固定用例。新增用例填写 `id`、`name`、`rule`、`input`、`expected`，预期由规则独立写出。需要新适配器时在 `harnessAdapters` 接入。样本只走内存，抽题类测试固定随机输入。
2. **改题库**。按《出题规则》校验题目 ID 和题干唯一、四至五个非空且互异的选项、答案索引与题型匹配、解析非空，以及难度和分类是否合法。改题组 ID 时需评估历史知识点与错题关联。
3. **改页面或存储**。复测两种训练入口、刷新续答、公司训练、错题重练和连对消除、成绩曲线、能力雷达及旧记录读取。验证主观题的拒权、空转写、语音服务失败和设备端分支。
4. **交接发布**。交付现行 `index.html` 与本规范及关联文档，记录实际访问地址、运行的浏览器、Harness 通过数和仍未完成的真实设备验收。改运行依赖、数据结构或部署方式时，更新本规范及兼容说明。

## 6. 简历深挖

业务口径见 [简历深挖规则.md](./简历深挖规则.md)。在现有本机辅助服务上加入两个仅开放给本地预览来源的接口。

| 接口 | 实现 |
| --- | --- |
| `POST /resume/extract` | 接收 `application/pdf`。调用 `local_resume_pdf.swift` 的 PDFKit 在本机提取最多 50,000 字符。临时文件在调用结束后清除，内容不发给模型。 |
| `POST /resume/generate` | 接收 `{ excerpt, consent }`，只把确认过的文本作为 OpenAI Responses API 的模型输入。服务端使用结构化 JSON 输出并校验数量、顺序、唯一题干和原文引用。 `store: false` 用于关闭 Responses API 的响应存储。 |

辅助服务从启动环境读取 `OPENAI_API_KEY`。默认模型是 `gpt-5-mini`，可用 `AI_PM_RESUME_MODEL` 指定兼容 Responses、Structured Outputs 和推理配置的模型。密钥只由本机 Python 进程读取。勿将密钥写入 HTML、静态预览目录或浏览器存储。未配置密钥时，PDF 提取仍可运行，生成会提示配置。

在已经通过安全方式注入密钥的终端内，从项目目录启动辅助服务：

```sh
python3 -B local_voice_server.py
```

如果辅助服务正在运行，需要让原进程退出，再在有密钥的环境中启动。静态预览地址与过去相同。浏览器复用原有录音组件，简历专用会话键为 `ai-pm-resume-practice`。成功生成后暂存 `{ excerpt, questions, answers, draft, reviewing? }`。完整文件和提取结果不写入存储，口述回答不走生成接口。旧的错题和成绩键保持兼容。

联调时使用一段 AI 项目和一段非 AI 经历，分别检查五题是否沿着实际证据提问。覆盖拒绝发送、扫描 PDF、缺少密钥、模型失败、虚构引用、语音输入及历史数据隔离。接口格式参考 [OpenAI Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs?api-mode=responses)。

## 7. GitHub Pages 发布

仓库发布入口为主分支 `main` 的根目录，入口文件为 `index.html`。`.nojekyll` 让静态文件直接发布。线上预览地址为 [GitHub Pages](https://gimnapple-lang.github.io/ai-pm-interview-app/)。

页面可在线运行静态训练和自检。Mac 语音及简历接口保留在本机辅助服务，使用本地预览地址运行。浏览器按站点保存历史数据，线上与本地各自独立。修改源码后提交并推送 `main` 触发更新。
