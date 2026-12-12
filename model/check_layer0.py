#!/usr/bin/env python3
"""
第 0 层物理公理与相变刻度一致性验算脚本。
读取 data/physics.yaml，校验边界连续性、守恒律无套利性，并输出直观推导表。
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
PHYSICS_PATH = ROOT / "data" / "physics.yaml"


def load_physics() -> dict:
    with open(PHYSICS_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def can_enter_domain(rho_peak, sigma_core, rig_limit, core_energy, energy_cap, shield_ratio=1.0):
    assert 0 < shield_ratio <= 1 and min(rho_peak, sigma_core, core_energy) >= 0
    sigma_eff = sigma_core * shield_ratio
    peak_eff = min(rho_peak, sigma_eff) if shield_ratio < 1 else rho_peak
    return max(peak_eff, sigma_eff) <= rig_limit and core_energy <= energy_cap


def coupled_energy(e_self, e_available, eta, kappa):
    """开放腔在给定窗口内的借调上限，空储时无需读取纯度。"""
    assert e_self >= 0 and e_available >= 0 and 0 < kappa <= 1
    if not e_self:
        return 0.0
    assert 0 < eta < 1
    return min(e_available, e_self * max(0, kappa / math.sqrt(1 - eta) - 1))


def check_bulk_condensation() -> None:
    """00b §2 的无量纲关系，仅适用固定激发数、零外压的均匀体相。"""
    def binding(z):
        return -z / 2 + z**2 / 3

    def pressure(z):
        return -(z**2) / 2 + 2 * z**3 / 3

    z0 = 3 / 4
    assert pressure(z0) == 0 and binding(z0) == -3 / 16
    # 从每激发自由能的中心差分验证 p = z² d(binding)/dz。
    dz = z0 / 1024
    for z in (z0 / 2, z0, z0 * 2):
        slope = (binding(z + dz) - binding(z - dz)) / (2 * dz)
        assert math.isclose(pressure(z), z**2 * slope, abs_tol=1e-12)
    assert pressure(z0 - dz) < 0 < pressure(z0 + dz)
    assert binding(z0 - dz) > binding(z0) < binding(z0 + dz)
    print(f"[条件推导] 固定激发数的均匀体相零压解 z={z0:g}，尚未确定有限液滴的成核密度。")


def verify_and_report(data: dict) -> None:
    check_bulk_condensation()
    tnt_kg_per_q = data["units"]["energy"]["tnt_kg_per_q"]
    pur = data["laws"]["purification"]
    assert pur["strict_positive_alpha_required"] is True, "定律二必须要求 alpha > 0"
    alpha_eng_min = pur["typical_engineering_alpha_min"]
    alpha_eng_max = pur["typical_engineering_alpha_max"]
    assert 0.0 < alpha_eng_min < alpha_eng_max, "工程参考提纯指数区间不合法"
    alpha = alpha_eng_min  # 灵石纯度折算底价按前沿工程参考值展示
    mortal_max_rho = data["laws"]["ascension_threshold"]["mortal_max_stable_rho_q_per_cm3"]
    mortal_max_e = data["laws"]["ascension_threshold"]["mortal_max_single_core_energy_q"]
    spirit_max_rho = data["laws"]["ascension_threshold"]["spirit_max_stable_rho_q_per_cm3"]
    spirit_max_e = data["laws"]["ascension_threshold"]["spirit_max_single_core_energy_q"]

    tau_d = data["realm_scaling"]["burst_discharge_time_s"]
    assert tau_d > 0.0, "满功率泄放特征时间 tau_d 必须大于 0"

    realms = data["cultivation_realms"]
    stones = data["spirit_stones"]
    v_stone = stones["standard_volume_cm3"]
    lower_stone_energy = stones["tiers"][0]["rho_q_per_cm3"] * v_stone

    trans = data["laws"]["transduction"]
    open_cav_min_lv = trans["open_cavity_min_level"]
    kappa_cav_ref = trans["open_cavity_typical_kappa_ref"]
    assert 0.0 < kappa_cav_ref <= 1.0, "开放共振腔常规耦合因子 kappa_cav 须满足 0 < kappa <= 1"
    assert len(realms) == len({r["phase"] for r in realms}) == 8, "S1 参考结构缺失或重复"
    assert realms[open_cav_min_lv - 1]["id"] == "deity_transformation"
    assert coupled_energy(0, 1, None, kappa_cav_ref) == 0

    print("=== 1. 境界相变刻度校验与推导表（借调倍率纯由纯度 eta -> Q_cav=1/sqrt(1-eta) 导出） ===")
    header = f"{'境界':<8} {'相态':<22} {'自有储量 E (Q)':<26} {'自有TNT':<12} {'导出借调(常规~极限)':<18} {'常规共振TNT':<12} {'跨阶倍率'}"
    print(header)
    print("-" * 120)

    prev_e_max = None
    prev_p_max = None
    prev_r_max = None
    prev_purity = None
    prev_focus_rho = 0.0
    prev_q_cav = 1.0

    def fmt_tnt(tnt_kg: float) -> str:
        if tnt_kg >= 100_000_000_000:
            return f"{tnt_kg / 100_000_000_000:.2f} 亿吨"
        if tnt_kg >= 1_000_000_000:
            return f"{tnt_kg / 1_000_000_000:.2f} 百万吨"
        if tnt_kg >= 1_000_000:
            return f"{tnt_kg / 1_000_000:.2f} 千吨"
        if tnt_kg >= 1000:
            return f"{tnt_kg / 1000:.2f} 吨"
        return f"{tnt_kg:.2f} kg"

    for idx, r in enumerate(realms, 1):
        assert r["level"] == idx, f"能级枚举序号不连续: {r['name']} level={r['level']} != {idx}"
        assert 0 < r["typical_purity"] < 1 and 0 < r["rho_min_q_per_cm3"] <= r["rho_max_q_per_cm3"]
        assert "env_coupling_amp_max" not in r, "严禁在境界表手填借调魔数，必须由纯度 eta 实时推导！"
        v_lo, v_hi = r["volume_range_cm3"]
        assert 0.0 < v_lo <= r["volume_cm3"] <= v_hi, f"有效容积参考值超出区间: {r['name']}"
        e_min = r["rho_min_q_per_cm3"] * r["volume_cm3"]
        e_max = r["rho_max_q_per_cm3"] * r["volume_cm3"]
        p_min = e_min / tau_d
        p_max = e_max / tau_d
        focus_rho = r["focus_rho_max_q_per_cm3"]
        assert focus_rho >= r["rho_max_q_per_cm3"] and focus_rho > prev_focus_rho, (
            f"能级聚焦密度上限未严格单调递增: {r['name']}"
        )
        if r["level"] < open_cav_min_lv:
            q_cav = 1.0
            m_ref = 1.0
            coup_str = "1.0x (封闭)"
        else:
            q_cav = 1.0 / math.sqrt(1.0 - r["typical_purity"])
            m_ref = max(1.0, kappa_cav_ref * q_cav)
            for available in (0, e_max / 2, e_max * q_cav):
                borrowed = coupled_energy(e_max, available, r["typical_purity"], kappa_cav_ref)
                assert 0 <= borrowed <= available
                assert math.isclose(1 + borrowed / e_max, min(1 + available / e_max, m_ref))
            assert q_cav > prev_q_cav, f"开放共振腔品质因数 Q_cav 未随纯度单调递增: {r['name']}"
            coup_str = f"{m_ref:.1f}x ~ {q_cav:.1f}x"

        # 断言 1：相邻境界能量、导出功率、神识半径连续，纯度单调递增
        if prev_e_max is not None:
            assert math.isclose(e_min, prev_e_max, rel_tol=1e-9), (
                f"能量断层: {r['name']} e_min={e_min} != prev e_max={prev_e_max}"
            )
            assert math.isclose(p_min, prev_p_max, rel_tol=1e-9), (
                f"导出功率断层: {r['name']} p_min={p_min} != prev p_max={prev_p_max}"
            )
            assert math.isclose(r["sense_radius_min_m"], prev_r_max, rel_tol=1e-9), (
                f"神识半径断层: {r['name']} r_min={r['sense_radius_min_m']} != prev r_max={prev_r_max}"
            )
            assert r["typical_purity"] > prev_purity, f"纯度未单调递增: {r['name']}"

        ratio = e_max / e_min
        tnt_self_str = fmt_tnt(e_max * tnt_kg_per_q)
        tnt_eff_str = fmt_tnt(e_max * m_ref * tnt_kg_per_q)

        print(
            f"{r['name']:<8} {r['phase']:<22} "
            f"{e_min:>12.0f} ~ {e_max:<13.0f} "
            f"{tnt_self_str:<12} {coup_str:<18} {tnt_eff_str:<12} {ratio:.1f}x"
        )

        prev_e_max = e_max
        prev_p_max = p_max
        prev_r_max = r["sense_radius_max_m"]
        prev_purity = r["typical_purity"]
        prev_focus_rho = focus_rho
        prev_q_cav = q_cav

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

    # 3. 天道渡劫能量与功德/业力清算推演
    trib = data["laws"]["tribulation"]
    c_eta = trib["impurity_multiplier_c_eta"]
    c_k = trib["karma_multiplier_c_k"]
    merit_floor = trib["merit_discount_floor"]
    k_map = trib["base_k_by_transition"]
    assert 0 < merit_floor < 1 and 0 < c_eta < math.inf and 0 < c_k < math.inf
    assert k_map["foundation"] == 0

    print("\n=== 3. 相变天劫能量推演（功德 K=-1 vs 清白 K=0 vs 业力 K=1） ===")
    print(f"{'破境节点':<12} {'基础系数':<10} {'功德下限(Q)':<15} {'清白渡劫(Q)':<15} {'业力K=1(Q)':<15} {'清白TNT当量'}")
    transitions = [
        ("结丹（筑基→金丹）", "golden_core", realms[1]),
        ("结婴（金丹→元婴）", "nascent_soul", realms[2]),
        ("化神（元婴→化神）", "deity_transformation", realms[3]),
        ("飞升（化神→灵界）", "mortal_ascension", realms[4]),
        ("炼虚（化神→炼虚）", "void_refining", realms[4]),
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
        assert 0 < e_merit < e_clean < e_karma < math.inf, f"天劫能量或因果方向错误: {label}"
        tnt_kg = e_clean * tnt_kg_per_q
        tnt_str = f"{tnt_kg / 1000:.2f} 吨" if tnt_kg >= 1000 else f"{tnt_kg:.2f} kg"
        print(f"{label:<12} {k_base:<10.2f} {e_merit:<15.0f} {e_clean:<15.0f} {e_karma:<15.0f} {tnt_str}")

    # 断言 5：不设超自然气运外挂、公理边界、不可克隆、天劫活性对象与绑定原语硬约束校验
    assert "luck" not in data["laws"], "本世界不设独立超自然气运概率场（防止维度失控与隐性开挂）"

    pb = data["laws"]["phase_barrier"]
    assert pb["unified_transition_master_equation"] and pb["hard_bandgap_cutoff"] is True
    assert 0 < pb["default_catalyst_factor"] <= 1
    cat_lo, cat_hi = pb["pill_catalyst_range"]
    assert 0 < cat_lo <= cat_hi <= 1
    assert pb["strict_positive_impurity_penalty"] is True, "定律三必须要求杂质惩罚 beta > 0"
    assert pb["competing_failure_branching_enabled"] is True, "定律三必须启用竞争失稳分支比，防止活物熬时间必成"
    assert pb["multi_step_annealing_deterministic_limit"] is True, (
        "定律三必须区分单核跃迁 (N=1) 与宏观多步累积退火 (N>>1)，杜绝种一万株第一年抽奖出百年灵药"
    )
    assert pb["rho_evaluates_local_condensed_density"] is True, "定律三 rho 必须判定相变点局域凝聚密度"
    assert len(pb["coupled_dimensions"]) == 4, "定律三必须显式耦合 rho/E、S、C/I、T 四个维度"
    b_lo, b_hi = pb["typical_engineering_beta_range"]
    assert 0.0 < b_lo <= pb["reference_beta"] <= b_hi, "定律三工程参考 beta 范围不合法"

    # Kramers 竞争分支比 (N=1) 与宏观多步累积退火 Erlang 极限 (N>>1) 验算
    def kramers_p_succ(g_succ: float, g_fail: float, dt: float) -> float:
        assert min(g_succ, g_fail, dt) >= 0
        g_tot = g_succ + g_fail
        return (g_succ / g_tot) * -math.expm1(-g_tot * dt) if g_tot else 0.0

    assert kramers_p_succ(0, 0, 1) == kramers_p_succ(0, 1, 1) == 0

    p_live_inf = kramers_p_succ(0.3, 0.7, 10000.0)
    assert math.isclose(p_live_inf, 0.3, rel_tol=1e-9), "活物冲关成功上限必须严格锁死在分支比 Gamma_succ/(Gamma_succ+Gamma_fail)"

    # 百年灵药第 1 年 (t = 0.01 * T_anneal) 提前成熟概率：N=1 单步约 1%（可抽奖），N=100 多步 Erlang 严格 < 1e-100（不可抽奖）
    lam_n1 = 1.0 / 100.0
    p_year1_n1 = 1.0 - math.exp(-lam_n1 * 1.0)
    # Erlang(k=100, rate=100/100=1.0) 在 t=1.0 时的 CDF 上界 <= (rate*t)^k / k!
    n_steps = 100
    rate_step = n_steps / 100.0
    p_year1_n100_upper = ((rate_step * 1.0) ** n_steps) / math.factorial(n_steps)
    assert p_year1_n1 > 0.009 and p_year1_n100_upper < 1e-100, (
        "宏观多步累积退火在 t=0.01*T 处必须几乎为零，防止堆数量抽奖压缩时间"
    )

    ov = data["laws"]["overload"]
    assert ov["strict_superlinear_damage"] is True, "超载损伤必须严格超线性 (n > 1)"
    ov_lo, ov_hi = ov["typical_engineering_exponent_range"]
    assert 1.0 < ov_lo <= ov["reference_exponent"] <= ov_hi, "超载工程拟合幂次范围不合法"

    trans = data["laws"]["transduction"]
    assert trans["strict_sub_unity_eta_required"] is True, "定律四必须要求 0 < eta_work < 1"
    assert trans["reverse_synthesis_requires_available_work"] is True, (
        "定律四逆向合成必须以可用功/自由能 W_avail 为输入，封死同温热库第二类永动机"
    )
    assert trans["open_cavity_env_coupling_conserved"] is True, (
        "化神及以上开放共振借调必须严格从外界灵气池与宏观势能扣除，严禁凭空生能"
    )
    assert 0.0 < trans["typical_engineering_eta_min"] < trans["typical_engineering_eta_max"] < 1.0, (
        "工程参考换能效率区间必须严格满足 0 < min < max < 1（遵守定律二耗散律）"
    )

    assert data["laws"]["spirit_sense"]["no_lossless_cloning"] is True, "必须启用活性意识不可无损克隆律"
    assert data["laws"]["spirit_sense"]["irreversible_identity_decoherence"] is True, (
        "定律四必须显式声明活性意识同一性不可完全纠错约束（C3 有限寿元的公理前提）"
    )
    assert data["laws"]["tribulation"]["requires_active_negentropic_agent"] is True, (
        "天劫必须仅观测活性逆熵奇点，避免死物灵石招劫"
    )
    assert data["laws"]["tribulation"]["global_load_dimensionless_via_plane_cycle"] is True, (
        "位面负载 Omega 必须按位面特征周期 tau_plane 无量纲化，避免量纲错误"
    )
    assert data["laws"]["tribulation"]["karma_dimensionless_via_plane_cycle"] is True, (
        "因果 K 必须按无量纲事件偏移或 tau_plane 归一化积分定义，避免引入时间量纲"
    )
    bind = data["laws"]["binding"]
    assert bind["strict_signature_asymmetry_required"] is True, (
        "认主签名必须满足相位匹配非对称公理 (0 < mu_stranger << mu_owner <= 1)"
    )
    assert bind["edge_unmaintained_decoherence"] is True, "无维持的被动 Edge 残留必须随时间指数退相干"
    assert bind["edge_no_remote_bulk_energy_transfer"] is True, "严禁经 Edge 隔空传输大宗灵能 E"
    assert bind["edge_entanglement_monogamy"] is True, "Edge 必须遵守纠缠单配性（受 C_stab 上限约束）"

    # 断言 0：引擎级原语四分 Schema、杂气组分向量守恒与定律零校验
    schema = data["units"]["primitives_schema"]
    assert schema["inherited_fields"] == ["g", "chi"] and schema["additional_fields"] == ["Psi"]
    assert data["laws"]["spirit_sense"]["consciousness_basis"] == "embodied_information_process"
    assert schema["role_separated"] is True, "原语表必须严格区分 State / Derived / Flux / Boundary"
    assert schema["effective_volume_decoupled_from_apparent"] is True, "有效约束容积 V 须与外观物理体积 V_app 解耦"
    assert len(schema["valid_spectrum_components"]) == 6 and len(schema["impurity_components"]) == 3, (
        "有效灵能频谱须为 6 分量，杂气组分向量须为 3 分量（惰性/阴煞/愿力）"
    )
    # 杂气组分向量混合守恒校验：两瓶同纯度但不同杂气（60Q净+40Q阴煞 与 60Q净+40Q愿力）混匀倒出一半，不丢成分
    bottle_a = {"valid": 60.0, "imp": {"inert_ambient": 0.0, "corrosive_sha": 40.0, "emotion_wish": 0.0}}
    bottle_b = {"valid": 60.0, "imp": {"inert_ambient": 0.0, "corrosive_sha": 0.0, "emotion_wish": 40.0}}
    half_mix_valid = 0.5 * (bottle_a["valid"] + bottle_b["valid"])
    half_mix_imp = {k: 0.5 * (bottle_a["imp"][k] + bottle_b["imp"][k]) for k in schema["impurity_components"]}
    assert math.isclose(half_mix_valid, 60.0, rel_tol=1e-12)
    assert math.isclose(half_mix_imp["corrosive_sha"], 20.0, rel_tol=1e-12)
    assert math.isclose(half_mix_imp["emotion_wish"], 20.0, rel_tol=1e-12)
    assert math.isclose(sum(half_mix_imp.values()), 40.0, rel_tol=1e-12)

    bp = data["laws"]["baseline_physics"]
    assert bp["inherits_classical_and_relativistic_physics"] is True, "必须默认继承现实基础物理学"
    assert math.isclose(bp["speed_of_light_m_per_s"], 299792458.0, rel_tol=1e-9), "光速上限 c 不准确"
    assert bp["local_signal_and_matter_speed_le_c"] is True, "局域传播速度必须受光速 c 约束"
    assert bp["fundamental_constant_rewriting_allowed"] is False, "严禁改写基础物理常数"

    # 断言 6：空间域与位面拓扑（四参数空间泡模型）及跨位面时间 1:1 同步校验
    topo = data["laws"]["spatial_topology"]
    assert math.isclose(topo["baseline_inter_plane_time_sync"], 1.0, rel_tol=1e-9), (
        "主位面基准时间流速必须严格 1:1，防止跨界功率套利"
    )
    assert topo["sigma_core_anchor"] == "focus_rho_max_q_per_cm3", (
        "固有空间应力 sigma_core(n) 必须锚定能级聚焦密度 focus_rho_max_q_per_cm3"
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

    print("\n=== 4. 空间域与位面拓扑（四参数空间泡）校验 ===")
    print(f"{'空间域':<22} {'本源模式':<20} {'空间刚度(Q/cm³)':<18} {'参考纯度':<10} {'可安全容纳上限'}")
    for d in data["spatial_domains"]:
        rig = d["rigidity_q_per_cm3"]
        if d["source_mode"] == "independent_main":
            assert math.isclose(d["baseline_time_rate_ratio"], topo["baseline_inter_plane_time_sync"], rel_tol=1e-9), (
                f"主位面 {d['name']} 基准时间流速比必须严格 1:1 同步"
            )
        if d["source_mode"] == "parasitic_closed":
            max_safe = "严禁活物（静态死物≤上品灵石）"
        else:
            # 严格对齐推论 C1：同时校验局域聚焦峰值密度 focus_rho_max 与单体核心总能上限
            max_e_cap = (
                mortal_max_e
                if d["id"] == "mortal_realm"
                else (spirit_max_e if d["id"] in ("spirit_realm", "parallel_demonic_realm") else float("inf"))
            )
            max_safe = "无"
            for r in realms:
                e_max_r = r["rho_max_q_per_cm3"] * r["volume_cm3"]
                if can_enter_domain(r["rho_max_q_per_cm3"], r[topo["sigma_core_anchor"]], rig, e_max_r, max_e_cap):
                    max_safe = r["name"]
                else:
                    break
        print(f"{d['name']:<20} {d['source_mode']:<20} {rig:<18,.0f} {d['bg_purity_ref']:<10.2f} {max_safe}")

    # 断言 7：推论 C1 个体三态准入验算（同一元婴：满储 / 空蓝 / 外部空间屏蔽进入残破秘境）
    secret_rig = domains["low_secret_realm"]["rigidity_q_per_cm3"]  # 5,000 Q/cm^3
    nascent = next(r for r in realms if r["id"] == "nascent_soul")
    sigma_core_ns = nascent[topo["sigma_core_anchor"]]  # 50,000 Q/cm^3

    # 残破秘境未给出独立总能上限，此例只检验刚度。
    for rho in (0, nascent["rho_min_q_per_cm3"], nascent["rho_max_q_per_cm3"]):
        energy = rho * nascent["volume_cm3"]
        assert not can_enter_domain(rho, sigma_core_ns, secret_rig, energy, math.inf)
        assert can_enter_domain(rho, sigma_core_ns, secret_rig, energy, math.inf, shield_ratio=0.08)

    # 外露应力恰好达标时，屏蔽也不能豁免人界的单核总能上限。
    sigma = realms[open_cav_min_lv][topo["sigma_core_anchor"]]
    shield = mortal_max_rho / sigma
    assert can_enter_domain(sigma, sigma, mortal_max_rho, mortal_max_e, mortal_max_e, shield)
    assert not can_enter_domain(sigma, sigma, mortal_max_rho, 2 * mortal_max_e, mortal_max_e, shield)

    print("\n[PASS] 第 0 层参考标尺与体相算例通过。未求解八境相图，位面负载与因果积分仅检查接口声明。")


if __name__ == "__main__":
    verify_and_report(load_physics())
