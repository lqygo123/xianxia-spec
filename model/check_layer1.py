#!/usr/bin/env python3
"""
第 1 层物性常数与耦合关系验算脚本（v1.1 极简本质版）。
联立读取 data/physics.yaml 与 data/elements_races.yaml，验证跨层物理自洽性并输出推演表。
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

    alpha_min = phys["laws"]["purification"]["alpha"]
    beta = phys["laws"]["phase_barrier"]["impurity_penalty_beta"]
    c_eta = phys["laws"]["tribulation"]["impurity_multiplier_c_eta"]
    mortal_max_rho = phys["laws"]["ascension_threshold"]["mortal_max_stable_rho_q_per_cm3"]
    spirit_max_rho = phys["laws"]["ascension_threshold"]["spirit_max_stable_rho_q_per_cm3"]
    lss_energy = (
        phys["spirit_stones"]["tiers"][0]["rho_q_per_cm3"]
        * phys["spirit_stones"]["standard_volume_cm3"]
    )

    # 1. 灵能耦合通道与转化矩阵校验（无网游数值倍率面板）
    print("=== 1. 灵能物理耦合通道与跨通道转化效率校验 ===")
    five_ids = set(l1["five_elements"].keys())
    ecm = l1["element_conversion_matrix"]
    assert 0.0 < ecm["reverse_over"] < ecm["overcoming"] < ecm["reverse_gen"] < ecm["generating"] < ecm["same"] == 1.0, (
        "五行转化效率层级顺序不合法"
    )
    assert set(ecm["generating_cycle"]) == five_ids and set(ecm["overcoming_cycle"]) == five_ids, (
        "相生/相克环必须覆盖全部五类物理通道"
    )
    assert ecm["loss_sink"] == "thermal_heat_and_degraded_impure_qi", (
        "跨通道转化损耗必须有明确的热力学守恒去向"
    )
    for eid, e in l1["five_elements"].items():
        print(f"  [基础通道] {e['name']:<2} -> {e['physical_channel']}")

    for vid, v in l1["variant_elements"].items():
        assert set(v["parents"]).issubset(five_ids) and len(v["parents"]) >= 2, (
            f"极化通道 {v['name']} 必须由至少两个基础通道耦合构成"
        )
        assert v["requires_extreme_environment"] is True, f"高能极化通道 {v['name']} 必须受极端环境维持约束"
        print(
            f"  [多通道极化] {v['name']:<3} ({'+'.join(v['parents']):<11}) | {v['physical_channel']}"
        )

    # 2. 无相本源态与异种高熵灵气校验
    print("\n=== 2. 无相本源态热力学成本与异种灵气校验（环境基准纯度 0.55） ===")
    env_eta = 0.55
    normal_eta = phys["cultivation_realms"][1]["typical_purity"]  # 筑基基准 0.78
    origin_min = l1["origin_dao"]["min_purity"]
    origin_tgt = l1["origin_dao"]["target_purity"]

    y_normal = purification_yield(env_eta, normal_eta, alpha_min)
    y_origin_min = purification_yield(env_eta, origin_min, alpha_min)
    y_origin_tgt = purification_yield(env_eta, origin_tgt, alpha_min)

    print(f"  常规筑基提纯至 {normal_eta:.2f}: 产率 {y_normal*100:.1f}%（基准消耗 1.00x）")
    print(f"  无相本源提纯至 {origin_min:.2f}: 产率 {y_origin_min*100:.1f}%（低阶强修消耗 {y_normal/y_origin_min:.2f}x）")
    print(f"  极境本源提纯至 {origin_tgt:.2f}: 产率 {y_origin_tgt*100:.1f}%（低阶强修消耗 {y_normal/y_origin_tgt:.2f}x）")

    lower_stone_eta = phys["spirit_stones"]["tiers"][0]["purity_ref"]
    assert math.isclose(l1["exotic_qi"]["orthodox"]["baseline_purity"], lower_stone_eta, rel_tol=1e-9), (
        "正统灵气基准纯度必须锚定第 0 层下品灵石基准纯度"
    )
    for key, eq in l1["exotic_qi"].items():
        assert "karma_per_1000q" not in eq, "严禁按绝对能量线性叠加业力 K（会算爆高阶天劫）"
        trib_mult = 1.0 + c_eta * (1.0 - eq["baseline_purity"])
        print(
            f"  [{eq['name']:<6}] 基准纯度={eq['baseline_purity']:.2f} | 天劫杂质倍率={trib_mult:.2f}x "
            f"| 主要冲击={eq['primary_wear_target']:<18} | 因果模式={eq['karma_coupling_mode']}"
        )

    # 3. 硬件承载：非生物灵材（一至八阶与八境一一锚定）与生物频谱天线（灵根）
    print("\n=== 3. 非生物灵材局部击穿极限校验（一至八阶一一锚定八境，10 cm² 参考注入截面） ===")
    mp = l1["material_physics"]
    assert mp["local_breakdown_prevents_volume_bypass"] is True, "必须启用局部击穿铁律防止堆体积越阶"
    assert mp["genesis_requires_high_rho_and_annealing_time"] is True, "灵材孕育必须遵守高密度+退火时间约束"
    ref_area = mp["reference_injection_area_cm2"]
    realm_by_id = {r["id"]: r for r in phys["cultivation_realms"]}
    assert len(l1["spirit_materials"]) == len(phys["cultivation_realms"]), "灵材观测阶位必须与八大境界一一对应"

    prev_m_rho = 0.0
    prev_m_j = 0.0
    prev_m_mu = 0.0
    for mat in l1["spirit_materials"]:
        rho_m = mat["rho_max_q_per_cm3"]
        j_m = mat["j_max_q_per_s_per_cm2"]
        mu_m = mat["typical_mu"]
        matched_realm = realm_by_id[mat["matched_realm_id"]]
        assert rho_m > prev_m_rho and j_m > prev_m_j and mu_m > prev_m_mu, (
            f"灵材承载刻度未严格单调递增: {mat['name']}"
        )
        assert math.isclose(j_m * ref_area, matched_realm["burst_power_max_q_per_s"], rel_tol=1e-9), (
            f"灵材 {mat['tier_label']} 10cm² 接口功率与 {matched_realm['name']} 爆发上限未对齐"
        )
        assert rho_m >= matched_realm["rho_max_q_per_cm3"], (
            f"灵材 {mat['tier_label']} 击穿密度低于对应境界 {matched_realm['name']} 满储密度"
        )
        if mat["realm_tier"] == "mortal":
            assert rho_m <= mortal_max_rho, f"人界灵材 {mat['name']} 密度承载超出人界刚度上限"
        else:
            assert rho_m <= spirit_max_rho, f"灵界灵材 {mat['name']} 密度承载超出灵界刚度上限"
        prev_m_rho, prev_m_j, prev_m_mu = rho_m, j_m, mu_m
        print(
            f"  {mat['tier_label']:<10} | {mat['name']:<20} | rho_max={rho_m:>11,.0f} Q/cm³ "
            f"| J_max={j_m:>13,.1f} Q/(s·cm²) | 10cm²口={j_m*ref_area:>14,.0f} Q/s | mu={mu_m:.2f}"
        )

    print("\n=== 4. 生物频谱天线（截断二项分布推导）与未提纯筑基势垒推演 ===")
    srm = l1["spirit_root_model"]
    assert len(srm["hardware_dimensions"]) == 5, "生物硬件向量必须完整覆盖 5 个正交维度"
    p_coup = srm["channel_coupling_prob_p"]
    norm = 1.0 - ((1.0 - p_coup) ** 5)

    roots = l1["spirit_roots"]
    shares = []
    base_body_purity = phys["cultivation_realms"][0]["typical_purity"]
    single_barrier = 1.0 + beta * (1.0 - base_body_purity)
    for r in roots:
        k = r["count"]
        share = math.comb(5, k) * (p_coup ** k) * ((1.0 - p_coup) ** (5 - k)) / norm
        shares.append(share)
        eff_purity = max(0.1, base_body_purity - r["intake_extra_impurity"])
        barrier_mult = (1.0 + beta * (1.0 - eff_purity)) / single_barrier
        print(
            f"  {r['name']:<14} | 二项推导占比={share*100:>5.2f}% "
            f"| 增益={r['gain']:.2f} | 进料纯度={eff_purity:.2f} | 未洗净势垒倍率={barrier_mult:.2f}x"
        )
    assert math.isclose(sum(shares), 1.0, rel_tol=1e-9), f"灵根二项分布占比之和不为 1: {sum(shares)}"

    # 4. 吸收阻抗匹配（由 kappa 与 Sig 联合导出）与功法连续优化前沿参考锚点
    print("\n=== 5. 吸收阻抗公式推导与功法工程参考锚点校验（以 100 Q 原始投入计） ===")
    eta_min = phys["laws"]["transduction"]["eta_work_min"]
    eta_max = phys["laws"]["transduction"]["eta_work_max"]
    stranger_mu = phys["laws"]["binding"]["stranger_rejection_mu"]
    im_cfg = l1["impedance_model"]
    base_mu = im_cfg["base_interface_mu"]

    impedance_cases = [
        ("同通道灵源/深度双修", ecm["same"], 1.0),
        ("无属性灵石/顺向相生", im_cfg["neutral_source_kappa"], 1.0),
        ("跨相克通道强行吸纳", ecm["overcoming"], 1.0),
        ("直接吞服未配平同系妖丹", ecm["same"], im_cfg["raw_bio_imprint_sig_mu"]),
        ("强行抽吸带签名死敌灵力", ecm["same"], stranger_mu),
    ]
    for label, k_ch, s_mu in impedance_cases:
        mu = base_mu * k_ch * s_mu
        assert 0.0 < mu <= 1.0, f"导出阻抗匹配系数越界: {label} mu={mu}"
        print(
            f"  [吸纳] {label:<16} | mu={mu:.2f} ({base_mu:.2f}×{k_ch:.2f}×{s_mu:.2f}) "
            f"| 有效入体={100*mu:>5.1f} Q | 失配噪声={100*(1-mu):>5.1f} Q"
        )

    prev_eta_w = 0.0
    prev_alpha_mod = 999.0
    for art in l1["art_and_spell_tiers"]:
        ew = art["eta_work"]
        amod = art["alpha_modifier"]
        assert eta_min <= ew <= eta_max, f"功法换能效率超出第0层边界 [{eta_min}, {eta_max}]: {art['name']}"
        assert amod >= 1.0, f"功法 {art['name']} 的 alpha_modifier={amod} < 1.0，违背第0层定律二热力学底线！"
        assert ew > prev_eta_w and amod < prev_alpha_mod, f"功法优化梯度未单调演进: {art['name']}"
        prev_eta_w, prev_alpha_mod = ew, amod
        print(
            f"  [算法] {art['name']:<14} | 做功={100*ew:>5.1f} Q | 废热={100*(1-ew):>5.1f} Q "
            f"| 实际提纯指数={alpha_min*amod:.3f} ({amod:.2f}x) | 算力需求={art['sense_cost_mult']:.1f}x"
        )

    # 5. 时空操作成本与红线校验
    print("\n=== 6. 时空操作成本账单与物理红线校验 ===")
    sw = l1["spacetime_costs"]["spatial_warp"]
    td = l1["spacetime_costs"]["temporal_dilation"]
    assert sw["includes_nested_pocket_mass"] is True, "折跃必须计入储物袋嵌套质量，堵死跨洲套娃货运漏洞"
    assert sw["disallows_solid_or_shield_telefrag"] is True, "折跃严禁穿入固体或高密度护体灵罩"
    assert td["time_reversal_allowed"] is False, "严禁允许时间倒流！"
    assert td["absolute_time_freeze_reachable"] is False, "绝对时间静止功耗必须发散不可达！"
    assert math.isclose(
        td["inter_plane_baseline_time_ratio"],
        phys["laws"]["spatial_topology"]["baseline_inter_plane_time_sync"],
        rel_tol=1e-9,
    ), "第 1 层跨位面时间流速比与第 0 层拓扑定义不一致！"

    for dist_km in [100, 1000, 10000]:
        e_array = sw["k_space_q_per_kg_km_exp"] * 70.0 * (dist_km ** sw["distance_exponent"])
        e_free = e_array * sw["free_teleport_multiplier"]
        print(
            f"  跨距 {dist_km:>5} km (单人70kg) | 固定传送阵: {e_array:>10,.0f} Q ({e_array/lss_energy:>7,.1f} 下品灵石) "
            f"| 徒手瞬移: {e_free:>11,.0f} Q"
        )

    def time_dilation_power(tau: float, vol_m3: float) -> float:
        factor = max(tau, 1.0 / tau) - 1.0
        return td["k_time_q_per_day_per_m3"] * (factor ** 2) * vol_m3

    # 断言时间加速与减速严格倒数对称，且极限减速功耗暴涨（堵死 50 灵石时间静止棺材 Bug）
    for tau in [2.0, 5.0, 10.0]:
        p_fast = time_dilation_power(tau, 10.0)
        p_slow = time_dilation_power(1.0 / tau, 10.0)
        assert math.isclose(p_fast, p_slow, rel_tol=1e-9), f"时间加速/减速功耗不对称: tau={tau}"
        print(
            f"  时间流速阵 (10 m³, {tau:>4.1f}x / {1/tau:<4.2f}x 对称) | 日耗灵能: {p_fast:>10,.0f} Q/天 ({p_fast/lss_energy:>6,.1f} 下品灵石/天)"
        )
    assert time_dilation_power(0.01, 10.0) > time_dilation_power(10.0, 10.0) * 100.0, (
        "100x 时间减速功耗必须远高于 10x 加速！"
    )

    # 6. 端到端 100 Q 原料（纯度 0.60）双池记账守恒验算
    print("\n=== 7. 端到端双池记账守恒校验（100 Q 原料 @ 纯度 0.60 -> 吸纳 -> 提纯 -> 施法） ===")
    e_raw_tot = 100.0
    eta0 = 0.60
    e_v0 = e_raw_tot * eta0          # 60.0 Q 有效净灵能
    e_imp0 = e_raw_tot * (1.0 - eta0) # 40.0 Q 伴生杂气
    mu_case = base_mu * im_cfg["neutral_source_kappa"] * 1.0  # ~0.782
    e_v1 = e_v0 * mu_case
    e_noise1 = e_v0 * (1.0 - mu_case)
    heat_intake = 0.5 * e_noise1     # 一半化为经脉废热离开灵能账
    imp_added = 0.5 * e_noise1       # 一半退化为额外杂气
    e_imp1 = e_imp0 + imp_added
    eta1 = e_v1 / (e_v1 + e_imp1)

    eta2 = 0.85
    y_pur = purification_yield(eta1, eta2, alpha_min)
    e_v2 = e_v1 * y_pur
    e_imp2 = e_v2 * (1.0 - eta2) / eta2
    pur_out_total = (e_v1 - e_v2) + (e_imp1 - e_imp2)  # 提纯废热 + 外排浊气

    eta_w_std = next(a["eta_work"] for a in l1["art_and_spell_tiers"] if a["id"] == "standard")
    e_work = e_v2 * eta_w_std
    cast_loss = e_v2 * (1.0 - eta_w_std) + e_imp2      # 施法废热 + 散逸杂气

    total_accounted = heat_intake + pur_out_total + e_work + cast_loss
    assert math.isclose(total_accounted, e_raw_tot, rel_tol=1e-12), (
        f"端到端能量账不平: {total_accounted} != {e_raw_tot}"
    )
    print(
        f"  原始 100.0 Q (净 60.0 + 杂 40.0) -> 吸纳后净 {e_v1:.1f} Q (纯度 {eta1:.2f}, 废热 {heat_intake:.1f} Q) "
        f"-> 提纯至 0.85 得净 {e_v2:.1f} Q (排出 {pur_out_total:.1f} Q) "
        f"-> 常规施法做功 {e_work:.1f} Q (耗散 {cast_loss:.1f} Q) | 合计={total_accounted:.1f} Q"
    )

    print("\n[PASS] 第 1 层 v1.2 极简本质版所有物理通道、损耗守恒、热力学底线、灵材承载、生物硬件、时空红线与双池记账断言全部通过。")


if __name__ == "__main__":
    verify_and_report()
