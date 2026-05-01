---
name: influencer-income-estimator
description: >
  估算网红博主的月收入和年收入。支持小红书等平台，覆盖财经、美妆、科技、生活、母婴等品类。
  当用户要求估算博主收入、分析博主商业价值、对比博主变现能力时触发。
metadata:
  openclaw:
    requires:
      bins:
        - python3
    emoji: "\U0001F4B0"
    os:
      - darwin
      - linux
---

# 网红博主收入估算

根据博主的公开数据（粉丝数、赞藏数、笔记数、品类等）估算其月收入和年收入。

## 使用方式

### 方式一：在线估算（需要小红书登录）

用户提供博主名称或链接 → 通过 MCP 工具获取数据 → 计算收入。

1. 先用 `mcp__xiaohongshu_mcp__search_feeds` 搜索博主，或用 `mcp__xiaohongshu_mcp__user_profile` 获取主页数据
2. 提取关键指标：粉丝数、获赞与收藏、笔记数量
3. 判断博主品类（finance/beauty/tech/lifestyle/parenting）
4. 调用脚本计算：

```bash
SKILL_DIR="$(dirname "$(realpath "$0")")"
python3 "$SKILL_DIR/scripts/estimate.py" \
  --platform xiaohongshu \
  --data '{"followers": 粉丝数, "likes": 获赞收藏数, "notes_count": 笔记数, "category": "品类", "username": "博主名"}'
```

### 方式二：离线估算（无需登录）

用户直接提供数据：

```bash
SKILL_DIR="$(dirname "$(realpath "$0")")"
python3 "$SKILL_DIR/scripts/estimate.py" \
  --platform xiaohongshu \
  --data '{"followers": 1000000, "likes": 5000000, "notes_count": 500, "category": "finance", "username": "韭圈儿"}'
```

### 方式三：批量对比

对多个博主分别调用脚本，汇总结果后以表格形式对比展示。

## 品类判断指南

根据博主内容关键词判断品类：

- **finance**（财经）：投资、理财、基金、股票、财报、定投、FIRE
- **beauty**（美妆）：护肤、化妆、测评、成分、防晒、面膜
- **tech**（科技）：数码、手机、电脑、AI、编程、软件
- **lifestyle**（生活）：穿搭、家居、旅行、美食、日常
- **parenting**（母婴）：育儿、早教、辅食、孕期、宝宝

## 收入来源说明

估算覆盖 4 大收入来源：

1. **品牌广告**：品牌合作推广，按粉丝量级和品类定价
2. **知识付费**：付费课程、社群、咨询、电子书
3. **平台激励**：创作者基金、流量分成
4. **带货佣金**：商品橱窗、直播带货佣金

## 输出格式

脚本输出 JSON，包含各收入来源的月/年区间估算、置信度和分析备注。
AI 应将 JSON 结果转化为用户友好的格式呈现（加粗列表，不用表格）。

## 注意事项

- 收入估算基于行业基准和公开数据，实际收入可能有较大偏差
- 头部博主（50万粉+）通常有更高的溢价能力
- 财经、科技品类广告单价高于生活、美妆品类
- 有出书、App 等额外变现渠道的博主，实际收入会更高
