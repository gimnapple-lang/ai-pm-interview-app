# AI 产品经理模拟面试问答 APP · 交付清单

首轮验收日期：2026-11-30。题库增补复测日期：2026-12-15。源码证据以本次交付目录内的文件为准。

## 1. 项目概览

这是面向 AI 产品经理校招的本地训练 APP，提供自适应选择题、主观题、错题复习、成绩诊断和简历深挖入口。**选择题、文字作答、错题本、成绩与 Harness 可直接双击 `index.html` 使用**。本机普通话语音和简历 PDF 提取需要启动 Mac 辅助服务。简历模型出题还需要有效的 OpenAI API 密钥。

静态版也可通过 [GitHub Pages](https://gimnapple-lang.github.io/ai-pm-interview-app/) 预览。

完整预览从项目目录用两个终端分别运行：

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

```sh
python3 -B local_voice_server.py
```

用桌面 Chrome 打开 `http://127.0.0.1:8765/`。辅助服务仅监听本机的 8766 端口，需要 Python 3、Apple Swift 命令行工具及对应 macOS 框架。简历出题从辅助服务启动环境读取 `OPENAI_API_KEY`，配置步骤见 [TECH-SPEC.md](./TECH-SPEC.md)。提交时把下列现行源码和规范文件与本清单一并交付，保留原文件名，方便验收者直接打开定位。

## 2. 文件清单

| 文件 | 作用 |
| --- | --- |
| `README.md` | GitHub 仓库入口，提供线上预览与文档链接。 |
| `.nojekyll` | GitHub Pages 直接发布静态入口。 |
| `.gitignore` | 排除本地环境配置、凭据、缓存和备份。 |
| `DELIVERY.md` | 本交付清单，包含运行方式、证据、自检和已知问题。 |
| `index.html` | 现行应用入口，内含页面、样式、240 道客观题、主观题、存储和 Harness。 |
| `local_voice_server.py` | 本机辅助服务，处理分段语音转写和简历相关请求。 |
| `local_voice.swift` | 调用 macOS 设备端普通话识别引擎，保留每一段较完整的识别文本。 |
| `local_resume.py` | 管理本机 PDF 提取、模型请求和五题输出校验。 |
| `local_resume_pdf.swift` | 使用 PDFKit 提取有文字层的简历 PDF。 |
| `PRD.md` | 记录首版产品目标、范围与后续简历深挖的产品口径。 |
| `PAGE-FRAMEWORK.md` | 维护首页、答题页、结果页及次级页面的模块顺序。 |
| `spec.md` | 保存首版界面样式规范，用作设计演进参考。 |
| `出题规则.md` | 记录题库字段、计分、自适应、主观题和变式匹配规则。 |
| `错题记录规则.md` | 记录错题收录、掌握状态、重练连对与本地数据规则。 |
| `知识点掌握度规则.md` | 定义知识点统计范围、准确率和状态口径。 |
| `简历深挖规则.md` | 定义简历选段、五题生成、语音练习与回看。 |
| `TECH-SPEC.md` | 说明代码结构、运行依赖、接口、存储和验收方式。 |
| `开发核心共识.md` | 记录项目角色、开发边界、验证和变更时同步规范的约定。 |

目录还保留六个历史参考文件。现行入口没有加载下列文件，提交时可与现行源码分开标记。

| 历史文件 | 作用 |
| --- | --- |
| `app.js` | 早期拆分版本的页面和交互脚本。 |
| `questions.js` | 早期拆分版本的题库数据。 |
| `styles.css` | 早期拆分版本的样式表。 |
| `index.backup.html` | 切换到单文件前的入口备份，依赖早期拆分文件。 |
| `index.adaptive.backup.html` | 加入自适应难度前的备份。 |
| `index.harness.backup.html` | 加入 Harness 面板前的备份。 |

## 3. 功能实现对照表

页面按 [PAGE-FRAMEWORK.md](./PAGE-FRAMEWORK.md) 顺序核对。目录没有英文命名的 `QUESTION-RULES.md`、`WRONG-BOOK-RULES.md` 和 `HARNESS-RULES.md`，因此分别对照现有 [出题规则.md](./出题规则.md)、[错题记录规则.md](./错题记录规则.md) 和 `index.html` 中的固定自检用例。已实现表示有可核对的当前源码并可通过相应路径验收，部分表示存在运行条件或覆盖限制，未实现也用于标记本交付尚未跑通的指定项。

| 验收项 | 状态（已实现/部分/未实现） | 证据（文件名 + 函数名或行号） |
| --- | --- | --- |
| 首页 1–3：Logo 与名称、一句话标题、功能介绍 | 已实现 | `index.html:418` 页首；`renderHome` 中的 `headline`、`introduction`。 |
| 首页 4–5：训练模式与开始／续答入口 | 已实现 | `index.html` → `renderHome` 中的 `training-mode`、`start`，含选择题、主观题及旧混合轮次续答。 |
| 首页 6–7：上次成绩、测试次数与成长曲线 | 已实现 | `index.html` → `renderHome` 的 `last-score`、`growth`，以及 `recentResults`、`renderChart`、`openGrade`。 |
| 首页 8–9：错题数量与公司训练入口 | 已实现 | `index.html` → `renderHome` 的 `mistake-book`、`company-entry`。 |
| 问题页 1–2：退出、进度与题目信息 | 已实现 | `index.html` → `renderQuestion`、`renderSubjective`；题目信息包含题型、难度或主观标签。 |
| 问题页 3：题目与选项／作答输入 | 已实现 | `index.html` → `renderQuestion` 的 `question-options`、`renderVoiceCard`。 |
| 问题页 4：即时反馈与解析 | 已实现 | `index.html` → `renderQuestion` 的 `answer-analysis`；`index.html:2460` 附近的提交处理锁定答案并公布解析。主观题的参考要点在回看中。 |
| 问题页 5：确认、下一题及完成路径 | 已实现 | `index.html` → `renderQuestion`、`renderSubjective` 的 `next`；`index.html:2328` 起的按钮分支。 |
| 单选点选即提交并计分 | 已实现 | `index.html` → `isCorrectAnswer`；`index.html:2440` 起的作答分支。 |
| 多选全部选对才得 1 分，少选、多选、错选为 0，空选不可提交 | 已实现 | `index.html` → `validSelection`、`isCorrectAnswer`、`renderQuestion` 的 `submit-multiple`；`harnessCases` 中 A04–A09 与 QB01–QB02。 |
| 题库字段、12 道客观题、难度和客观题显示 | 已实现 | `index.html` → `QUESTIONS`、`roundSize`、`renderQuestion`；`出题规则.md`「题目数据规则」。 |
| 自适应从中档开始，连对两题升档，错一题降档并清零，遵守上下限 | 已实现 | `index.html` → `startAttempt`、`appendAdaptiveQuestion`；`harnessCases` 中 D01–D06。 |
| 同轮随机无重复，目标档耗尽后就近补位，同距取低档 | 已实现 | `index.html` → `chooseNext`、`appendAdaptiveQuestion`；`harnessCases` 中 D07–D08。 |
| 错题提交即入本，同题合并、更新时间并重置状态 | 已实现 | `index.html` → `recordMistake`；`index.html:2460` 调用点。 |
| 错题本分组和排序，标记掌握、取消掌握或删除 | 已实现 | `index.html` → `renderBook`；`index.html:2328` 起的 `data-master`、`data-delete` 分支。 |
| 原题重做与同知识点变式题 | 已实现 | `index.html` → `knowledgeKey`、`selectVariant`、`renderBook`；变式限同知识点、同公司归属且题号不同，无候选时只提供原题重做。 |
| 同知识点重练连对消除 | 已实现 | `index.html` → `applyReviewOutcome`；`index.html:2463` 传入原错题 ID。原题或匹配变式连续答对两次移除该条原错题，答错清零；计数按原错题条目处理。 |
| 浏览器本地持久化、同标签页刷新续答 | 已实现 | `index.html` → `readHistory`、`updateHistory`、`restoreSession`、`save`；历史键为 `ai-pm-practice-history`，续答键为 `ai-pm-interview`。 |
| 使用题面指定的 `aipm_mock_store_v2` 存档键 | 未实现 | `index.html:889`、`index.html:905`、`index.html:2002` 定义当前三个键；当前版使用既有数据结构，没有该指定键或迁移。 |
| 结果页 1–3：返回、分数、总结 | 已实现 | `index.html` → `renderResult` 的 `back-home`、`score`、`summary`；总结能力由 `diagnose` 计算。 |
| 结果页 4–5：继续测试、错题本状态 | 已实现 | `index.html` → `renderResult` 的 `continue`、`book-status`；新轮次通过 `startAttempt`。 |
| 结果页 6：按题序分析本轮错题，全对时有空状态 | 已实现 | `index.html` → `renderResult` 的 `mistake-analysis`；可展开本人答案、正确答案与解析。 |
| 结果页 7：累计能力雷达与知识点掌握度 | 已实现 | `index.html` → `renderRadar`、`knowledgeMastery`、`renderKnowledgeMastery`；`知识点掌握度规则.md` 有样本不足及 60%、80% 边界。 |
| 独立主观题从 10 道题中每轮抽 2 道，支持回看；旧混合轮次按原题序续答 | 已实现 | `index.html` → `subjectiveQuestionBank`、`subjectiveDue`、`renderSubjective`、`renderVoiceResult`；`harnessCases` 中 S01–S10。 |
| 我的成绩与公司训练专区 | 已实现 | `index.html` → `renderGrades`、`openGrade`、`renderCompanies`、`startCompany`。 |
| 运行自检，显示通过率及各用例的预期与实际 | 已实现 | `index.html:428` 弹层；`harnessCases`、`harnessAdapters`、`runHarness`、`showHarnessCases`。 |
| 简历深挖导入、确认单段、语音练习和回看 | 已实现 | `index.html` → `renderResume`、`selectResumeExcerpt`、`renderResumePractice`、`renderResumeResults`；`local_resume.py` → `extract_pdf`。五题练习的浏览器验收使用模拟模型响应。 |
| 简历深挖的真实模型出题 | 未实现 | `local_resume.py` → `model_request`、`generate_questions` 已接入请求和校验。本机无 API 密钥，实际调用未跑通。 |
| 扩展功能全部满足单文件、零辅助服务 | 部分 | `index.html` 的核心训练为单文件。Mac 本机语音与简历扩展依赖 `local_voice_server.py` 等辅助文件，见 `TECH-SPEC.md` 的运行和简历章节。 |

## 4. 自检结果

**首轮 42/42 通过，题库增补后 45/45 通过。** 首轮在隔离的桌面 Chrome 会话分别以 `file://` 和 `http://127.0.0.1:8765/` 运行自检。题库增补后用 `file://` 运行全部用例，并复测第五选项计分、主观题续答和旧轮次兼容。

另外完成了一轮 12 道选择题，故意答错 1 道，核对了 11/12 得分、即时解析、结果页单条错题，以及刷新后成绩和错题仍存在。面板的简历用例校验题数、题目唯一性及原文依据，不能替代真实模型联调。

## 5. 超出课程要求的探索（加分项）

| 做了什么 | 为什么做 | 代码或文件 | 是否跑通 |
| --- | --- | --- | --- |
| 将客观题扩充到 240 道，增加公司示例题 | 覆盖不同知识领域、难度和面试场景；支持按公司练习 | `index.html` → `QUESTIONS`、`renderCompanies` | 已跑通。实际共 240 道，易/中/难为 79/88/73，单选/多选为 158/82，通用 230 道，字节/腾讯/阿里为 4/3/3。 |
| 独立主观题与普通话本机转写，支持长录音分段合并、缺段提示和追加录音 | 练口述面试，降低长回答被浏览器或识别引擎截断的影响 | `index.html` → `renderVoiceCard`、`startMacVoice`、`stopMacVoice`；`local_voice_server.py` → `split_recording`、`transcribe_recording`；`local_voice.swift:5` | Mac 本机路径已用普通话音频样本跑通。曾以约 71 秒样本验证长音频各部分和结尾均可回收。真实麦克风仍取决于验收机授权与设备。 |
| 简历深挖，围绕一段经历预览五道追问并逐题口述、回看证据 | 练面试官对真实项目的贡献、取舍和结果追问 | `index.html` → `generateResume`、`renderResumePractice`、`renderResumeResults`；`local_resume.py` → `generate_questions`；`简历深挖规则.md` | 本机 PDF、选段与模拟模型五题练习已验证；真实模型出题未跑通，缺少密钥。 |
| 用 Markdown 分开管理业务规则、页面框架、技术设计和开发共识 | 让评审和接手者可以按规则定位源码、核对变更 | `PAGE-FRAMEWORK.md`、`spec.md`、`TECH-SPEC.md`、`开发核心共识.md` 和各业务规则文件 | 文档已交付。 `spec.md` 为首版历史设计参考，当前样式与流程分别看现行源码和页面框架。 |

## 6. 已知问题与未完成项

- **真实简历模型出题未跑通。** 当前辅助服务没有配置 `OPENAI_API_KEY`，使用合成片段确认了缺配置时页面会提示。模型接口已接入，实际生成质量和服务权限仍需在有密钥的环境验收。
- **存档键与题面不同。** 错题和成绩实际保存在 `ai-pm-practice-history`；`ai-pm-interview` 和 `ai-pm-resume-practice` 分别保存答题与简历会话。没有 `aipm_mock_store_v2`。验收不要因指定键为空误判持久化失败。
- **静态范围与扩展运行条件不同。** 双击入口可验收静态核心。Mac 本机普通话和 PDF 提取需本机辅助服务，完整模型路径还需网络和密钥。跨地址、浏览器或浏览器配置目录不会共享历史数据。
- **简历读取与语音有能力边界。** PDF 提取支持有文字层的未加密 PDF，扫描件可改用粘贴。语音转写必须核对文本，设备不兼容或拒绝麦克风时可用文字作答。单次本机录音最长两分钟，可分次追加。
