<img src="assets/rei-ascii.png" alt="agent-stack — Hermes、OMP 和 Codex。红日映衬下的绫波丽 ASCII 肖像。" width="100%">

# agent-stack

[English](README.md) · [Русский](README.ru.md) · **简体中文**

我经常在 **Hermes、OMP、Codex 和 Antigravity** 之间切换。每次打开新终端，我都得重新解释一遍，怎样才算「做完了」。

所以我把常用的做法放在这里：怎么验证改动、交接时要留下什么，以及什么时候值得把任务拆开。

[我的工具栈](#我的工具栈) · [快速开始](#先预览再安装) · [Daily 与 Deep](#daily-与-deep) · [Economy Swarm](#economy-swarm) · [组件](#选择组件) · [安全](docs/security.md)

**1.1.0** · [更新日志](CHANGELOG.md) · [兼容性矩阵](docs/compatibility.md) · [原创代码和文本采用 MIT 许可](docs/security.md#licensing)

## 在 Linux 上试用配置

先在临时目录里生成包含 12 个技能的配置。要使用全部 42 个技能，请在两条命令后都加上 `--design`。无需账号，不调用模型、不安装软件包，也不修改现有配置。请在仓库根目录使用 Python 3.12+。

```sh
store=$(mktemp -d)
python3 -B installers/parity.py sync agy-local --store "$store"
python3 -B installers/parity.py diff agy-local --store "$store"
```

预期结果为 `"drift": []`。在目标机器上，也可以把 `agy-local` 换成 `omp-local`、`omp-cloud` 或 `agy-cloud`。[安装到现有配置及回滚](docs/compatibility.md#existing-profiles)。只装一个技能时，请先[预览](#先预览再安装)。

## 我的工具栈

下面是我平时使用的工具。[安装器](#先预览再安装)只复制[清单](manifest.yaml)中的规则、技能和模板。

| 场景 | 我用的工具 |
| :--- | :--- |
| 日常工作 | **Tern** 是我的终端。我用 [OMP](runtimes/omp/README.md) 写代码，用 [Codex](runtimes/codex/README.md) 处理仓库任务，用 [Hermes](runtimes/hermes/README.md) 的独立配置处理周期性工作。 |
| 代码导航 | [CodeGraph](https://github.com/colbymchenry/codegraph) 查调用链，**LSP** 查引用和重命名，`rg` 搜文本，`ast-grep` 搜语法结构。 |
| 控制上下文 | [RTK](https://github.com/rtk-ai/rtk) 精简命令输出，`jq` 筛选字段，OMP 折叠长文件。我用 [ECC](shared/skills/ecc-context-budget/SKILL.md) 找出占用上下文的内容。 |
| 决策辅助 | [Jev](integrations/jev/README.md) 通过 MCP 建议路由、浏览器操作或检查步骤。是否执行由客户端决定。 |
| 共享记忆 | **Personal OS** 保存项目笔记、任务负责人和交接记录。[kon4-os](https://github.com/typakon4/kon4-os) 是开源本地版。代码通过 Git 传递。 |
| 设计 | [30 个可选技能](design/README.md)：一套参考图工作流，加上 29 个从 Taste、Emil 和 Impeccable 改编的技能。按需选择，再用浏览器验收。 |
| 交付 | **Git**、`gh`、针对性测试和[交付验证](shared/skills/proof-gated-coding-delivery/SKILL.md)。[GitHub Actions](.github/workflows/validate.yml) 在 Linux 和 Windows 上检查可移植组件。 |

<details>
<summary>如何控制上下文 · CodeGraph、RTK 和缓存</summary>

进入**单个仓库**，不要在所有项目的父目录中建立索引。若尚无索引，执行一次 `codegraph init`，将 `.codegraph/` 保留在本地。以本仓库为例：

```sh
codegraph status
codegraph node destination_root -p .
rtk rewrite 'git status'
```

查询同一个函数时，`node` 返回 **833 字节**，而 `explore` 即使只查一个文件也返回了 **10,897 字节**。要查调用链，可在客户端配置 `codegraph serve --mcp`，把仓库的绝对路径传给 `projectPath`。直接复用返回的源码。索引过期时运行 `codegraph sync`。

RTK 扩展只改写支持的 shell 命令，不处理文件读取。上面的命令只显示改写结果，不启用扩展。我保留完整报错，按行读取代码，默认先读 100 行。`promptCacheFanout` 让支持的模型复用提示词前缀，不保证命中缓存。字节数也不等于计费 token 数。

</details>

<details>
<summary>本机工具 · 任务交接、审查和其他实验</summary>

- **Personal OS** 是单独的 MCP 服务。我先读取最新版本，认领无人负责的任务，记录验证结果和下一步，再关闭任务。聊天记录不会同步。也可以使用 [kon4-os 双客户端示例](https://github.com/typakon4/kon4-os#connect-two-clients)或[空白交接模板](shared/templates/handoff.md)。
- **本机 OMP** 有代码搜索、审查、安全检查、翻译和图片审查代理。我按需使用 TDD、系统化调试和代码审查技能。LoopX 技能用于项目和 PR 管理，不随本仓库分发。
- **其他环境** 还试过 `checked-work`（带文件哈希的验证凭据）、重复读取去重、`/work-usage`、Graphify、`agent-browser`、`agent-desktop` 和通过 ACP 调用 Antigravity。这些不是必需依赖，也不由本仓库安装。参见[兼容性](docs/compatibility.md)和 [Jev 集成](integrations/jev/README.md)。

</details>

## 先预览再安装

需要 **Python 3.12+**。在仓库根目录选择对应的命令，只预览安装计划，不写入文件。

```sh
python installers/install.py omp --dry-run
python installers/install.py hermes --dry-run
python installers/install.py codex --dry-run
```

<details>
<summary>安装单个技能，保留已有副本</summary>

平台原生入口：`./installers/install.sh codex`，或在 PowerShell 中运行 `./installers/install.ps1 codex`。

检查所选技能时，请指定目标运行时或配置档案已存在的绝对根路径。运行下面的示例前，先设置 `HERMES_HOME`：

```sh
./installers/install.sh hermes \
  --component proof-gated-coding-delivery \
  --destination "$HERMES_HOME" \
  --no-clobber \
  --dry-run
```

审核计划并授权安装后，将 `--dry-run` 替换为 `--apply`。

- 写入操作必须同时提供 `--component` 和 `--destination`。
- Destination 是所选运行时或配置档案的根目录，必须位于本仓库及运行时源代码目录之外。
- `--no-clobber` 会拒绝覆盖已有目标。不提供 destination 时，无法检查本地文件冲突。
- 有意替换且未使用 `--no-clobber` 时，旧版本会保存到备份中；需要恢复时请手动操作。
- `optional` 组件必须显式选择。`manual` 片段需要手动合并到现有指令中，安装器不会应用它们。

更多示例和恢复说明：[可移植性](docs/portability.md)。

</details>

## Daily 与 Deep

| OMP 预设 | 默认模型 | 小任务 | 规划 | 复杂任务 |
| :--- | :--- | :--- | :--- | :--- |
| `Daily` | Luna 6 High | Luna 6 Low | Sol 6.2 High | Sol 6.2 High |
| `Deep` | Astra 6.3 Medium | Luna 6 Medium | Astra 6.3 Medium | Astra 6.3 High |

我默认使用 `Deep`。先阅读[配置示例](runtimes/omp/presets.example.yml)，确认当前账号可用的模型。在仓库根目录用 POSIX shell 启动新会话，无需覆盖自己的配置：

```sh
omp models openai-codex
omp --config "$PWD/runtimes/omp/presets.example.yml" --preset Deep
```

另一个预设用 `--preset Daily`。示例默认**关闭**按调用选择模型的功能。预设分配角色，调用权限需另行配置。

## Economy Swarm

<img src="assets/deep.svg" alt="Astra 制订计划，两个隔离的 Terra 代理各自返回一个补丁，再由 Astra 合并验证。" width="100%">

小改动和紧密耦合的任务交给一个代理。对于相互独立的文件，Deep 的 `swarmworker` 角色使用 **Terra 6.1 Medium**，最多同时运行两个。补丁不会自动应用，我先逐个审查，再一起验证。

```sh
python installers/install.py omp --component economy-swarm --dry-run
python runtimes/omp/skills/economy-swarm/plan.py parity/wave.json \
  --worker-model openai-codex/gpt-6.1-terra:medium --max-workers 2
```

编译器只检查文件分工是否重叠并输出计划，不会启动代理或授予权限。请在干净的 Git 仓库根目录运行[双文件试验](runtimes/omp/skills/economy-swarm/references/native-omp.md#two-file-trial)。两个本地代理的补丁已通过联合验证，尚未与单代理运行比较成本。Antigravity 使用[独立工作流](parity/skills/bounded-swarm/SKILL.md)，不调用 OMP Task。

## 哪些内容可以迁移

| 仓库中的内容 | 留在本机的内容 |
| --- | --- |
| 验证规则和选定的技能 | 凭据、模型设置和 MCP 连接 |
| 空白交接模板 | 会话、日志、计划任务和私人笔记 |

[清单](manifest.yaml)列出了每个组件的安装位置。安装技能不会升级运行时或同步会话。另见[兼容性](docs/compatibility.md)和 [Codex Cloud 俄语指南](docs/codex-cloud.md)。

## 选择组件

| 组件 | 适用代理 | 用途 |
| --- | --- | --- |
| [economy-swarm](#economy-swarm) | OMP | 拆分独立任务，审查各自的补丁 |
| `verification` | Hermes / OMP / Codex | 已审核的验证指令；复制文件不会自动加载指令 |
| `proof-gated-coding-delivery` | Hermes / OMP / Codex | 区分实现完成、运行时验证和发布就绪 |
| `knowledge-combine` | Hermes / OMP / Codex | 可选的知识整理流程；由用户选择存储位置 |
| `handoff-template` | Hermes / OMP / Codex | 空白工作交接模板 |
| `ecc-context-budget` / `ecc-workflow-eval` | Hermes / OMP | 经过选择性改编的 ECC 技能，有独立的离线检查记录 |
| `personal-operator-baseline` | 仅 Hermes | Hermes 专用工作规则 |
| `hermes-soul-fragment` / `codex-agents-fragment` | 各自对应的运行时 | 手动合并到现有指令中 |
| `design-reference-loop` | Hermes / OMP / Codex | 需求 → 参考 → 方案 → 用户选择 → 实现 → 验证 |
| 29 个[设计技能](design/README.md) | Hermes / OMP / Codex | Taste、Emil 和 Impeccable 的共享静态改编版，按需选择 |
| `design-routing-fragment` | Hermes / OMP / Codex | 手动合并设计技能选择规则 |

全部 **30 个设计技能** 均位于 `shared/skills`，状态为 `optional`。可以为三个运行时分别预览同一个组件：

```sh
python installers/install.py hermes --component impeccable-design --dry-run
python installers/install.py omp --component impeccable-design --dry-run
python installers/install.py codex --component impeccable-design --dry-run
```

图像生成、浏览器、子代理等能力由宿主提供。如果缺少必要工具，技能必须明确报告限制。`prototype`、`pick-ui-library` 和 `review-animations` 在所有运行时中仍然只能显式调用。Impeccable 仅包含静态指导，不包含其引擎或 hooks。

[Manifest](manifest.yaml) 定义组件状态、目标路径、依赖和 `tested_on`。`reviewed` 表示材料已审核；`optional` 要求显式选择；`manual` 要求手动合并。空的 `tested_on` 不代表已完成运行时验证。

## 文件安装与代理行为需要分别验证

测试会在临时目录中执行选择性安装，并比较文件哈希。这不能证明已打开的聊天能够发现技能、模型会遵循指令或输出质量有所提高。

ECC 另有通过 OMP 和 Windows Hermes 执行的技能发现与读取检查：[结果及限制](docs/portability.md#selective-ecc-adaptations)。新的 OMP 进程能够发现资源，而已有会话未加载新目录。文件安装与运行中会话的技能目录刷新是不同事件。

可选的 [OMP 原生 ECC 实验](runtimes/omp/README.md#native-ecc-trial-ecc-safe) 在独立配置档案中使用固定版本的 Pi adapter。其 PowerShell 启动器保持额外规则和生命周期脚本禁用。该实验独立于常规 OMP 配置，不会替换后者。

## 在 Codex Cloud 中继续工作

为 `typakon4/agent-stack` 创建云环境，使用当前 `master`，并通过 [Codex Cloud 指南（俄语）](docs/codex-cloud.md) 传递上下文。指南包含验证命令、选择性安装技能的示例和可直接复制的任务交接文本。本机的个人技能和进程不会自动迁移到 Cloud。

## 安全与配置归属

预览和安装会检查源文件名及明显的凭据特征，不会输出匹配到的值。这项保护无法保证检测到所有秘密信息；仍需人工审核源文件和 diff。

不要将密钥、浏览器配置档案、私人知识、原始聊天记录或运行时状态加入仓库。工具已登录并不意味着获得发布、发送消息、购买、删除或部署的权限。详见[安全边界](docs/security.md)。

Jev 仍是**外部依赖**，固定在提交 `08473a5496864e8c97ee6f8f58980131ae16aed2`。本仓库不包含其源代码、MCP 配置、凭据或 replay。设计检查器离线运行，尚未连接实时设计方案选择适配器。详见 [Jev 集成](integrations/jev/README.md)。

## 验证

```sh
python -B tests/validate_manifest.py
python -B -m unittest discover -s tests -v
python -B -m unittest discover -s design/tests -v
```

GitHub Actions 在 Linux 和 Windows 上使用 Python 3.12、3.14 执行检查，并预览平台原生安装器。检查涵盖 manifest、设计技能哈希、选择性安装、路径边界，以及文件和 Git 历史中的明显秘密信息。测试使用临时运行时目录。模型行为、视觉质量及真实 Jev 调用需要另行评估。

## 添加技能或运行时

检查工具需求、来源、许可证以及访问和发布边界。在 manifest 中添加 source、明确的 targets 和状态，然后针对约定的 destination 执行预览。保留原生策略，避免替换整个配置。详见[架构](docs/architecture.md)。

五个基础提交保留在历史中；当前文件树已移除过时的 Hermes-only 文件。

<sub>ASCII 肖像改编自[原版海报](assets/agent-stack-cover.jpg)。绫波丽同人作品。本项目与《新世纪福音战士》及各运行时的开发者无关联。</sub>
