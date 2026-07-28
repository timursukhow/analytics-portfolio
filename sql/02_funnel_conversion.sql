-- Acquisition funnel: install -> played a session -> attempted a mission -> paid (IAP).
-- Each stage counts DISTINCT players; conversion ratios between adjacent stages.
SELECT
    COUNT(DISTINCT p.player_id) AS installed,
    COUNT(DISTINCT s.player_id) AS played,
    COUNT(DISTINCT m.player_id) AS did_mission,
    COUNT(DISTINCT r.player_id) AS paid,
    ROUND(1.0 * COUNT(DISTINCT s.player_id)
              / COUNT(DISTINCT p.player_id), 3)                       AS cr_install_to_play,
    ROUND(1.0 * COUNT(DISTINCT r.player_id)
              / NULLIF(COUNT(DISTINCT s.player_id), 0), 3)            AS cr_play_to_pay
FROM players p
LEFT JOIN sessions s ON s.player_id = p.player_id
LEFT JOIN missions m ON m.player_id = p.player_id
LEFT JOIN revenue  r ON r.player_id = p.player_id AND r.iap_revenue > 0;
