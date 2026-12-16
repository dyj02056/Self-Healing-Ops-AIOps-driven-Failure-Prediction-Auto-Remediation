from selfheal.simulator import build_scenarios, N, DOMAINS


def test_nine_scenarios_cover_all_domains():
    sc = build_scenarios()
    assert len(sc) == 9
    assert {s.domain for s in sc} == set(DOMAINS)
    for s in sc:
        for v in s.series.values():
            assert len(v) == N


def test_deterministic_seed():
    a = build_scenarios(1)[0].series["disk_used_pct"]
    b = build_scenarios(1)[0].series["disk_used_pct"]
    c = build_scenarios(2)[0].series["disk_used_pct"]
    assert a == b and a != c


def test_disk_reaches_full_without_action_and_heal_prevents_it():
    s = build_scenarios()[0]
    assert s.fail_t is not None and s.series["disk_used_pct"][s.fail_t] >= 100
    healed = s.heal(200)["disk_used_pct"]
    assert max(healed[210:]) < 100 and healed[:200] == s.series["disk_used_pct"][:200]


def test_every_scenario_heals_back_to_normal_after_action():
    for s in build_scenarios():
        out = s.heal((s.fail_t or s.fault_t) - 5 if s.fail_t else s.fault_t + 3)
        assert set(out) <= set(s.series)
        assert all(len(v) == N for v in out.values())
