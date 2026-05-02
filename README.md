# 点金手 (dianjinshou)

> 点石成金，一眼看透博主含金量。

网红博主收入估算工具，基于公开数据和行业基准，估算博主的月收入与年收入。

## 支持平台

- 小红书（已实现）
- 更多平台开发中...

## 覆盖品类

| 品类 | 广告单价（元/粉/次） | 月合作频次 |
|------|---------------------|-----------|
| 财经 | 0.05 - 0.10 | 2-4 次 |
| 美妆 | 0.03 - 0.05 | 4-8 次 |
| 科技 | 0.04 - 0.08 | 2-4 次 |
| 生活 | 0.02 - 0.04 | 3-6 次 |
| 母婴 | 0.04 - 0.06 | 3-5 次 |

## 收入模型

估算覆盖 4 大收入来源：

- **品牌广告**：品牌合作推广，按粉丝量级 × 品类单价 × 合作频次
- **知识付费**：付费课程、社群、咨询，按粉丝数 × 转化率 × 客单价
- **平台激励**：创作者基金、流量分成，按月均阅读量 × CPM
- **带货佣金**：商品橱窗、直播带货，按 GMV × 佣金率

智能修正因子：
- 粉丝量级分 5 档（nano / micro / mid / top / mega），头部博主有溢价乘数
- 互动率（赞藏比）修正，内容质量越高广告溢价越大

## 使用方式

### 离线模式（直接传入数据）

```bash
python3 scripts/estimate.py \
  --platform xiaohongshu \
  --data '{"followers": 1000000, "likes": 5000000, "notes_count": 500, "category": "finance", "username": "韭圈儿"}'
```

### 在线模式（配合小红书 MCP 工具）

先通过 MCP 获取博主主页数据，再传入 `--profile` 参数：

```bash
python3 scripts/estimate.py \
  --platform xiaohongshu \
  --category finance \
  --profile '{"basicInfo": {"nickname": "也谈钱", "fans": "15万"}, ...}'
```

### 输出示例

```json
{
  "platform": "xiaohongshu",
  "username": "韭圈儿",
  "followers": 1000000,
  "category": "finance",
  "category_cn": "财经",
  "income_estimate": {
    "brand_deals": {"monthly": [150000, 800000], "annual": [1800000, 9600000]},
    "knowledge_payment": {"monthly": [41250, 249166], "annual": [495000, 2989992]},
    "platform_incentive": {"monthly": [6000, 15000], "annual": [72000, 180000]},
    "affiliate": {"monthly": [500, 4500], "annual": [6000, 54000]},
    "total": {"monthly": [197750, 1068666], "annual": [2373000, 12823992]}
  },
  "confidence": "medium",
  "notes": ["百万粉博主通常有更高的品牌溢价和独家合作", "财经品类广告单价较高，但合作频次低于美妆等品类"]
}
```

## 作为 Claude Skill 使用

将本仓库 clone 到 `~/.claude/skills/` 目录即可自动发现：

```bash
cd ~/.claude/skills/
git clone https://github.com/nuddles-w/dianjinshou.git
```

然后在对话中说"估算 XX 博主的收入"即可触发。

## License

MIT
