-- Game-Day.sql -- every station that carries an NFL team's games on its radio network, by team.
--
-- GAME DAY (11 December 2026, Jamal: an enhancement "to better serve game-day interest"). A station joins a team's
-- radio network to air its games, and Wikipedia's article on the station names the network, which fetchStations
-- keeps among the station's tags (Seattle Seahawks Radio Network). So one search lists every team's stations, and
-- Play Media (Control+P) plays the one you pick. Within a team, the stations whose stream the directory confirmed
-- working most recently come first, then the most voted.
--
-- A stream that plays is not always a game that plays. Many United States stations carry other programs on their
-- web streams during NFL games, because the league sells its online audio rights separately. When a team's own
-- station goes quiet, try the next one down: a station in another market, or one outside the United States -- the
-- Bills' network reaches Toronto's TSN 1050 -- often carries the game.
--
-- A short name is matched only when no college, baseball or hockey network shares it (Bills, Seahawks); otherwise
-- the full name is needed (Detroit Lions, since Penn State's Nittany Lions have a network too).

WITH teams(team, short) AS (VALUES
    ('Arizona Cardinals', NULL),
    ('Atlanta Falcons', NULL),
    ('Baltimore Ravens', 'Ravens'),
    ('Buffalo Bills', 'Bills'),
    ('Carolina Panthers', NULL),
    ('Chicago Bears', NULL),
    ('Cincinnati Bengals', NULL),
    ('Cleveland Browns', 'Browns'),
    ('Dallas Cowboys', NULL),
    ('Denver Broncos', NULL),
    ('Detroit Lions', NULL),
    ('Green Bay Packers', 'Packers'),
    ('Houston Texans', 'Texans'),
    ('Indianapolis Colts', 'Colts'),
    ('Jacksonville Jaguars', NULL),
    ('Kansas City Chiefs', 'Chiefs'),
    ('Las Vegas Raiders', NULL),
    ('Los Angeles Chargers', 'Chargers'),
    ('Los Angeles Rams', NULL),
    ('Miami Dolphins', 'Dolphins'),
    ('Minnesota Vikings', NULL),
    ('New England Patriots', 'Patriots'),
    ('New Orleans Saints', 'Saints'),
    ('New York Giants', NULL),
    ('New York Jets', NULL),
    ('Philadelphia Eagles', NULL),
    ('Pittsburgh Steelers', 'Steelers'),
    ('San Francisco 49ers', '49ers'),
    ('Seattle Seahawks', 'Seahawks'),
    ('Tampa Bay Buccaneers', 'Buccaneers'),
    ('Tennessee Titans', NULL),
    ('Washington Commanders', 'Commanders')
)
SELECT t.team, s.name, s.city, s.state, s.country, s.last_check, s.stream_url
FROM teams t
JOIN stations s ON s.tags LIKE '%' || t.team || ' Radio Network%'
    OR (t.short IS NOT NULL AND s.tags LIKE '%' || t.short || ' Radio Network%')
WHERE coalesce(s.status, '') <> 'dead' AND coalesce(s.stream_url, '') <> ''
ORDER BY t.team, coalesce(s.last_check, '') DESC, s.votes DESC, s.name COLLATE NOCASE;
