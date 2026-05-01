"""收入估算模型：行业基准数据和计算逻辑。"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class CategoryBenchmark:
    ad_price_per_follower: tuple[float, float]  # 元/粉/次 (min, max)
    monthly_deals: tuple[int, int]  # 月合作次数 (min, max)
    knowledge_conversion_rate: tuple[float, float]  # 知识付费转化率
    knowledge_unit_price: tuple[int, int]  # 知识付费客单价（元）
    affiliate_rate: tuple[float, float]  # 带货佣金率
    monthly_gmv_per_follower: tuple[float, float]  # 月 GMV / 粉丝数
    label: str = ""
    label_cn: str = ""


BENCHMARKS: dict[str, CategoryBenchmark] = {
    "finance": CategoryBenchmark(
        ad_price_per_follower=(0.05, 0.10),
        monthly_deals=(2, 4),
        knowledge_conversion_rate=(0.005, 0.01),
        knowledge_unit_price=(99, 299),
        affiliate_rate=(0.05, 0.15),
        monthly_gmv_per_follower=(0.01, 0.03),
        label="Finance",
        label_cn="财经",
    ),
    "beauty": CategoryBenchmark(
        ad_price_per_follower=(0.03, 0.05),
        monthly_deals=(4, 8),
        knowledge_conversion_rate=(0.001, 0.003),
        knowledge_unit_price=(49, 199),
        affiliate_rate=(0.15, 0.30),
        monthly_gmv_per_follower=(0.05, 0.15),
        label="Beauty",
        label_cn="美妆",
    ),
    "tech": CategoryBenchmark(
        ad_price_per_follower=(0.04, 0.08),
        monthly_deals=(2, 4),
        knowledge_conversion_rate=(0.003, 0.005),
        knowledge_unit_price=(99, 399),
        affiliate_rate=(0.03, 0.10),
        monthly_gmv_per_follower=(0.02, 0.05),
        label="Tech",
        label_cn="科技",
    ),
    "lifestyle": CategoryBenchmark(
        ad_price_per_follower=(0.02, 0.04),
        monthly_deals=(3, 6),
        knowledge_conversion_rate=(0.001, 0.002),
        knowledge_unit_price=(29, 99),
        affiliate_rate=(0.10, 0.25),
        monthly_gmv_per_follower=(0.03, 0.10),
        label="Lifestyle",
        label_cn="生活",
    ),
    "parenting": CategoryBenchmark(
        ad_price_per_follower=(0.04, 0.06),
        monthly_deals=(3, 5),
        knowledge_conversion_rate=(0.002, 0.004),
        knowledge_unit_price=(49, 199),
        affiliate_rate=(0.10, 0.20),
        monthly_gmv_per_follower=(0.03, 0.08),
        label="Parenting",
        label_cn="母婴",
    ),
}

TIER_MULTIPLIERS = {
    "nano": (0.6, 0.8),       # < 1万粉
    "micro": (0.8, 1.0),      # 1-10万粉
    "mid": (1.0, 1.2),        # 10-50万粉
    "top": (1.2, 1.5),        # 50-100万粉
    "mega": (1.5, 2.0),       # 100万粉+
}


def _get_tier(followers: int) -> str:
    if followers < 10_000:
        return "nano"
    if followers < 100_000:
        return "micro"
    if followers < 500_000:
        return "mid"
    if followers < 1_000_000:
        return "top"
    return "mega"


def _engagement_factor(followers: int, likes: int) -> float:
    """互动率修正系数。赞藏比越高说明内容质量越好，广告溢价越高。"""
    if followers == 0:
        return 1.0
    ratio = likes / followers
    if ratio > 10:
        return 1.3
    if ratio > 5:
        return 1.15
    if ratio > 2:
        return 1.0
    if ratio > 1:
        return 0.85
    return 0.7


@dataclass
class IncomeRange:
    monthly_min: int
    monthly_max: int

    @property
    def annual_min(self) -> int:
        return self.monthly_min * 12

    @property
    def annual_max(self) -> int:
        return self.monthly_max * 12

    def to_dict(self) -> dict:
        return {
            "monthly": [self.monthly_min, self.monthly_max],
            "annual": [self.annual_min, self.annual_max],
        }


@dataclass
class EstimateResult:
    platform: str
    username: str
    followers: int
    category: str
    category_cn: str
    brand_deals: IncomeRange
    knowledge_payment: IncomeRange
    platform_incentive: IncomeRange
    affiliate: IncomeRange
    confidence: str
    notes: list[str] = field(default_factory=list)

    @property
    def total(self) -> IncomeRange:
        return IncomeRange(
            monthly_min=self.brand_deals.monthly_min + self.knowledge_payment.monthly_min + self.platform_incentive.monthly_min + self.affiliate.monthly_min,
            monthly_max=self.brand_deals.monthly_max + self.knowledge_payment.monthly_max + self.platform_incentive.monthly_max + self.affiliate.monthly_max,
        )

    def to_dict(self) -> dict:
        return {
            "platform": self.platform,
            "username": self.username,
            "followers": self.followers,
            "category": self.category,
            "category_cn": self.category_cn,
            "income_estimate": {
                "brand_deals": self.brand_deals.to_dict(),
                "knowledge_payment": self.knowledge_payment.to_dict(),
                "platform_incentive": self.platform_incentive.to_dict(),
                "affiliate": self.affiliate.to_dict(),
                "total": self.total.to_dict(),
            },
            "confidence": self.confidence,
            "notes": self.notes,
        }


def estimate_income(
    platform: str,
    username: str,
    followers: int,
    likes: int = 0,
    notes_count: int = 0,
    category: str = "lifestyle",
) -> EstimateResult:
    bm = BENCHMARKS.get(category, BENCHMARKS["lifestyle"])
    tier = _get_tier(followers)
    tier_lo, tier_hi = TIER_MULTIPLIERS[tier]
    eng = _engagement_factor(followers, likes)

    # 品牌广告
    ad_lo = int(followers * bm.ad_price_per_follower[0] * bm.monthly_deals[0] * tier_lo * eng)
    ad_hi = int(followers * bm.ad_price_per_follower[1] * bm.monthly_deals[1] * tier_hi * eng)

    # 知识付费
    kp_lo = int(followers * bm.knowledge_conversion_rate[0] * bm.knowledge_unit_price[0] / 12)
    kp_hi = int(followers * bm.knowledge_conversion_rate[1] * bm.knowledge_unit_price[1] / 12)

    # 平台激励（基于月均阅读量估算，CPM 2-5 元）
    avg_views = followers * 0.1 if notes_count > 0 else 0
    pi_lo = int(avg_views * 30 * 2 / 1000)
    pi_hi = int(avg_views * 30 * 5 / 1000)

    # 带货佣金
    gmv_lo = followers * bm.monthly_gmv_per_follower[0]
    gmv_hi = followers * bm.monthly_gmv_per_follower[1]
    af_lo = int(gmv_lo * bm.affiliate_rate[0])
    af_hi = int(gmv_hi * bm.affiliate_rate[1])

    # 置信度
    if followers > 100_000 and likes > 0 and notes_count > 50:
        confidence = "medium"
    elif followers > 500_000:
        confidence = "medium"
    else:
        confidence = "low"

    notes_list: list[str] = []
    if tier == "mega":
        notes_list.append("百万粉博主通常有更高的品牌溢价和独家合作")
    if category == "finance":
        notes_list.append("财经品类广告单价较高，但合作频次低于美妆等品类")
    if eng > 1.1:
        notes_list.append("互动率优秀，品牌合作溢价空间大")
    elif eng < 0.85:
        notes_list.append("互动率偏低，可能影响品牌合作定价")
    if likes > 0 and likes / max(followers, 1) > 5:
        notes_list.append("赞藏比极高，内容质量突出")

    return EstimateResult(
        platform=platform,
        username=username,
        followers=followers,
        category=category,
        category_cn=bm.label_cn,
        brand_deals=IncomeRange(ad_lo, ad_hi),
        knowledge_payment=IncomeRange(kp_lo, kp_hi),
        platform_incentive=IncomeRange(pi_lo, pi_hi),
        affiliate=IncomeRange(af_lo, af_hi),
        confidence=confidence,
        notes=notes_list,
    )
