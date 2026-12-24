# Product Delivery Skills

**把业务想法整理成可评审的设计，再指导 AI 按设计开发、测试和交付。**

这是一套面向 AI 编程与办公智能体的产品交付技能包，适合使用 AI 推进产品需求、设计和开发的个人与小团队，当前重点覆盖 **B 端后台、管理系统和业务工作台**。

你提供业务目标、已有资料或项目代码，智能体按照技能中的流程、模板和检查规则开展工作，逐步形成需求基线、产品设计、技术方案、模块设计、代码、测试与交付清单。可以走完整流程，也可以只使用其中一个环节。

仓库包含 12 个 Skill，以及配套的参考规范、代码模板和校验脚本。Skill 是智能体按任务读取的工作说明；实际工作由你使用的智能体在目标项目中执行。本项目需要配合支持 Skills 的客户端使用。

## 为谁服务

| 使用者 | 常见处境 | 本项目提供的帮助 |
|---|---|---|
| 独立开发者、负责交付的小团队 | 需求、设计、开发都要兼顾，容易直接写代码后反复返工 | 分阶段明确输入与产物，把需求、实现和验收连起来 |
| 产品经理、业务分析人员 | 想法和资料零散，交给开发时仍有大量口径需要解释 | 澄清范围，整理业务流程、页面、字段、交互和验收标准 |
| 使用 AI 编程的前后端开发者 | AI 生成的页面、接口和数据库各有一套理解 | 先建立技术与接口约定，再按模块设计实现和检查 |
| 技术负责人、测试与交付人员 | 难以判断做到了哪一步、改需求影响哪里、是否具备交付条件 | 检查产物来源、验收覆盖、实际执行证据与遗留问题 |

最适合的起点是：**你有一个需要落地的业务功能，希望 AI 按可检查、可交接的方式推进。** 只改一个按钮、修一个明确的小问题时，直接使用对应能力即可，无须建立整套交付文档。

## 能解决哪些问题

| 你遇到的问题 | 如何处理 | 会得到什么 |
|---|---|---|
| “大概知道要做什么，但需求说不清” | 访谈澄清目标、用户、流程、范围和分歧，由你确认需求基线 | 需求澄清报告、`原始需求.md` |
| “需求有了，页面和交互还不具体” | 拆解业务流程与页面，定义字段、交互、线框及验收标准 | 产品设计文档 |
| “产品方案有了，开发还不知道怎么落地” | 先确定总体架构，再细化模块的数据模型、接口与实现方案 | 功能架构设计、模块详细设计 |
| “AI 写的代码风格不一，前后端对不上” | 识别项目技术栈，复用页面模板和模式，约束命名、枚举与接口映射 | 按设计实现的前后端代码 |
| “页面能打开，但不知道功能是否符合需求” | 将验收标准关联到测试，执行项目检查并保存运行报告 | Playwright 用例、检查日志与测试证据 |
| “需求变了，不知道哪些设计需要更新” | 比较下游产物记录的上游内容指纹，提示需要复核的部分 | 来源检查结果、待复核清单 |
| “检查一直失败，或者不知道能否交付” | 诊断根因，记录问题，按本次交付范围核对产物和证据 | 诊断报告、问题台账、交付清单 |

此外，还可以单独使用这些辅助能力：

- **界面规范**：B 端后台的深浅主题、颜色与间距 Token、表格、表单、弹窗及权限呈现规则。
- **页面原型**：ASCII 线框、单文件 HTML 静态原型、既有页面复刻。
- **交付图表**：根据已有需求和设计绘制流程、架构、数据关系等图表，导出 Mermaid、SVG 和 HTML，并检查来源是否变化。
- **文档转换**：Word 与 Markdown 转换、表格型 Word 整理、Word 标题层级导出 Excel、三级标题列 Excel 转 Markdown。具体格式限制见[转换说明](product-doc-convert/SKILL.md)。

## 如何把这些环节连起来

完整交付按以下顺序推进：

1. **把需求问清楚**：有实质缺口时先澄清，由你确认后形成需求基线；已有完整且认可的书面需求，可以直接采用。
2. **把功能设计清楚**：描述业务流程、页面、字段和交互，为可验收的行为分配 AC 编号。
3. **把技术方案定清楚**：先做总体架构，再拆到模块接口、数据表、组件和测试设计。
4. **按设计开发和验证**：根据目标工程技术栈实现代码，执行类型检查、Lint、后端测试和 E2E 等适用检查。
5. **按范围核对交付**：检查设计来源、测试证据和遗留问题，形成交付清单。出现问题时回到对应阶段修正。

其中有三个贯穿流程的机制：

- **用 AC 连接设计与测试**：AC 即验收标准。例如，`AC-USER-01` 代表一项用户管理行为，模块设计承接它，实际测试验证它，便于查清“这条需求有没有实现和验证”。
- **用来源指纹识别变化**：文档记录生成时使用的上游版本。上游变化后提醒复核；可配置模块只依赖相关章节，减少无关变更带来的干扰。提示过期后需要判断影响，再决定是否修改。
- **用运行证据支持结项**：保存检查命令、日志、测试报告和对应输入版本，避免把旧版本的通过结果用于当前交付。

脚本负责检查可机器判定的结构、引用与证据关系；业务规则是否正确、设计是否合理、测试断言是否充分，仍需要评审。具体规则见[验证与证据契约](product-workflow/references/verification-contract.md)。

## 一个使用例子：做用户管理模块

假设你要为内部管理系统增加“用户查询、新增、编辑和停用”功能，可以在智能体中这样提出任务：

```text
我要为现有后台增加用户管理模块，支持查询、新增、编辑和停用。
请先读取项目代码与已有资料，澄清需求缺口。
本次交付范围是全链：确认需求后，继续完成产品设计、架构、
模块详细设计、代码和测试，最后列出交付结果与未解决问题。
```

例如，智能体需要先确认“谁能停用用户”“能否停用自己”“重名如何处理”等规则，再将它们写入设计与验收标准，继而落实到接口、页面和测试。

采用默认目录时，随着各阶段推进，目标业务项目会形成以下产物；现有工程可以通过配置使用自己的目录：

```text
你的业务项目/
├── 项目战略规划/
│   ├── 需求澄清报告.md                 # 需要澄清时生成
│   └── 原始需求.md                     # 已确认的需求与交付范围
├── 项目战术执行/
│   ├── 00_产品设计文档.md              # 业务、页面、字段、交互、AC
│   ├── 00_功能架构设计文档.md          # 总体技术方案
│   ├── 01_用户管理模块详细设计.md      # 模块实现与测试方案
│   ├── 90_诊断报告_主题.md             # 出现问题时按需生成
│   └── 99_交付清单.md                  # 按交付范围生成
├── frontend/                           # 前端代码与 E2E 用例
├── backend/                            # 后端代码与测试
├── outputs/diagrams/                   # 按需导出的图表
└── .product-workflow/                  # 确认记录、问题台账与运行证据
```

## 适用范围与当前边界

### 项目与技术栈

- **主要场景**：B 端后台、运营管理系统、内部工具和业务工作台，尤其是列表、表单、详情、权限矩阵、树表联动、审计记录、导入导出和批量操作等页面。
- **新项目默认基线**：React 18 + TypeScript + Ant Design，后端 FastAPI + SQLAlchemy + PostgreSQL。
- **已有前端项目**：提供 React + AntD、Vue 3 + Element Plus、Vue 2 + Element UI 三套适配规则；Vue 2 面向既有项目维护。优先读取项目配置与依赖，不为套用默认模板迁移框架。
- **其他技术栈**：需求、设计和追溯方法可以参考使用；代码模板与开发规则的现成覆盖以上述技术栈为准，需要另行适配。

页面模式与实现要求见[后台页面模式目录](product-development/references/page-patterns/README.md)，技术栈规则见[代码开发技能](product-development/SKILL.md)。

### 原型与移动端

当前 HTML 原型包含小屏响应式适配，但尚未建立完整的移动端专用模板和验收规范。现有 UI 规范面向 B 端后台，明确不适用于移动端 C 端应用；手机 H5、小程序和原生 App 原型需要补充对应设计规则。

原型产物用于演示和评审。正式实现仍需对接业务接口、处理状态并完成测试。仓库中的演示工程使用明确标识的内存数据，其通过结果只覆盖[参考工程说明](product-development/assets/reference-app/README.md)中列出的演示行为。

### 交付与使用成本

你需要提供真实业务资料，确认关键口径，并准备实际运行代码和测试所需的环境、服务与数据。完整流程会增加文档维护和检查成本，更适合需要评审、协作、持续迭代或正式验收的功能。

当前链路覆盖到交付检查与清单，生产部署、运维和业务验收需要结合目标项目另行安排。结构检查通过、测试通过和业务验收分别回答不同问题，交付判断需要结合它们的实际证据。

## 安装与首次使用

### 1. 准备环境

- 一个支持 Skills、能够读写项目文件的智能体客户端；需要执行开发和检查时，客户端还需具备命令执行能力。
- Git、Bash、Python 3.9+、Node.js 20+ 和 npm。
- 安装时能够访问 npm registry，安装器会在暂存目录准备并自检 Mermaid 依赖。

业务工程的依赖与测试环境按该工程准备。文档转换所需的 `python-docx`、`openpyxl` 等 Python 依赖按[对应技能说明](product-doc-convert/SKILL.md)在隔离环境安装。

### 2. 获取并安装技能包

```bash
git clone https://github.com/shmily-xq7/product-delivery-skills.git
cd product-delivery-skills

# 查看安装器提供的客户端目录配置和本机检测结果
bash install.sh --list-apps

# 以 Codex 为例：先查看安装位置，再执行安装
bash install.sh --app codex --dry-run
bash install.sh --app codex
```

安装器会将技能、参考文件、模板和脚本复制到所选客户端的技能目录。安装完成后，重新打开该客户端的会话，**进入你要交付的业务项目目录**开始使用。

<details>
<summary>客户端目录配置与其他安装方式</summary>

以下为安装器内置的目录配置。客户端需能加载相应格式的 Skills；具体工具执行能力由客户端和运行环境决定。

| 客户端 | `--app` | 默认目录 | 覆盖变量 |
|---|---|---|---|
| Claude Code | `claude-code` | `~/.claude/skills` | `CLAUDE_SKILLS_DIR` |
| Codex | `codex` | `~/.agents/skills` | `AGENT_SKILLS_DIR` |
| WorkBuddy | `workbuddy` | `~/.workbuddy/skills` | `WORKBUDDY_SKILLS_DIR` |
| 千问办公 / QwenWork | `qwen-office` | `~/.qwenwork/skills` | `QWENWORK_SKILLS_DIR` |
| TRAE Work / TRAE CN | `trae-work` | `~/.trae-cn/skills` | `TRAE_SKILLS_DIR` |
| TraeCode CLI | `trae-cli` | `~/.traecli/skills` | `TRAECLI_SKILLS_DIR` |
| DeepSeek Harness / DSH | `dsh` | `${DSH_HOME:-~/.dsh}/skills` | `DSH_SKILLS_DIR` |
| Codex（`.codex` 目录） | `codex-legacy` | `${CODEX_HOME:-~/.codex}/skills` | `CODEX_SKILLS_DIR` |

`codex-legacy` 用于明确安装到 `.codex/skills`；`--all-detected` 不自动选择它，以避免与 `codex` 对应的目录重复安装。

```bash
# 安装到多个客户端
bash install.sh --app claude-code --app codex --app workbuddy

# 安装到检测到的全部客户端
bash install.sh --all-detected --dry-run
bash install.sh --all-detected

# 安装到其他兼容的技能目录
bash install.sh --target /path/to/skills

# 为需要通过界面导入的客户端生成 12 个技能 ZIP
bash install.sh --export-packages ./dist/client-import
```

ZIP 按技能分别打包，相关技能之间仍有引用依赖；需要完整流程时应导入整套技能。更新时拉取新代码并重新执行原安装命令；安装会替换对应技能目录，对已安装副本的个人修改请先备份。

</details>

### 3. 选择任务入口

安装后，用自然语言描述任务；也可以在提示中明确指定 Skill 名称，帮助智能体选择入口。

| 你现在的目标 | 可以直接这样说 |
|---|---|
| 从想法开始推进 | 使用 product-workflow，为这个项目走完整交付流程，先检查现有需求和材料。 |
| 只整理需求 | 使用 product-requirement，帮我澄清需求并形成已确认的需求基线，本次先做到这里。 |
| 只做产品设计 | 根据这份已确认的原始需求，使用 product-design 编写产品设计文档。 |
| 补技术方案 | 使用 product-architecture，根据产品设计制定总体技术方案。 |
| 做一个模块 | 使用 product-module-design，为用户管理模块写详细设计，再按设计开发和验证。 |
| 看页面效果 | 使用 product-prototype，为这些后台页面生成 HTML 原型。 |
| 诊断失败 | 使用 product-diagnosis，分析阶段检查失败的根因，给出证据和修复建议。 |
| 核对交付情况 | 使用 product-workflow，检查过期产物、测试证据和遗留项，生成交付清单。 |

完整链路依赖前序产物。指定某个阶段时，先提供该阶段所需材料；独立的原型、绘图或转换任务可直接使用对应技能。

### 4. 明确本次做到哪里

在 `原始需求.md` 顶部声明本次交付范围，结项会按范围检查：

```text
交付范围：产品设计
```

| 可选值 | 交付到哪里 |
|---|---|
| `产品设计` | 已确认需求与产品设计文档 |
| `设计到模块` | 再包含总体架构与模块详细设计 |
| `全链` | 再包含实现代码、实际检查与测试证据 |

交付范围需要明确声明，缺失或无法识别会阻断结项。只整理需求时，在新基线首行写 `本次交付：仅需求澄清`。你确认后，通过 `--check-baseline` 即可移交。访谈报告会分别记录材料出处和本期决定，只有明确采用的条目才进入本期需求清单。

已有项目可以在根目录添加 `product-workflow.json`，统一指定文档与源码路径、技术栈、检查命令和模块来源范围。详见[项目配置说明](product-workflow/references/project-config.md)与[配置示例](product-workflow/references/project-config.example.json)。

## 技能索引

需要查看具体输入、输出、工作步骤和检查要求时，打开对应技能说明：

| Skill | 负责什么 |
|---|---|
| [product-requirement](product-requirement/SKILL.md) | 需求访谈、澄清、确认与需求基线 |
| [product-design](product-design/SKILL.md) | 业务流程、页面、字段、交互、线框和 AC |
| [product-architecture](product-architecture/SKILL.md) | 总体技术方案、系统分层、数据模型与组件树 |
| [product-module-design](product-module-design/SKILL.md) | 模块前后端设计、DDL、API 契约与测试设计 |
| [product-development](product-development/SKILL.md) | 按技术栈与模块设计实现前后端代码 |
| [product-e2e-test](product-e2e-test/SKILL.md) | Playwright 用例、AC 关联与功能验证 |
| [product-diagnosis](product-diagnosis/SKILL.md) | 只读诊断根因，输出报告和修复建议；修复回到对应阶段 |
| [product-workflow](product-workflow/SKILL.md) | 阶段路由、产物契约、来源检查与结项 |
| [product-ui-spec](product-ui-spec/SKILL.md) | B 端后台视觉、主题与组件交互规范 |
| [product-prototype](product-prototype/SKILL.md) | ASCII 线框、HTML 静态原型和页面复刻 |
| [product-diagram](product-diagram/SKILL.md) | 交付图表生成、导出与来源维护 |
| [product-doc-convert](product-doc-convert/SKILL.md) | Word、Markdown 和特定 Excel 结构的转换 |

## 许可证

本项目采用 [MIT License](LICENSE)。
