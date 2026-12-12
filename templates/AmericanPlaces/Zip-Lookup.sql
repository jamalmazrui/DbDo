-- Zip-Lookup.sql -- a ZIP code area, the place nearest its center, and how far and which way.
-- Change 98101 to look up another.

SELECT z.zip, z.nearest_place, z.land_sq_mi, z.notes
FROM zips z
WHERE z.zip = '98101';
