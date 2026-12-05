#!/usr/bin/env python3
"""
第 1 层属性、异种灵气、本源/时空与种族内秉模型验算脚本。
联立读取 data/physics.yaml 与 data/elements_races.yaml，验证跨层自洽性并输出直观推演表。
"""

import math
from pathlib import Path
import yaml


ROOT = Path(__file__).resolve().parent.parent


def load_yaml(rel_path: str) -> dict:
    with open(ROOT / rel_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def purification_yield(eta1: float, eta2: float, alpha: float) -> float:
    return ((1.0 - eta2) / (1.0 - eta1)) ** alpha


def verify_and_report() -> None:
    phys = load_yaml("data/physics.yaml")
    l1 = load_yaml("data/elements_races.yaml")

    alpha = phys["laws"]["purification"]["alpha"]
    beta = phys["laws"]["phase_barrier"]["impurity_penalty_beta"]
    c_eta = phys["laws"]["tribulation"]["impurity_multiplier_c_eta"]
    lss_energy = (
        phys["spirit_stones"]["tiers"][0]["rho_q_per_cm3"]
        * phys["spirit_stones"]["standard_volume_cm3"]
    )

    # 1. 五行零和权衡断言
    print("=== 1. 五行属性物理偏置与零和均值校验 ===")
    bias_keys = [
        "rho_penetration",
        "burst_power",
        "stability_defense",
        "conversion_purity",
        "storage_fluidity",
    ]
    for eid, e in l1["five_elements"].items():
        vals = [e[k] for k in bias_keys]
        gmean = math.prod(vals) ** (1.0 / len(vals))
        assert 0.95 <= gmean <= 1.05, f"五行 {e['name']} 几何均值 {gmean:.3f} 超出零和平衡区间 [0.95, 1.05]"
        print(f"  {e['name']:<4} | 几何均值 = {gmean:.3f} | 穿透={e['rho_penetration']:.2f} 爆发={e['burst_power']:.2f} 稳定={e['stability_defense']:.2f} 纯度={e['conversion_purity']:.2f} 流动={e['storage_fluidity']:.2f}")

    # 2. 本源道法 vs 普通灵气修炼成本推演
    print("\n=== 2. 本源道法热力学成本推演（环境基准纯度 0.55） ===")
    env_eta = 0.55
    normal_eta = phys["cultivation_realms"][1]["typical_purity"]  # 筑基基准 0.78
    origin_min = l1["origin_and_spacetime"]["origin_dao"]["min_purity"]
    origin_tgt = l1["origin_and_spacetime"]["origin_dao"]["target_purity"]

    y_normal = purification_yield(env_eta, normal_eta, alpha)
    y_origin_min = purification_yield(env_eta, origin_min, alpha)
    y_origin_tgt = purification_yield(env_eta, origin_tgt, alpha)

    print(f"  普通单灵根提纯至 {normal_eta:.2f}: 产率 {y_normal*100:.1f}%（原始消耗倍率 1.00x）")
    print(f"  本源道法提纯至   {origin_min:.2f}: 产率 {y_origin_min*100:.1f}%（原始消耗倍率 {y_normal/y_origin_min:.2f}x）")
    print(f"  极境本源提纯至   {origin_tgt:.2f}: 产率 {y_origin_tgt*100:.1f}%（原始消耗倍率 {y_normal/y_origin_tgt:.2f}x）")

    # 3. 魔修（阴煞）vs 正统修士天劫倍率对比
    print("\n=== 3. 异种灵气（阴煞/魔气）天劫杂质倍率推演 ===")
    for key, eq in l1["exotic_qi"].items():
        trib_mult = 1.0 + c_eta * (1.0 - eq["baseline_purity"])
        print(
            f"  {eq['name']:<10} | 爆发={eq['burst_power_mult']:.2f}x | 基准纯度={eq['baseline_purity']:.2f} "
            f"| 寿元稳度={eq['lifespan_stability_mult']:.2f}x | 天劫杂质倍率={trib_mult:.2f}x"
        )

    # 4. 时空道法能耗账单推演
    print("\n=== 4. 时空道法灵石账单推演 ===")
    sw = l1["origin_and_spacetime"]["spatial_warp"]
    td = l1["origin_and_spacetime"]["temporal_dilation"]
    assert td["time_reversal_allowed_in_mortal_realm"] is False, "人界严禁允许时间倒流！"
    assert math.isclose(
        td["inter_plane_baseline_time_ratio"],
        phys["laws"]["spatial_topology"]["baseline_inter_plane_time_sync"],
        rel_tol=1e-9,
    ), "第 1 层跨位面时间流速比与第 0 层拓扑定义不一致！"

    for dist_km in [100, 1000, 10000]:
        e_array = sw["k_space_q_per_kg_km_exp"] * 70.0 * (dist_km ** sw["distance_exponent"])
        e_free = e_array * sw["free_teleport_multiplier"]
        print(
            f"  跨距 {dist_km:>5} km (单人70kg) | 传送阵: {e_array:>10,.0f} Q ({e_array/lss_energy:>7,.1f} 下品灵石) "
            f"| 徒手瞬移: {e_free:>11,.0f} Q"
        )

    for tau in [2, 5, 10]:
        p_day = td["k_time_q_per_day_per_m3"] * ((tau - 1) ** 2) * 10.0  # 10 m^3 小型阵法
        print(
            f"  时间加速阵 (10 m³, {tau:>2}x 流速) | 日耗灵能: {p_day:>10,.0f} Q/天 ({p_day/lss_energy:>6,.1f} 下品灵石/天)"
        )

    # 5. 灵根分布校验与突破势垒倍率推演
    print("\n=== 5. 灵根共振天线模型与筑基势垒推演 ===")
    roots = l1["spirit_roots"]
    total_share = sum(r["share_among_cultivators"] for r in roots)
    assert math.isclose(total_share, 1.0, rel_tol=1e-9), f"灵根占比之和不为 1: {total_share}"

    base_body_purity = phys["cultivation_realms"][0]["typical_purity"]  # 炼气大圆满基准 0.65
    single_barrier = 1.0 + beta * (1.0 - base_body_purity)
    for r in roots:
        eff_purity = max(0.1, base_body_purity - r["extra_impurity"])
        barrier_mult = (1.0 + beta * (1.0 - eff_purity)) / single_barrier
        print(
            f"  {r['name']:<10} | 修士占比={r['share_among_cultivators']*100:>4.0f}% "
            f"| 吸收增益={r['gain']:.2f} | 有效纯度={eff_purity:.2f} | 筑基势垒倍率={barrier_mult:.2f}x"
        )

    print("\n=== 6. 阻抗匹配与功法术式换能推演（以 100 Q 原始投入计） ===")
    eta_min = phys["laws"]["transduction"]["eta_work_min"]
    eta_max = phys["laws"]["transduction"]["eta_work_max"]

    for im in l1["impedance_matching"]:
        mu = im["mu"]
        assert 0.0 < mu <= 1.0, f"阻抗匹配系数越界: {im['name']} mu={mu}"
        print(f"  [吸纳] {im['name']:<14} | 有效入体={100*mu:>5.1f} Q | 失配反噬噪声={100*(1-mu):>5.1f} Q")

    prev_eta_w = 0.0
    for art in l1["art_and_spell_tiers"]:
        ew = art["eta_work"]
        assert eta_min <= ew <= eta_max, f"功法换能效率超出第0层物理边界 [{eta_min}, {eta_max}]: {art['name']}"
        assert ew > prev_eta_w, f"功法换能效率未单调递增: {art['name']}"
        prev_eta_w = ew
        print(
            f"  [施法] {art['name']:<10} | 有效做功={100*ew:>5.1f} Q | 耗散废热={100*(1-ew):>5.1f} Q "
            f"| 提纯损耗修正={art['alpha_modifier']:.2f}x | 神识算力需求={art['sense_cost_mult']:.1f}x"
        )

    print("\n=== 7. 非生物灵材硬件承载刻度校验 ===")
    mortal_max_rho = phys["laws"]["ascension_threshold"]["mortal_max_stable_rho_q_per_cm3"]
    spirit_max_rho = phys["laws"]["ascension_threshold"]["spirit_max_stable_rho_q_per_cm3"]
    prev_m_rho = 0.0
    prev_m_p = 0.0
    prev_m_mu = 0.0
    for mat in l1["spirit_materials"]:
        rho_m = mat["rho_max_q_per_cm3"]
        p_m = mat["p_max_q_per_s_per_kg"]
        mu_m = mat["typical_mu"]
        assert rho_m > prev_m_rho and p_m > prev_m_p and mu_m > prev_m_mu, (
            f"灵材承载刻度未严格单调递增: {mat['name']}"
        )
        if mat["realm_tier"] == "mortal":
            assert rho_m <= mortal_max_rho, f"人界灵材 {mat['name']} 密度承载超出人界刚度上限"
        else:
            assert rho_m <= spirit_max_rho, f"灵界灵材 {mat['name']} 密度承载超出灵界刚度上限"
        prev_m_rho, prev_m_p, prev_m_mu = rho_m, p_m, mu_m
        print(
            f"  {mat['name']:<18} | rho_max={rho_m:>11,.0f} Q/cm³ "
            f"| P_max={p_m:>14,.0f} Q/s·kg | mu={mu_m:.2f} | 位面={mat['realm_tier']}"
        )

    print("\n[PASS] 第 1 层所有属性平衡、本源成本、时空红线、灵根分布、换能/阻抗与灵材承载断言全部通过。")


if __name__ == "__main__":
    verify_and_report()
