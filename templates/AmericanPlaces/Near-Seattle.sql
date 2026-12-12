-- Near-Seattle.sql -- the places nearest Seattle, with how far and which way, from the links the build worked out.
-- Change Seattle and WA to ask about another place.

SELECT n.name, n.kind, n.state, m.notes AS distance
FROM places p
JOIN maps m ON m.tbl1 = 'places' AND m.prime1 = p.prime AND m.kind = 'near' AND m.tbl2 = 'places'
JOIN places n ON n.prime = m.prime2
WHERE p.name = 'Seattle' AND p.state = 'WA'
ORDER BY m.map_id;
