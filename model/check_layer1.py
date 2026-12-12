#!/usr/bin/env python3
"""
第 1 层物性常数与耦合关系验算脚本（v1.2 极简本质版）。
联立读取 data/physics.yaml 与 data/elements_races.yaml，验证跨层物理自洽性并输出推演表。
"""

import math
from pathlib import Path
import yaml

if __package__:
    from .physics import purification_yield
else:
    from physics import purification_yield

if not __debug__:
    raise RuntimeError("校验依赖 assert，请关闭 Python 优化模式")


ROOT = Path(__file__).resolve().parent.parent


def load_yaml(rel_path: str) -> dict:
    with open(ROOT / rel_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def verify_and_report() -> None:
    phys = load_yaml("data/physics.yaml")
    l1 = load_yaml("data/elements_races.yaml")

    alpha_eng_min = phys["laws"]["purification"]["typical_engineering_alpha_min"]
    alpha_eng_max = phys["laws"]["purification"]["typical_engineering_alpha_max"]
    beta = phys["laws"]["phase_barrier"]["reference_beta"]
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
    assert 0.0 < ecm["reverse_over"] < ecm["overcoming"] < (ecm["generating"] ** 2) < ecm["generating"] < ecm["same"] == 1.0, (
        "五行转化效率违反硬不等式链 (0 < 逆克 < 相克 < 相生^2 < 相生 < 1)"
    )
    assert ecm["overcoming"] < ecm["reverse_gen"] < ecm["generating"], "逆向反哺效率层级不合法"
    assert five_ids == set(phys["units"]["primitives_schema"]["valid_spectrum_components"]) - {"origin"}
    gen, over = ecm["generating_cycle"], ecm["overcoming_cycle"]
    assert len(gen) == len(over) == len(five_ids) == 5 and set(gen) == set(over) == five_ids
    # 顺向相克恰为两步相生，反向边随之唯一确定。
    assert dict(zip(over, over[1:] + over[:1])) == dict(zip(gen, gen[2:] + gen[:2]))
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
    k_debias = l1["origin_dao"]["debias_conversion_kappa"]
    assert 0.0 < k_debias < 1.0, "五行转无相去偏置调制效率必须严格满足 0 < kappa_debias < 1"

    y_normal = purification_yield(env_eta, normal_eta, alpha_eng_min)
    y_origin_min = purification_yield(env_eta, origin_min, alpha_eng_min)
    y_origin_tgt = purification_yield(env_eta, origin_tgt, alpha_eng_min)
    assert 0 < y_origin_tgt <= y_origin_min < y_normal < 1

    print(f"  常规筑基提纯至 {normal_eta:.2f}: 产率 {y_normal*100:.1f}%（基准消耗 1.00x）")
    print(f"  无相本源提纯至 {origin_min:.2f}: 提纯产率 {y_origin_min*100:.1f}%（含去偏置 kappa={k_debias:.2f} 总消耗 {y_normal/(y_origin_min*k_debias):.2f}x）")
    print(f"  极境本源提纯至 {origin_tgt:.2f}: 提纯产率 {y_origin_tgt*100:.1f}%（含去偏置 kappa={k_debias:.2f} 总消耗 {y_normal/(y_origin_tgt*k_debias):.2f}x）")

    lower_stone_eta = phys["spirit_stones"]["tiers"][0]["purity_ref"]
    assert math.isclose(l1["exotic_qi"]["orthodox"]["baseline_purity"], lower_stone_eta, rel_tol=1e-9), (
        "正统灵气基准纯度必须锚定第 0 层下品灵石基准纯度"
    )
    for key, eq in l1["exotic_qi"].items():
        assert 0 < eq["baseline_purity"] < 1
        assert "karma_per_1000q" not in eq, "严禁按绝对能量线性叠加业力 K（会算爆高阶天劫）"
        trib_mult_raw = 1.0 + c_eta * (1.0 - eq["baseline_purity"])
        print(
            f"  [{eq['name']:<6}] 原料基准纯度={eq['baseline_purity']:.2f} | 未提纯直渡极端倍率={trib_mult_raw:.2f}x "
            f"| 主要冲击={eq['primary_wear_target']:<18} | 因果模式={eq['karma_coupling_mode']}"
        )

    # 3. 硬件承载：非生物灵材（零手填魔数：全部由第 0 层能级枚举 1..8 自动推导）
    mp = l1["material_physics"]
    assert mp["local_breakdown_prevents_volume_bypass"] is True, "必须启用局部击穿铁律防止堆体积越阶"
    assert mp["genesis_requires_high_rho_and_annealing_time"] is True, "灵材孕育必须遵守高密度+退火时间约束"
    assert mp["nucleation_uses_internal_enriched_rho"] is True, (
        "灵材成核截断必须判定晶核内部富集密度 rho_core（而非空气背景 rho_env）"
    )
    tau_d = phys["realm_scaling"]["burst_discharge_time_s"]
    k_imp = mp["mu_defect_coeff_k"]
    realm_by_id = {r["id"]: r for r in phys["cultivation_realms"]}
    assert len(l1["spirit_materials"]) == len(phys["cultivation_realms"]), "灵材观测阶位必须与八大能级一一对应"

    print(f"\n=== 3. 非生物灵材能级推导校验（零手填魔数：由第 0 层能级 1..8 + tau_d={tau_d:.0f}s 自动导出） ===")
    prev_m_rho = 0.0
    prev_m_p = 0.0
    prev_m_mu = 0.0
    for mat in l1["spirit_materials"]:
        matched_realm = realm_by_id[mat["matched_realm_id"]]
        e_max = matched_realm["rho_max_q_per_cm3"] * matched_realm["volume_cm3"]
        rho_m = matched_realm["focus_rho_max_q_per_cm3"]
        p_m = e_max / tau_d
        mu_m = 1.0 - k_imp * math.sqrt(1.0 - matched_realm["typical_purity"])
        assert rho_m > prev_m_rho and p_m > prev_m_p and prev_m_mu < mu_m < 1.0, (
            f"灵材导出刻度未严格单调递增: {mat['name']}"
        )
        assert rho_m >= matched_realm["rho_max_q_per_cm3"], (
            f"灵材 {mat['tier_label']} 击穿密度低于对应能级 {matched_realm['name']} 满储密度"
        )
        if mat["realm_tier"] == "mortal":
            assert rho_m <= mortal_max_rho, f"人界灵材 {mat['name']} 密度承载超出人界刚度上限"
        else:
            assert rho_m <= spirit_max_rho, f"灵界灵材 {mat['name']} 密度承载超出灵界刚度上限"
        prev_m_rho, prev_m_p, prev_m_mu = rho_m, p_m, mu_m
        print(
            f"  能级 {matched_realm['level']} | {mat['tier_label']:<10} | {mat['name']:<20} "
            f"| rho_max={rho_m:>11,.0f} Q/cm³ | P_max={p_m:>14,.1f} Q/s | mu={mu_m:.2f}"
        )

    print("\n=== 4. 生物频谱天线（截断二项分布推导）与未提纯筑基势垒推演 ===")
    srm = l1["spirit_root_model"]
    assert len(srm["hardware_dimensions"]) == 5, "生物硬件向量必须完整覆盖 5 个正交维度"
    p_coup = srm["channel_coupling_prob_p"]
    assert 0 < p_coup < 1
    assert {"human", "yao", "spirit"} <= set(l1["races"])
    for race in l1["races"].values():
        assert 0 < race["maturity_years"] < race["base_lifespan_years"]
        for key in ("fertility_index", "body_capacity_mult", "sense_comprehension_mult", "innate_qi_affinity"):
            assert 0 < race[key] < math.inf, (race["name"], key)
    inheritance = l1["bloodline_inheritance"]
    assert set(inheritance["heritable_traits"]).isdisjoint(inheritance["non_heritable_traits"])
    assert 0 < inheritance["crossbreed_dilution_per_generation"] < 1
    assert inheritance["awakening_requires_rho_or_catalyst"] is True
    norm = 1.0 - ((1.0 - p_coup) ** 5)

    roots = l1["spirit_roots"]
    assert sorted(r["count"] for r in roots) == list(range(1, 6))
    shares = []
    base_body_purity = phys["cultivation_realms"][0]["typical_purity"]
    single_barrier = 1.0 + beta * (1.0 - base_body_purity)
    for r in roots:
        k = r["count"]
        share = math.comb(5, k) * (p_coup ** k) * ((1.0 - p_coup) ** (5 - k)) / norm
        shares.append(share)
        # 仅对比同一基准进料的势垒，尚未指定混叠损耗的分流机制。
        assert 0 < r["gain"] < math.inf and 0 <= r["intake_extra_impurity"] < base_body_purity
        eff_purity = base_body_purity - r["intake_extra_impurity"]
        barrier_mult = (1.0 + beta * (1.0 - eff_purity)) / single_barrier
        print(
            f"  {r['name']:<14} | 二项推导占比={share*100:>5.2f}% "
            f"| 增益={r['gain']:.2f} | 进料纯度={eff_purity:.2f} | 未洗净势垒倍率={barrier_mult:.2f}x"
        )
    assert math.isclose(sum(shares), 1.0, rel_tol=1e-9), f"灵根二项分布占比之和不为 1: {sum(shares)}"

    # 4. 吸收阻抗匹配（由 kappa 与 Sig 联合导出）与功法连续优化前沿参考锚点
    print("\n=== 5. 吸收阻抗公式推导与功法工程参考锚点校验（以 100 Q 原始投入计） ===")
    eta_min = phys["laws"]["transduction"]["typical_engineering_eta_min"]
    eta_max = phys["laws"]["transduction"]["typical_engineering_eta_max"]
    im_cfg = l1["impedance_model"]
    base_mu = im_cfg["base_interface_mu"]
    assert 0 < base_mu <= 1 and 0 < im_cfg["neutral_source_kappa"] <= 1
    owner_mu = im_cfg["owner_signature_mu"]
    stranger_mu = im_cfg["stranger_rejection_sig_mu"]
    assert 0.0 < stranger_mu < im_cfg["raw_bio_imprint_sig_mu"] < owner_mu <= 1.0, (
        "第 1 层签名相位耦合系数必须满足第 0 层非对称公理 (0 < stranger < bio < owner <= 1)"
    )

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
    prev_alpha_eff = math.inf
    prev_cost = 0
    for art in l1["art_and_spell_tiers"]:
        ew = art["eta_work"]
        aeff = art["alpha_eff"]
        assert 0.0 < ew < 1.0, f"功法换能效率违背第0层定律四公理 (0 < eta < 1): {art['name']}"
        assert aeff > 0.0, f"功法提纯指数违背第0层定律二公理 (alpha > 0): {art['name']}"
        assert eta_min <= ew <= eta_max, f"功法参考锚点换能效率超出常规工程参考区间 [{eta_min}, {eta_max}]: {art['name']}"
        assert alpha_eng_min <= aeff <= alpha_eng_max, (
            f"功法参考锚点提纯指数超出常规工程参考区间 [{alpha_eng_min}, {alpha_eng_max}]: {art['name']}"
        )
        assert ew > prev_eta_w and aeff < prev_alpha_eff, f"功法优化梯度未单调演进: {art['name']}"
        prev_eta_w, prev_alpha_eff = ew, aeff
        assert prev_cost < art["sense_cost_mult"] < math.inf
        prev_cost = art["sense_cost_mult"]
        print(
            f"  [算法] {art['name']:<14} | 做功={100*ew:>5.1f} Q | 耗散={100*(1-ew):>5.1f} Q "
            f"| 实际提纯指数={aeff:.2f} | 算力需求={art['sense_cost_mult']:.1f}x"
        )

    # 5. 时空操作成本与红线校验
    print("\n=== 6. 时空操作成本账单与物理红线校验 ===")
    sw = l1["spacetime_costs"]["spatial_warp"]
    td = l1["spacetime_costs"]["temporal_dilation"]
    assert sw["includes_nested_pocket_mass"] is True, "折跃必须计入储物袋嵌套质量，堵死跨洲套娃货运漏洞"
    assert sw["disallows_solid_or_shield_telefrag"] is True, "折跃严禁穿入固体或高密度护体灵罩"
    assert sw["uses_vector_velocity_diff"] is True, "折跃动能调制必须使用速度矢量差，覆盖跨经度自转反向"
    assert td["time_reversal_allowed"] is False, "严禁允许时间倒流！"
    assert td["absolute_time_freeze_reachable"] is False, "绝对时间静止功耗必须发散不可达！"
    assert td["closed_boundary_no_power_amplification"] is True, "时间阵须全封闭，严禁作为向外白嫖功率的放大器"
    assert math.isclose(
        td["inter_plane_baseline_time_ratio"],
        phys["laws"]["spatial_topology"]["baseline_inter_plane_time_sync"],
        rel_tol=1e-9,
    ), "第 1 层跨位面时间流速比与第 0 层拓扑定义不一致！"

    e0_warp = sw["e0_startup_q_per_kg"]
    k_warp = sw["k_space_q_per_kg_km_exp"]
    gamma_warp = sw["distance_exponent"]
    assert sw["free_teleport_multiplier"] > 1 and sw["min_free_teleport_rho_q_per_cm3"] > 0
    assert td["k_time_q_per_day_per_m3"] > 0
    assert e0_warp > 0.0 and k_warp > 0.0 and gamma_warp > 1.0, (
        "折跃必须具备正的起跳激活能 e0 与超线性距离项，以封死无限分段套利并导出最优中继步长"
    )
    d_opt = (e0_warp / ((gamma_warp - 1.0) * k_warp)) ** (1.0 / gamma_warp)
    min_q_per_kg_km = (e0_warp + k_warp * (d_opt ** gamma_warp)) / d_opt

    def warp_energy(mass_kg: float, dist_km: float, hops: int = 1) -> float:
        seg = dist_km / hops
        return hops * mass_kg * (e0_warp + k_warp * (seg ** gamma_warp))

    # 最佳跳数随标定改变。比较最优步长两侧的单位里程成本。
    for d in (d_opt / 2, d_opt * 2):
        assert warp_energy(1, d) / d > min_q_per_kg_km
    e_1000_1hop, e_1000_2hops, e_1000_10hops = (warp_energy(70, 1000, h) for h in (1, 2, 10))
    for energy in (e_1000_1hop, e_1000_2hops, e_1000_10hops):
        assert energy >= 70 * 1000 * min_q_per_kg_km - 1e-6
    print(f"  [最优中继推导] d* = {d_opt:.1f} km | 单位里程能耗底线 = {min_q_per_kg_km:.2f} Q/(kg·km)")

    for dist_km in [100, 1000, 10000]:
        e_array = warp_energy(70.0, dist_km, hops=1)
        e_free = e_array * sw["free_teleport_multiplier"]
        print(
            f"  跨距 {dist_km:>5} km (单人70kg直达) | 固定传送阵: {e_array:>10,.0f} Q ({e_array/lss_energy:>7,.1f} 下品灵石) "
            f"| 徒手瞬移: {e_free:>11,.0f} Q"
        )
    print(
        f"  [防短跳校验 1000km] 直达={e_1000_1hop:,.0f} Q | 2跳中继={e_1000_2hops:,.0f} Q | 10跳短碎={e_1000_10hops:,.0f} Q"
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

    # 6. 端到端 100 Q 原料（纯度 0.60）双池记账守恒验算（对任意废热/杂气分流比 f_heat 均严格守恒）
    print("\n=== 7. 端到端双池记账守恒校验（100 Q 原料 @ 纯度 0.60 -> 吸纳 -> 提纯 -> 施法） ===")
    e_raw_tot = 100.0
    eta0 = 0.60
    e_v0 = e_raw_tot * eta0          # 60.0 Q 有效净灵能
    e_imp0 = e_raw_tot * (1.0 - eta0) # 40.0 Q 伴生杂气
    mu_case = base_mu * im_cfg["neutral_source_kappa"] * 1.0  # ~0.782
    std_art = next(a for a in l1["art_and_spell_tiers"] if a["id"] == "standard")
    eta2 = 0.85

    for f_heat in [0.0, 0.2, 0.5, 0.8, 1.0]:
        e_v1 = e_v0 * mu_case
        e_noise1 = e_v0 * (1.0 - mu_case)
        heat_intake = f_heat * e_noise1
        imp_added = (1.0 - f_heat) * e_noise1
        e_imp1 = e_imp0 + imp_added
        eta1 = e_v1 / (e_v1 + e_imp1)
        assert 0 < e_v1 <= e_v0 and min(heat_intake, imp_added) >= 0
        assert math.isclose(e_v1 + e_imp1 + heat_intake, e_raw_tot)
        y_pur = purification_yield(eta1, eta2, std_art["alpha_eff"])
        assert 0 < y_pur < 1, "严格提纯必须损失部分有效灵能"
        e_v2 = e_v1 * y_pur
        e_imp2 = e_v2 * (1.0 - eta2) / eta2
        assert 0 < e_v2 < e_v1 and 0 <= e_imp2 <= e_imp1
        assert math.isclose(e_v2 / (e_v2 + e_imp2), eta2)
        pur_out_total = (e_v1 - e_v2) + (e_imp1 - e_imp2)

        eta_w_std = std_art["eta_work"]
        e_work = e_v2 * eta_w_std
        cast_loss = e_v2 * (1.0 - eta_w_std) + e_imp2
        assert 0 < e_work < e_v2 and min(pur_out_total, cast_loss) >= 0

        total_accounted = heat_intake + pur_out_total + e_work + cast_loss
        assert math.isclose(total_accounted, e_raw_tot, rel_tol=1e-12), (
            f"端到端能量账不平 (f_heat={f_heat}): {total_accounted} != {e_raw_tot}"
        )
        if math.isclose(f_heat, 0.5):
            print(
                f"  原始 100.0 Q (净 60.0 + 杂 40.0) -> 吸纳后净 {e_v1:.1f} Q (纯度 {eta1:.2f}, 废热 {heat_intake:.1f} Q) "
                f"-> 提纯至 0.85 得净 {e_v2:.1f} Q (排出 {pur_out_total:.1f} Q) "
                f"-> 常规施法做功 {e_work:.1f} Q (耗散 {cast_loss:.1f} Q) | 合计={total_accounted:.1f} Q"
            )

    print("\n[PASS] 第 1 层参数与算例通过。守恒算例覆盖阻抗吸纳、提纯和施法，折跃算例仅含起跳和距离项。")


if __name__ == "__main__":
    verify_and_report()
