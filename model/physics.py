"""第 0、1 层共用的提纯保留率，参数由调用方从 YAML 读取。"""

import math


def purification_yield(eta1: float, eta2: float, alpha: float) -> float:
    if not (0 < eta1 <= eta2 < 1 and 0 < alpha < math.inf):
        raise ValueError(f"提纯参数越界: {eta1=} {eta2=} {alpha=}")
    return ((1 - eta2) / (1 - eta1)) ** alpha
