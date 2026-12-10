def test_rrf_formula_prefers_combined_rank():
    a = 1/(60+1) + 1/(60+3)
    b = 1/(60+2) + 1/(60+1)
    assert b > a
