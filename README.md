# RehaMind · 运动康复助手

**华为 ICT 创新赛 · 三人团队**　 / 　Java 21 · Python · Nexent · MCP · ChromaDB · React

用户描述伤情后，系统追问缺失信息，关联随访记录与训练方案。审核人员可以追溯评估依据，只有获批方案才能生效。演示使用合成数据。

**我的职责**　队长兼核心开发，负责系统架构、随访与审核服务、Nexent 智能体编排和系统集成。团队共同完成交互核验与检索评测。

[检索源码](src/bridge.py)　·　[单元测试](tests/test_bridge.py)　·　[两跳检索与评测](engineering.md)　·　[患者端界面](assets/overview.png)

## 谁可以读取数据，谁可以改变状态

```mermaid
flowchart TD
    UI["React · 用户描述与随访"] --> API["Spring Boot · 档案服务"]
    API --> GW["Starlette · Nexent 工作流"]
    GW -->|候选事实与原文| API
    API --> RULE["已确认事实 · 规则分流"]
    RULE --> DB[("MySQL · 评估快照")]
    GW --> MCP["只读 MCP 工具"]
    MCP -->|限定当前档案| API
    MCP --> RAG["ChromaDB · 证据检索"]
    DB --> PLAN["候选方案"]
    PLAN --> REVIEW{"指定审核人批准？"}
    REVIEW -->|是| LIVE["新方案生效"]
    REVIEW -->|否| OLD["保留当前版本"]
```

## 工程结构与技术选型

| 完整工程目录 | 技术 | 关键职责 |
| --- | --- | --- |
| `web/src` | React · TypeScript | 随访录入、训练进度、审核交互 |
| `src/main/java/io/rehamind/cases` | Spring Boot · JDBC · MySQL | 处理档案、消息重试、方案版本和审核事务 |
| `ai_gateway` | Python · Starlette · Pydantic | 组织模型请求，隔离文本、图片和检索任务 |
| `nexent_workflows` | Nexent SDK · FastMCP | 调用只读工具，检查工具记录与引用编号 |
| `rag` | 双语 TF-IDF · ChromaDB | 根据首轮证据选择关联概念，排除同源文档 |
| `rag/evaluation/external` | BM25 · 多语 E5 · ONNX | 离线对比检索策略，独立于用户端实时检索 |

## 运行一段检索代码

完整应用保留在私有仓库。这里抽出 [第一轮检索后的关系校验函数](src/bridge.py)，配套 [7 个测试](tests/test_bridge.py)。在仓库根目录使用 Python 3.9+ 执行，无需模型、数据库或密钥。

```sh
python3 -B -m unittest discover -s tests -v
```

当第一轮命中了证据 E1，第二轮能否沿关系 R1 继续？函数同时检查关系编号、适用类别、审核状态和证据归属。条件不满足时抛出异常，避免将不相关的证据串成一条推理链。

## 验证结果

| 范围 | 结果 | 说明 |
| --- | --- | --- |
| 当前公开模块 | 7 / 7 通过 | 可在本仓库直接复现 |
| 完整工程 | Java 369 项、Python 152 项通过 | 2026-12-25 隔离测试摘要 |
| Nexent 平台 | 14 / 18 符合严格流程要求 | 小规模工作流评估 |
| 中文离线检索 | Recall@10 为 52.9% | 比单用 E5 高 1.4 个百分点，[查看基线和失败样本](engineering.md) |

## 产品演示

![患者端恢复概览，展示疼痛、训练记录、康复阶段与重返运动状态](assets/overview.png)

## 同样的疼痛评分，为什么训练安排会不同？

在一次合成随访对照中，两组昨天都完成了 2 组、15 分钟训练，今天的疼痛评分都是 4 分。只改变一个输入，即练后活动起来是否更轻松。

| 练后活动感受 | 演示系统的响应 | 用户看到的内容 |
| --- | --- | --- |
| 比之前轻松 | 在已批准方案的范围内安排训练 | 当天的目标组数与时长 |
| 比之前困难 | 暂缓训练，保留随访记录 | 暂缓原因与下一步提示 |

[打开第二种情况下的患者端实拍界面](assets/pause.png)。这个案例展示软件如何处理不同输入，不能用于判断真实伤情或制定训练计划。

## 系统如何分工

| 环节 | 实现 | 关键约束 |
| --- | --- | --- |
| 伤情采集 | React、Python、Nexent | 保留候选事实及其消息来源，缺失信息通过追问补齐 |
| 风险分流 | Spring Boot、MySQL | 后端根据已确认事实执行规则，保存评估快照 |
| 解释与检索 | MCP、ChromaDB | 工具只读当前消息与档案绑定的评估，检索资料附出处 |
| 随访与审核 | 方案版本、审核权限 | 指定审核人批准后方案才生效，专业人员记录重返运动结论 |

[档案并发和审核边界](design.md) · [Gavin Lau](https://github.com/GavinLau14)
