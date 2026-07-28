from llm.anti_hallucination import validate


def test_all_figures_verified():
    src = "Выручка 18 386 124 ₽, продажи 4862 шт, отчёт на 2026-07-22."
    ans = "За период выручка 18 386 124 ₽ при 4862 продажах, данные на 2026-07-22."
    rep = validate(ans, src)
    assert rep.ok
    assert not rep.unverified


def test_hallucinated_number_flagged():
    src = "Выручка 100, продажи 50."
    ans = "Выручка 100, но прибыль 999."  # 999 is not in the source
    rep = validate(ans, src)
    assert "999" in rep.unverified
    assert not rep.ok


def test_hallucinated_date_flagged():
    src = "Отчёт на 2026-07-22."
    ans = "Данные актуальны на 2026-08-01."  # wrong date
    rep = validate(ans, src)
    assert "2026-08-01" in rep.unverified
