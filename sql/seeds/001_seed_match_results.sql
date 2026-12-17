INSERT INTO gold.dim_match_results (
    result_code,
    result_name,
    result_name_pl
)
VALUES
    ('H', 'Home Win', 'Wygrana gospodarzy'),
    ('D', 'Draw', 'Remis'),
    ('A', 'Away Win', 'Wygrana gości')
ON CONFLICT (result_code)
DO UPDATE SET
    result_name = EXCLUDED.result_name,
    result_name_pl = EXCLUDED.result_name_pl;