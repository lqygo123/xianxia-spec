#!/usr/bin/env python3
"""
第 0 层物理公理与相变刻度一致性验算脚本。
读取 data/physics.yaml，校验边界连续性、守恒律无套利性，并输出直观推导表。
"""

import math
from pathlib import Path
import yaml


ROOT = Path(__file__).resolve().parent.parent
PHYSICS_PATH = ROOT / "data" / "physics.yaml"


def load_physics() -> dict:
    with open(PHYSICS_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def purification_yield(eta1: float, eta2: float, alpha: float) -> float:
    """提纯产率: Y(eta1 -> eta2) = ((1 - eta2) / (1 - eta1)) ** alpha"""
    assert 0.0 < eta1 <= eta2 < 1.0, f"Invalid purity range: {eta1} -> {eta2}"
    return ((1.0 - eta2) / (1.0 - eta1)) ** alpha


def verify_and_report(data: dict) -> None:
    tnt_kg_per_q = data["units"]["energy"]["tnt_kg_per_q"]
    alpha = data["laws"]["purification"]["alpha"]
    mortal_max_rho = data["laws"]["ascension_threshold"]["mortal_max_stable_rho_q_per_cm3"]
    mortal_max_e = data["laws"]["ascension_threshold"]["mortal_max_single_core_energy_q"]
    spirit_max_rho = data["laws"]["ascension_threshold"]["spirit_max_stable_rho_q_per_cm3"]
    spirit_max_e = data["laws"]["ascension_threshold"]["spirit_max_single_core_energy_q"]

    realms = data["cultivation_realms"]
    stones = data["spirit_stones"]
    v_stone = stones["standard_volume_cm3"]
    lower_stone_energy = stones["tiers"][0]["rho_q_per_cm3"] * v_stone

    print("=== 1. 境界相变刻度校验与推导表 ===")
    header = f"{'境界':<8} {'相态':<16} {'储量 E (Q)':<22} {'等效下品灵石':<18} {'满储量TNT当量':<16} {'跨阶能量倍率'}"
    print(header)
    print("-" * len(header) * 1)

    prev_e_max = None
    prev_p_max = None
    prev_r_max = None
    prev_purity = None

    for r in realms:
        e_min = r["rho_min_q_per_cm3"] * r["volume_cm3"]
        e_max = r["rho_max_q_per_cm3"] * r["volume_cm3"]

        # 断言 1：相邻境界能量、功率、神识半径连续，纯度单调递增
        if prev_e_max is not None:
            assert math.isclose(e_min, prev_e_max, rel_tol=1e-9), (
                f"能量断层: {r['name']} e_min={e_min} != prev e_max={prev_e_max}"
            )
            assert math.isclose(r["burst_power_min_q_per_s"], prev_p_max, rel_tol=1e-9), (
                f"功率断层: {r['name']} p_min={r['burst_power_min_q_per_s']} != prev p_max={prev_p_max}"
            )
            assert math.isclose(r["sense_radius_min_m"], prev_r_max, rel_tol=1e-9), (
                f"神识半径断层: {r['name']} r_min={r['sense_radius_min_m']} != prev r_max={prev_r_max}"
            )
            assert r["typical_purity"] > prev_purity, f"纯度未单调递增: {r['name']}"

        ratio = e_max / e_min
        lss_min = e_min / lower_stone_energy
        lss_max = e_max / lower_stone_energy
        tnt_max_kg = e_max * tnt_kg_per_q

        if tnt_max_kg >= 1_000_000_000:
            tnt_str = f"{tnt_max_kg / 1_000_000_000:.2f} 百万吨"
        elif tnt_max_kg >= 1_000_000:
            tnt_str = f"{tnt_max_kg / 1_000_000:.2f} 千吨"
        elif tnt_max_kg >= 1000:
            tnt_str = f"{tnt_max_kg / 1000:.2f} 吨"
        else:
            tnt_str = f"{tnt_max_kg:.2f} kg"

        print(
            f"{r['name']:<8} {r['phase']:<26} "
            f"{e_min:>12.0f} ~ {e_max:<13.0f} "
            f"{lss_min:>10.1f} ~ {lss_max:<11.0f} "
            f"{tnt_str:<16} {ratio:.1f}x"
        )

        prev_e_max = e_max
        prev_p_max = r["burst_power_max_q_per_s"]
        prev_r_max = r["sense_radius_max_m"]
        prev_purity = r["typical_purity"]

    # 断言 2：人界最高境界(化神)与灵界最高境界(大乘)密度与总能量上限严格等于对应位面飞升阈值
    huashen = next(r for r in realms if r["id"] == "deity_transformation")
    assert math.isclose(huashen["rho_max_q_per_cm3"], mortal_max_rho, rel_tol=1e-9), (
        "化神期密度上限与人界飞升阈值不一致"
    )
    assert math.isclose(huashen["rho_max_q_per_cm3"] * huashen["volume_cm3"], mortal_max_e, rel_tol=1e-9), (
        "化神期总能量上限与人界单体核心上限不一致"
    )
    assert math.isclose(realms[-1]["rho_max_q_per_cm3"], spirit_max_rho, rel_tol=1e-9), (
        "大乘期密度上限与灵界飞升阈值不一致"
    )
    assert math.isclose(realms[-1]["rho_max_q_per_cm3"] * realms[-1]["volume_cm3"], spirit_max_e, rel_tol=1e-9), (
        "大乘期总能量上限与灵界单体核心上限不一致"
    )

    print("\n=== 2. 灵石品阶与热力学纯度溢价推导 ===")
    print(f"{'品阶':<8} {'单块灵能(Q)':<14} {'参考纯度':<10} {'能量比(对下品)':<16} {'纯度折算底价(下品)':<20} {'人界自然产出'}")
    base_tier = stones["tiers"][0]
    base_e = base_tier["rho_q_per_cm3"] * v_stone
    base_eta = base_tier["purity_ref"]

    for t in stones["tiers"]:
        e_stone = t["rho_q_per_cm3"] * v_stone
        # 断言 3：自然产出判定与人界/灵界稳定密度上限一致
        expected_natural = t["rho_q_per_cm3"] <= mortal_max_rho
        assert t["natural_in_mortal_realm"] == expected_natural, (
            f"灵石 {t['name']} 自然产出标志与人界密度上限矛盾"
        )
        assert t["rho_q_per_cm3"] <= spirit_max_rho, (
            f"灵石 {t['name']} 密度超出灵界空间稳定上限"
        )

        raw_ratio = e_stone / base_e
        y = purification_yield(base_eta, t["purity_ref"], alpha)
        # 若用下品灵石通过热力学提纯等价合成 1 块高阶灵石，所需下品灵石的理论下限
        thermo_floor = raw_ratio / y

        print(
            f"{t['name']:<8} {e_stone:<14.0f} {t['purity_ref']:<10.3f} "
            f"{raw_ratio:<16.0f} {thermo_floor:<20.1f} {'是' if t['natural_in_mortal_realm'] else '否（灵界通货）'}"
        )

    # 断言 4：提纯定律无套利性（路径无关）校验
    y_direct = purification_yield(0.50, 0.95, alpha)
    y_staged = (
        purification_yield(0.50, 0.70, alpha)
        * purification_yield(0.70, 0.85, alpha)
        * purification_yield(0.85, 0.95, alpha)
    )
    assert math.isclose(y_direct, y_staged, rel_tol=1e-12), "提纯公式违反无套利性！"

    # 3. 绝灵之地“炼精化气”回满耗时推演
    bio = data["laws"]["bio_conversion"]
    daily_bio_q = bio["daily_food_energy_q"] * bio["conversion_efficiency_ref"]
    assert daily_bio_q > 0, "炼精化气日产出必须大于 0"

    print(f"\n=== 3. 绝灵之地“炼精化气”兜底恢复推演（基准 {daily_bio_q:.1f} Q/天） ===")
    print(f"{'境界':<8} {'满储量 E (Q)':<14} {'绝灵之地纯靠饮食打坐回满耗时'}")
    for r in realms:
        e_max = r["rho_max_q_per_cm3"] * r["volume_cm3"]
        days = e_max / daily_bio_q
        if days >= 365:
            time_str = f"{days / 365.0:,.1f} 年"
        else:
            time_str = f"{days:.1f} 天"
        print(f"{r['name']:<8} {e_max:<14.0f} {time_str}")

    # 4. 天道渡劫能量与功德/业力清算推演
    trib = data["laws"]["tribulation"]
    c_eta = trib["impurity_multiplier_c_eta"]
    c_k = trib["karma_multiplier_c_k"]
    merit_floor = trib["merit_discount_floor"]
    k_map = trib["base_k_by_transition"]
    assert 0.5 <= merit_floor < 1.0, "功德天劫减免下限不合理（不可归零）"

    print("\n=== 4. 相变天劫能量推演（功德 K=-1 vs 清白 K=0 vs 业力 K=1） ===")
    print(f"{'破境节点':<12} {'基础系数':<10} {'功德下限(Q)':<15} {'清白渡劫(Q)':<15} {'业力K=1(Q)':<15} {'清白TNT当量'}")
    transitions = [
        ("结丹（筑基→金丹）", "golden_core", realms[1]),
        ("结婴（金丹→元婴）", "nascent_soul", realms[2]),
        ("化神（元婴→化神）", "deity_transformation", realms[3]),
        ("飞升（化神→灵界）", "mortal_ascension", realms[4]),
        ("合体（炼虚→合体）", "body_integration", realms[5]),
        ("大乘（合体→大乘）", "mahayana", realms[6]),
        ("飞升（大乘→流出）", "spirit_ascension", realms[7]),
    ]
    for label, key, prev_realm in transitions:
        e_body = prev_realm["rho_max_q_per_cm3"] * prev_realm["volume_cm3"]
        eta_body = prev_realm["typical_purity"]
        k_base = k_map[key]
        base_with_imp = k_base * e_body * (1.0 + c_eta * (1.0 - eta_body))
        e_merit = base_with_imp * max(merit_floor, 1.0 + c_k * (-1.0))
        e_clean = base_with_imp * max(merit_floor, 1.0 + c_k * 0.0)
        e_karma = base_with_imp * max(merit_floor, 1.0 + c_k * 1.0)
        tnt_kg = e_clean * tnt_kg_per_q
        tnt_str = f"{tnt_kg / 1000:.2f} 吨" if tnt_kg >= 1000 else f"{tnt_kg:.2f} kg"
        print(f"{label:<12} {k_base:<10.2f} {e_merit:<15.0f} {e_clean:<15.0f} {e_karma:<15.0f} {tnt_str}")

    # 断言 5：气运、换能、不可克隆、天劫活性对象与绑定原语硬约束校验
    luck = data["laws"]["luck"]
    assert 0.0 < luck["max_probability_shift"] <= 0.15, "气运概率偏置超出写实克制上限 (0.15)"
    assert luck["zero_sum_conserved"] is True, "气运必须满足全域零和守恒"

    trans = data["laws"]["transduction"]
    assert 0.0 < trans["eta_work_min"] < trans["eta_work_max"] < 1.0, (
        "换能效率必须严格满足 0 < min < max < 1（遵守定律二耗散律）"
    )

    assert data["laws"]["spirit_sense"]["no_lossless_cloning"] is True, "必须启用活性意识不可无损克隆律"
    assert data["laws"]["tribulation"]["requires_active_negentropic_agent"] is True, (
        "天劫必须仅观测活性逆熵奇点，避免死物灵石招劫"
    )
    bind = data["laws"]["binding"]
    assert 0.0 < bind["stranger_rejection_mu"] < bind["owner_signature_mu"] <= 1.0, (
        "认主签名阻抗匹配极值不合法"
    )

    # 断言 0：定律零（现实基础物理继承与局域光速上限）校验
    bp = data["laws"]["baseline_physics"]
    assert bp["inherits_classical_and_relativistic_physics"] is True, "必须默认继承现实基础物理学"
    assert math.isclose(bp["speed_of_light_m_per_s"], 299792458.0, rel_tol=1e-9), "光速上限 c 不准确"
    assert bp["local_signal_and_matter_speed_le_c"] is True, "局域传播速度必须受光速 c 约束"
    assert bp["fundamental_constant_rewriting_allowed"] is False, "严禁改写基础物理常数"

    # 断言 6：空间域与位面拓扑（四参数空间泡模型）及跨位面时间同步校验
    topo = data["laws"]["spatial_topology"]
    assert topo["inter_plane_time_ratio_min"] <= topo["baseline_inter_plane_time_sync"] <= topo["inter_plane_time_ratio_max"], (
        "主位面基准时间流速比超出允许区间"
    )
    assert math.isclose(topo["baseline_inter_plane_time_sync"], 1.0, rel_tol=1e-9), (
        "主位面基准时间流速必须默认为 1:1，防止跨界功率套利"
    )
    assert data["laws"]["vein_tide"]["time_varying_flux_enabled"] is True, "必须开启时变灵脉通量接口"

    domains = {d["id"]: d for d in data["spatial_domains"]}
    assert math.isclose(domains["mortal_realm"]["rigidity_q_per_cm3"], mortal_max_rho, rel_tol=1e-9), (
        "人界空间刚度与飞升阈值不一致"
    )
    assert math.isclose(domains["spirit_realm"]["rigidity_q_per_cm3"], spirit_max_rho, rel_tol=1e-9), (
        "灵界空间刚度与飞升阈值不一致"
    )
    assert domains["parallel_demonic_realm"]["rigidity_q_per_cm3"] <= spirit_max_rho, (
        "平行魔界空间刚度超出灵界同级上限"
    )

    print("\n=== 5. 空间域与位面拓扑（四参数空间泡）校验 ===")
    print(f"{'空间域':<22} {'本源模式':<20} {'空间刚度(Q/cm³)':<18} {'参考纯度':<10} {'可安全容纳上限'}")
    for d in data["spatial_domains"]:
        rig = d["rigidity_q_per_cm3"]
        assert topo["inter_plane_time_ratio_min"] <= d["baseline_time_rate_ratio"] <= topo["inter_plane_time_ratio_max"], (
            f"空间域 {d['name']} 基准时间流速比越界"
        )
        if d["source_mode"] == "parasitic_closed":
            max_safe = "严禁活物（静态死物≤上品灵石）"
        else:
            # 沿境界阶梯连续推进，首个 rho_max 超出刚度的境界即触发排斥/撑爆
            max_safe = "无"
            for r in realms:
                if r["rho_max_q_per_cm3"] <= rig:
                    max_safe = r["name"]
                else:
                    break
        print(f"{d['name']:<20} {d['source_mode']:<20} {rig:<18,.0f} {d['bg_purity_ref']:<10.2f} {max_safe}")

    print("\n[PASS] 第 0 层 v1.4 所有现实物理继承、连续性、阈值边界、热力学无套利、信息不可克隆、稳态控制与位面拓扑断言全部通过。")


if __name__ == "__main__":
    verify_and_report(load_physics())
