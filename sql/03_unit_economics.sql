-- Revenue and ARPU by device-RAM segment.
-- Two-level aggregation: first total revenue per player, then bucket by RAM.
WITH per_player AS (
    SELECT
        p.player_id,
        p.device_ram_mb,
        COALESCE(SUM(r.ad_revenue + r.iap_revenue), 0) AS revenue
    FROM players p
    LEFT JOIN revenue r ON r.player_id = p.player_id
    GROUP BY p.player_id, p.device_ram_mb
)
SELECT
    CASE
        WHEN device_ram_mb <= 1535 THEN '0-1535'
        WHEN device_ram_mb <= 2048 THEN '1536-2048'
        WHEN device_ram_mb <= 3095 THEN '2049-3095'
        ELSE '3096+'
    END                       AS ram_group,
    COUNT(*)                  AS players,
    ROUND(SUM(revenue), 2)    AS total_revenue,
    ROUND(AVG(revenue), 4)    AS arpu
FROM per_player
GROUP BY ram_group
ORDER BY ram_group;
