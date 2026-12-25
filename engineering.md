[返回首页](README.md) · [查看方案审核与重试](design.md)

# 从第一轮证据到跨文档核对

## 先确定关联，再查第二份资料

1. 首轮查询返回证据编号与来源编号。没有有效命中时，流程标记证据不足并停止。
2. [关系校验](src/bridge.py) 从候选关系中筛选编号、类别和首轮证据都匹配的记录，只接受 APPROVED 或 BASELINE。
3. 使用关联概念构造第二轮查询，把首轮来源加入排除列表。这样同一篇文档的两个片段不会被当作两个独立来源。

完整工程 `rag/multihop.py` 的调用摘录如下。这里的查询函数依赖私有工程索引，公开测试仅覆盖第 2 步。

```python
excluded_sources = [hop1_hit["sourceId"]]
# 省略查询构造和元数据组装
hop2_res = query_index(
    query=hop2_query,
    scenario_id=scenario_id,
    stage=hop2_stage,
    condition_code=condition,
    limit=2,
    index_dir=index_dir,
    exclude_source_ids=excluded_sources,
    explain=True,
)
```

[测试代码](tests/test_bridge.py) 使用虚构类别 A、B 和证据 E1、E2，覆盖跳过错误关系、基线关系、待审核关系、类别不符、证据错配、证据缺失与空关系集。

## 离线检索对照

团队在 CmedqaRetrieval 开发集上选择参数，再用 [MedicalRetrieval](https://huggingface.co/datasets/C-MTEB/MedicalRetrieval) 的公开 dev 切分作为整库留出集。1,000 条查询、100,999 条候选，每题一条正标注。该实验独立于上面的两跳流程。

| 检索方法 | Recall@10 | nDCG@10 |
| --- | ---: | ---: |
| 原词项排序 | 35.3% | 0.2945 |
| BM25 | 35.8% | 0.2968 |
| 多语 E5 | 51.5% | 0.4461 |
| BM25 与 E5 分数融合 | **52.9%** | **0.4535** |

**融合比单用 E5 多命中 14 题。** 在查询与目标文本没有共同词项的 140 道题里，融合仅命中 14 题。下一步可以固定候选集和评测协议，比较同义词扩展是否改善这组查询。

## 工程验证的范围

- 2026-12-25 的工作区测试包含 Java 后端 369 项和 Python 6 组套件共 152 项，前端通过类型检查。当次未重跑 Playwright。
- Nexent 平台 18 道流程题中有 4 道未通过严格检查，混合阶段问题可能出现路由错误。该指标衡量工作流执行情况。
- 以上为团队实验和工程记录摘要。公开仓库不含原始评测数据、模型权重或完整应用。检索指标和合成随访演示均不代表临床效果。
