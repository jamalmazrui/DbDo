r"""templateViews.py -- the views each DbDo template database carries: read-only tables the database computes.

WHY (8 December 2026, Jamal: "I also want to make more use of views ... iterate through all template databases,
personal and private, and add one or more views ... take advantage of the relational nature of a db, via maps, in order
to analyze and present data, or calculations, across tables ... A view is like a dashboard built into DbDo.").

Each entry is a view's name, a sentence saying what it shows (written into defs, so DbDo says it, as it says what a
table is for), and the SELECT that computes it. scripts\checkTemplates --repair calls conformViews in checkTemplates.py,
which creates or replaces each view whose SELECT changed, tests it, and writes its description; a build script's own
conform step does the same, so a database made afresh at every build has its views before it takes its template's place.

NAMING (researched 8 December 2026). Common practice prefixes a view with v_ or vw_ and then names its result, in
snake_case outside SQL Server; Jamal's Pax project, and now Homer, uses view_, so a view stands apart from a table at the
dot prompt and in any SQLite tool. DbDo hides the prefix and the underscores: view_article_counts_by_writer is listed and
spoken as "article counts by writer". The rest of the name says what one row is and how the rows are grouped:
    <what is counted or measured>_by_<what each row is>    view_wins_by_prize, view_words_by_writer
    <what the rows are>_by_<order or size>                  view_issues_by_size, view_films_on_most_services
    <records>_without_<what they lack>                       view_apps_without_creator, view_films_without_offers
An abbreviation keeps its capitals, as WCAG's levels do (view_criteria_needed_for_AA), so DbDo says it as letters.                       view_apps_without_creator, view_films_without_offers
A view orders its own rows, largest first for a count, since DbDo opens it as SELECT * and a dashboard reads top down.

TWO KINDS, FROM JAMAL'S PAX PROJECT. Pax's create_views.sql has the two kinds of view kept here: counts and outlines
(view_heading_count, view_heading_outline), which summarize, and exceptions (view_missing_skip_link,
view_improper_link_name), which list the records that break a rule. The _without_ views are the exceptions: each lists
records a link or a field should reach and does not, so the curator of a database sees what to mend.

A VIEW THAT FAILS IS LEFT OUT, NEVER SHIPPED BROKEN. The personal databases are built only on Jamal's computer, so some of
these views were written from their builders' code rather than from the databases themselves. A view that does not
compile, or that finds no rows, is dropped and logged with the columns of the tables it names, so the next cycle's log
shows what to fix. A template with no entry here has its tables and columns logged too, so it can gain views later.
"""

import os

sVersion = "1.5.0 (13 December 2026): BestBooks2026' most recommended books, for the year's round-up"
ViewPrefix = "view_"


def viaMap(sFrom, sKind, sTo, sFromAlias, sToAlias, sMapAlias="m"):
    """The joins that follow one kind of map from a record of sFrom (alias sFromAlias) to records of sTo."""
    return ("JOIN maps %s ON %s.tbl1 = '%s' AND %s.prime1 = %s.prime AND %s.kind = '%s' AND %s.tbl2 = '%s' "
            "JOIN \"%s\" %s ON %s.prime = %s.prime2") % (sMapAlias, sMapAlias, sFrom, sMapAlias, sFromAlias, sMapAlias, sKind, sMapAlias, sTo,
                                                          sTo, sToAlias, sToAlias, sMapAlias)


def mapCount(sFrom, sKind, sTo, sFromAlias, bForward=True):
    """A subquery counting the maps of one kind that leave (bForward) or reach a record of sFrom."""
    if bForward:
        return "(SELECT count(*) FROM maps x WHERE x.tbl1 = '%s' AND x.prime1 = %s.prime AND x.kind = '%s' AND x.tbl2 = '%s')" % (sFrom, sFromAlias, sKind, sTo)
    return "(SELECT count(*) FROM maps x WHERE x.tbl2 = '%s' AND x.prime2 = %s.prime AND x.kind = '%s' AND x.tbl1 = '%s')" % (sFrom, sFromAlias, sKind, sTo)


# ---------------------------------------------------------------- families: the same shape of database, the same views

def awardsViews(sSubject, sSingular, sLabel):
    """The awards databases: a table of winners (sSubject) won wins, and each win is for a prize."""
    return [
        ("view_wins_by_" + sSingular, "Each " + sSingular + ", with the number of wins, the first and last year, and the prizes, most wins first.",
         "SELECT s.%s AS %s, count(*) AS wins, count(DISTINCT w.prize) AS prizes, min(w.year) AS first_year, max(w.year) AS last_year, "
         "group_concat(DISTINCT w.prize) AS prize_names FROM \"%s\" s %s GROUP BY s.prime ORDER BY wins DESC, prizes DESC, s.%s COLLATE NOCASE"
         % (sLabel, sSingular, sSubject, viaMap(sSubject, "won", "wins", "s", "w"), sLabel)),
        ("view_wins_by_prize", "Each prize with how many wins it has, how many different winners, and the years it covers, most wins first.",
         "SELECT p.name AS prize, p.ceremony, count(*) AS wins, count(DISTINCT m.prime1) AS winners, min(w.year) AS first_year, max(w.year) AS last_year "
         "FROM wins w JOIN maps m ON m.tbl1 = 'wins' AND m.prime1 = w.prime AND m.kind = 'prize' AND m.tbl2 = 'prizes' "
         "JOIN prizes p ON p.prime = m.prime2 GROUP BY p.prize_id ORDER BY wins DESC, p.name COLLATE NOCASE"),
        ("view_wins_by_decade", "Each decade with how many wins and how many different winners it has, latest first.",
         "SELECT (w.year / 10) * 10 AS decade, count(*) AS wins, count(DISTINCT w.prize) AS prizes, count(DISTINCT m.prime1) AS winners "
         "FROM wins w JOIN maps m ON m.tbl2 = 'wins' AND m.prime2 = w.prime AND m.kind = 'won' AND m.tbl1 = '%s' "
         "WHERE w.year IS NOT NULL GROUP BY decade ORDER BY decade DESC" % sSubject),
        ("view_winners_of_several_prizes", "The winners of more than one different prize, with the prizes, most prizes first.",
         "SELECT s.%s AS %s, count(DISTINCT w.prize) AS prizes, count(*) AS wins, group_concat(DISTINCT w.prize) AS prize_names "
         "FROM \"%s\" s %s GROUP BY s.prime HAVING count(DISTINCT w.prize) > 1 ORDER BY prizes DESC, wins DESC, s.%s COLLATE NOCASE"
         % (sLabel, sSingular, sSubject, viaMap(sSubject, "won", "wins", "s", "w"), sLabel)),
    ]


def awardsPeopleViews(sSubject, sSingular, sLabel):
    """A database of winning works with its creators table (makeAwards, 12 December 2026): who made the most winners."""
    sJoin = ("JOIN maps m ON m.tbl2 = 'creators' AND m.prime2 = p.prime AND m.kind = 'made_by' AND m.tbl1 = '%s' JOIN \"%s\" s ON s.prime = m.prime1 "
             % (sSubject, sSubject))
    return [
        ("view_winning_" + sSubject + "_by_creator", "Each creator with how many winning " + sSubject + " they made, and their roles, most first.",
         "SELECT p.name AS creator, p.description, group_concat(DISTINCT m.notes) AS roles, count(DISTINCT s.prime) AS " + sSubject + ", "
         "group_concat(DISTINCT s.%s) AS titles FROM creators p %sGROUP BY p.creator_id ORDER BY %s DESC, p.name COLLATE NOCASE" % (sLabel, sJoin, sSubject)),
        ("view_creators_by_country", "Each country with how many of the creators of winning " + sSubject + " are its citizens, most first.",
         "SELECT coalesce(nullif(trim(country), ''), '(none)') AS country, count(*) AS creators FROM creators GROUP BY 1 ORDER BY creators DESC, 1 COLLATE NOCASE"),
    ]


def awardsGroupView(sSubject, sSingular, sColumn, sPlural):
    """Winners and wins grouped by one column of the winners' table, such as country or field."""
    return ("view_wins_by_" + sColumn, "Each " + sColumn + " with how many " + sPlural + " won and how many wins they have, most wins first.",
            "SELECT coalesce(nullif(trim(s.%s), ''), '(none)') AS %s, count(DISTINCT s.prime) AS %s, count(*) AS wins "
            "FROM \"%s\" s %s GROUP BY 1 ORDER BY wins DESC, 1 COLLATE NOCASE" % (sColumn, sColumn, sPlural, sSubject, viaMap(sSubject, "won", "wins", "s", "w")))


def countView(sName, sDescription, sTable, sColumn, sLabel, sExtra="", sWhere=""):
    """Records of one table counted by the value of one column, most first. sExtra adds measured columns."""
    return (sName, sDescription,
            "SELECT coalesce(nullif(trim(CAST(%s AS TEXT)), ''), '(none)') AS %s, count(*) AS records%s FROM \"%s\"%s GROUP BY 1 ORDER BY records DESC, 1 COLLATE NOCASE"
            % (sColumn, sLabel, sExtra, sTable, (" WHERE " + sWhere) if sWhere else ""))


def pubsViews():
    """A collection of publications (docCollection): pubs, each mapped to the topics it is about or mentions."""
    return [
        ("view_words_by_author", "Each author with how many publications and words they have in the collection, most words first.",
         "SELECT author, count(*) AS publications, sum(words) AS words, CAST(round(avg(words)) AS INTEGER) AS average_words FROM pubs "
         "WHERE coalesce(trim(author), '') <> '' GROUP BY author ORDER BY words DESC, author COLLATE NOCASE"),
        ("view_words_by_kind", "Each kind of publication with how many there are and their words, most words first.",
         "SELECT coalesce(nullif(trim(kind), ''), '(none)') AS kind, count(*) AS publications, sum(words) AS words, "
         "CAST(round(avg(words)) AS INTEGER) AS average_words FROM pubs GROUP BY 1 ORDER BY words DESC, 1 COLLATE NOCASE"),
        ("view_publications_by_size", "Every publication from longest to shortest, with its words and headings.",
         "SELECT title, words, headings FROM pubs WHERE words > 0 ORDER BY words DESC, title COLLATE NOCASE"),
        ("view_topics_by_publications", "Each topic with how many publications are about it and how many mention it, most first.",
         "SELECT t.name AS topic, t.category, %s AS about, %s AS mentions FROM topics t ORDER BY about + mentions DESC, t.name COLLATE NOCASE"
         % (mapCount("topics", "about", "pubs", "t", False), mapCount("topics", "mentions", "pubs", "t", False))),
    ]


def magazineViews():
    """A magazine (BrailleForum, BrailleMonitor): issues hold articles, and each article is written_by its writers."""
    return [
        ("view_article_counts_by_writer", "Each writer with how many articles they wrote, their total words, and their first and last issue, most articles first.",
         "SELECT w.name AS writer, count(*) AS articles, sum(a.words) AS words, min(a.published) AS first_published, max(a.published) AS last_published "
         "FROM writers w JOIN maps m ON m.tbl2 = 'writers' AND m.prime2 = w.prime AND m.kind = 'written_by' AND m.tbl1 = 'articles' "
         "JOIN articles a ON a.prime = m.prime1 GROUP BY w.writer_id ORDER BY articles DESC, words DESC, w.name COLLATE NOCASE"),
        ("view_words_by_writer", "Each writer with the total length of their articles in words, and their average, longest total first.",
         "SELECT w.name AS writer, sum(a.words) AS words, count(*) AS articles, CAST(round(avg(a.words)) AS INTEGER) AS average_words "
         "FROM writers w JOIN maps m ON m.tbl2 = 'writers' AND m.prime2 = w.prime AND m.kind = 'written_by' AND m.tbl1 = 'articles' "
         "JOIN articles a ON a.prime = m.prime1 GROUP BY w.writer_id ORDER BY words DESC, w.name COLLATE NOCASE"),
        ("view_issues_by_size", "Every issue from largest to smallest by words, with how many articles it holds.",
         "SELECT i.title AS issue, i.published, count(a.article_id) AS articles, sum(a.words) AS words "
         "FROM issues i JOIN articles a ON a.issue_id = i.issue_id GROUP BY i.issue_id ORDER BY words DESC, articles DESC"),
        ("view_articles_by_year", "Each year with how many issues, articles, writers and words it has, latest first.",
         "SELECT substr(a.published, 1, 4) AS year, count(DISTINCT a.issue_id) AS issues, count(*) AS articles, sum(a.words) AS words, "
         "count(DISTINCT m.prime2) AS writers FROM articles a LEFT JOIN maps m ON m.tbl1 = 'articles' AND m.prime1 = a.prime AND m.kind = 'written_by' "
         "WHERE a.published IS NOT NULL GROUP BY year ORDER BY year DESC"),
        countView("view_articles_by_kind", "Each kind of article with how many there are and their words, most first.", "articles", "kind", "kind", ", sum(words) AS words"),
    ]


def resolutionsViews():
    """The resolutions databases (ACBResolutions, NFBResolutions), one schema for both: resolutions are about topics,
    cite earlier resolutions, and were considered at a convention; articles discuss them."""
    return [
        ("view_resolutions_by_year", "Each convention year with its place and how many resolutions it adopted or not, and their words, latest first.",
         "SELECT c.year, c.place, count(*) AS resolutions, sum(r.status = 'adopted') AS adopted, sum(r.status <> 'adopted') AS not_adopted, "
         "sum(r.words) AS words FROM conventions c %s GROUP BY c.convention_id ORDER BY c.year DESC" % viaMap("conventions", "considered", "resolutions", "c", "r")),
        ("view_resolutions_by_topic", "Each topic with how many resolutions are about it, and the first and last year, most first.",
         "SELECT t.name AS topic, count(*) AS resolutions, min(r.year) AS first_year, max(r.year) AS last_year FROM topics t "
         "JOIN maps m ON m.tbl2 = 'topics' AND m.prime2 = t.prime AND m.kind = 'about' AND m.tbl1 = 'resolutions' "
         "JOIN resolutions r ON r.prime = m.prime1 GROUP BY t.topic_id ORDER BY resolutions DESC, t.name COLLATE NOCASE"),
        ("view_topics_by_decade", "Each decade with how many resolutions it has on each of the five largest topics, latest first.",
         "SELECT (r.year / 10) * 10 AS decade, count(DISTINCT r.resolution_id) AS resolutions, "
         "sum(t.name = 'Technology') AS technology, sum(t.name = 'Employment') AS employment, sum(t.name = 'Braille') AS braille, "
         "sum(t.name = 'Transportation') AS transportation, sum(t.name = 'Education') AS education FROM resolutions r "
         "JOIN maps m ON m.tbl1 = 'resolutions' AND m.prime1 = r.prime AND m.kind = 'about' AND m.tbl2 = 'topics' "
         "JOIN topics t ON t.prime = m.prime2 GROUP BY decade ORDER BY decade DESC"),
        countView("view_resolutions_by_action", "Each action a resolution takes, such as urge, commend or call upon, with how many take it, most first.",
                  "resolutions", "action", "action"),
        countView("view_resolutions_by_status", "Each status, such as adopted or failed, with how many resolutions have it.", "resolutions", "status", "status"),
        ("view_most_cited_resolutions", "The resolutions later ones name by number, with how many name them, most first.",
         "SELECT r.number, r.title, %s AS cited_by FROM resolutions r WHERE %s > 0 ORDER BY cited_by DESC, r.number DESC"
         % (mapCount("resolutions", "cites", "resolutions", "r", False), mapCount("resolutions", "cites", "resolutions", "r", False))),
        ("view_resolutions_without_topic", "The resolutions whose words match none of the topics, for a curator to place, newest first.",
         "SELECT number, title FROM resolutions WHERE topics = 'Other' ORDER BY year DESC, sequence"),
    ]


def wcagCriteriaViews():
    """Views of WCAG's success criteria alone."""
    return [
        ("view_criteria_by_principle_and_level", "Each principle with how many success criteria it has at levels A, AA and AAA.",
         "SELECT principle, sum(level = 'A') AS level_a, sum(level = 'AA') AS level_aa, sum(level = 'AAA') AS level_aaa, count(*) AS criteria "
         "FROM criteria GROUP BY principle ORDER BY min(seq)"),
        ("view_criteria_by_guideline", "Each guideline with its principle and how many success criteria it has at each level, most criteria first.",
         "SELECT guideline, principle, sum(level = 'A') AS level_a, sum(level = 'AA') AS level_aa, sum(level = 'AAA') AS level_aaa, count(*) AS criteria "
         "FROM criteria GROUP BY guideline ORDER BY criteria DESC, min(seq)"),
        ("view_criteria_by_version_and_level", "Each WCAG version with how many success criteria it added at each level.",
         "SELECT version, sum(level = 'A') AS level_a, sum(level = 'AA') AS level_aa, sum(level = 'AAA') AS level_aaa, count(*) AS criteria "
         "FROM criteria GROUP BY version ORDER BY version"),
        ("view_criteria_outline", "Every success criterion under its principle and guideline, in WCAG order, as an outline.",
         "SELECT principle, guideline, number, name, level, version FROM criteria ORDER BY seq"),
        ("view_criteria_needed_for_AA", "The success criteria a site must meet for level AA conformance, levels A and AA, in WCAG order.",
         "SELECT number, name, level, version, principle FROM criteria WHERE level IN ('A', 'AA') ORDER BY seq"),
    ]


# ---------------------------------------------------------------- each template's views

dViews = {
    "ACBResolutions": resolutionsViews(),

    "AliMazrui": pubsViews()[1:],

    "AmericanPlaces": [
        ("view_states_by_population", "Each state with its people, land and people per square mile, most people first.",
         "SELECT name AS state, population, round(land_sq_mi) AS land_sq_mi, round(population / nullif(land_sq_mi, 0), 1) AS people_per_sq_mi "
         "FROM states ORDER BY population IS NULL, population DESC, name COLLATE NOCASE"),
        ("view_counties_by_population", "Each county with its state and people, most people first.",
         "SELECT name AS county, state, population, round(land_sq_mi, 1) AS land_sq_mi FROM counties "
         "WHERE population IS NOT NULL ORDER BY population DESC, name COLLATE NOCASE"),
        ("view_places_by_population", "Each place the Census Bureau estimates, with its state, kind and people, most people first.",
         "SELECT name AS place, state, kind, population, round(population / nullif(land_sq_mi, 0), 1) AS people_per_sq_mi FROM places "
         "WHERE population IS NOT NULL ORDER BY population DESC, name COLLATE NOCASE"),
        countView("view_places_by_state", "Each state with how many places it has, most first.", "places", "state", "state",
                  ", sum(population IS NOT NULL) AS estimated, sum(population) AS people_in_places"),
        countView("view_places_by_kind", "Each kind of place, such as city, town or census-designated place, with how many there are, most first.",
                  "places", "kind", "kind"),
        # MOST ALONE READS THE NOTES NOW (12 December 2026): near links are made only for the largest places, to keep the file
        # small, so a place with no link is not alone; its notes say so when no other center is within 30 miles.
        ("view_places_most_alone", "Each place with no other place's center within 30 miles, by state.",
         "SELECT p.name AS place, p.state, p.kind, p.population FROM places p WHERE p.notes LIKE '%No other place''s center is within%' "
         "ORDER BY p.state, p.name COLLATE NOCASE"),
        # MORE VIEWS (12 December 2026, Jamal: "I want AmericanPlaces.db to be public. Make sure it ... [has] suitable views
        # defined for useful info").
        ("view_largest_place_by_state", "Each state with its largest place by people, and that place's share of the state's people.",
         "SELECT s.name AS state, p.name AS largest_place, p.kind, p.population, round(100.0 * p.population / nullif(s.population, 0), 1) AS percent_of_state "
         "FROM states s JOIN places p ON p.place_id = (SELECT q.place_id FROM places q WHERE q.state = s.usps AND q.population IS NOT NULL "
         "ORDER BY q.population DESC LIMIT 1) ORDER BY s.name COLLATE NOCASE"),
        ("view_counties_by_state", "Each state with how many counties it has, their people and their largest county, most counties first.",
         "SELECT s.name AS state, count(c.county_id) AS counties, sum(c.population) AS people, "
         "(SELECT c2.name FROM counties c2 WHERE c2.state = s.usps ORDER BY c2.population DESC LIMIT 1) AS largest_county "
         "FROM states s JOIN counties c ON c.state = s.usps GROUP BY s.state_id ORDER BY counties DESC, s.name COLLATE NOCASE"),
        ("view_zips_by_state", "Each state with how many ZIP code areas it has and their land, most areas first.",
         "SELECT s.name AS state, count(z.zip_id) AS zip_areas, round(sum(z.land_sq_mi)) AS land_sq_mi "
         "FROM states s JOIN zips z ON z.state = s.usps GROUP BY s.state_id ORDER BY zip_areas DESC, s.name COLLATE NOCASE"),
        ("view_states_by_water", "Each state with its water area and the share of its area that is water, wettest first.",
         "SELECT name AS state, round(water_sq_mi) AS water_sq_mi, round(100.0 * water_sq_mi / nullif(land_sq_mi + water_sq_mi, 0), 1) AS percent_water "
         "FROM states ORDER BY percent_water DESC, name COLLATE NOCASE"),
        ("view_places_by_land", "The 500 places with the most land, largest first, with their people per square mile.",
         "SELECT name AS place, state, kind, round(land_sq_mi, 1) AS land_sq_mi, population, round(population / nullif(land_sq_mi, 0), 1) AS people_per_sq_mi "
         "FROM places ORDER BY land_sq_mi DESC, name COLLATE NOCASE LIMIT 500"),
        ("view_places_most_crowded", "The 500 places with the most people per square mile, among places of 1,000 people or more.",
         "SELECT name AS place, state, kind, population, round(land_sq_mi, 2) AS land_sq_mi, round(population / nullif(land_sq_mi, 0)) AS people_per_sq_mi "
         "FROM places WHERE population >= 1000 AND land_sq_mi > 0 ORDER BY people_per_sq_mi DESC, name COLLATE NOCASE LIMIT 500"),
        ("view_neighbors_of_large_places", "Each of the larger places with its nearest places and how far and which way, largest first.",
         "SELECT p.name AS place, p.state, p.population, n.name AS neighbor, n.state AS neighbor_state, m.notes AS distance FROM places p %s "
         "ORDER BY p.population DESC, p.name COLLATE NOCASE, m.map_id" % viaMap("places", "near", "places", "p", "n")),
    ],

    "BestBooks2026": [
        countView("view_books_by_genre", "Each genre, such as Mystery or Nonfiction, with how many of the year's best books are in it, most first.",
                  "books", "genre", "genre"),
        ("view_books_by_list", "Each list with how many books it chose, most first.",
         "SELECT l.publication, l.name AS list, l.year, %s AS books FROM lists l ORDER BY books DESC, l.publication, l.name COLLATE NOCASE"
         % mapCount("lists", "on_list", "books", "l", False)),
        # THE ROUND-UP'S VIEW (13 December 2026): each book with its lists counted and named, and a link to Amazon's Books
        # search for its title and author, which lists every edition -- hardcover, paperback, Kindle and audiobook -- where
        # the url DbDo keeps is the Kindle search. Report-Best-Books-of-2026.md reads it.
        # RANKED (16 December 2026): points, sources and standing come from makeBestBooks2026's ranking algorithm; multiple
        # is 'yes' or empty, and fiction_place and nonfiction_place give a book's place among the ten highest of its
        # category (19 December 2026, a top ten of each), empty otherwise, so a report's {{#if}} can pick them out.
        # SUMMARY_URL (19 December 2026): the round-up report links a Wikipedia summary to its article, and the template
        # check failed both builds of that day because this view lacked the column.
        ("view_books_most_recommended", "Each book with its ranking points, the lists that chose it and a search for it on Amazon, the highest ranked first.",
         "SELECT b.title, b.subtitle, b.author, b.genre, b.publisher, b.topic, b.summary, b.summary_url, b.interviews, b.translation, b.contributors, b.year, b.first_published, b.listed_formats, b.formats_url, b.formats_checked, "
         "printf('%%.1f', b.points) AS points, b.sources, b.standing, (SELECT count(*) FROM books) AS books, "
         "CASE WHEN b.category = 'Fiction' AND (SELECT count(*) FROM books c WHERE c.category = b.category AND c.standing < b.standing) < 10 THEN 1 + (SELECT count(*) FROM books c WHERE c.category = b.category AND c.standing < b.standing) END AS fiction_place, "
         "CASE WHEN b.category = 'Nonfiction' AND (SELECT count(*) FROM books c WHERE c.category = b.category AND c.standing < b.standing) < 10 THEN 1 + (SELECT count(*) FROM books c WHERE c.category = b.category AND c.standing < b.standing) END AS nonfiction_place, CASE WHEN b.sources > 1 THEN 'yes' END AS multiple, "
         "printf('%%04d', b.standing) AS standing_order, %s AS lists, "
         "(SELECT group_concat(chosen, '; ') FROM (SELECT l.publication || ', ' || l.name || CASE WHEN m.notes LIKE 'number %%' THEN ', ' || m.notes ELSE '' END AS chosen "
         "FROM maps m JOIN lists l ON l.prime = m.prime2 WHERE m.tbl1 = 'books' AND m.prime1 = b.prime AND m.kind = 'on_list' AND m.tbl2 = 'lists' "
         "ORDER BY l.publication, l.name)) AS chosen_by, replace(b.url, 'i=digital-text&', '') AS editions_url "
         "FROM books b ORDER BY b.standing, b.title COLLATE NOCASE" % mapCount("books", "on_list", "lists", "b")),
        ("view_books_on_most_lists", "Each book with how many lists chose it, most first.",
         "SELECT b.title, b.author, b.genre, %s AS lists FROM books b ORDER BY lists DESC, b.title COLLATE NOCASE"
         % mapCount("books", "on_list", "lists", "b")),
        countView("view_books_by_publisher", "Each publisher with how many of the year's best books it published, most first.",
                  "books", "publisher", "publisher"),
        countView("view_books_by_status", "Each reading status you have set, with how many books have it.", "books", "status", "status"),
        countView("view_books_by_ebook_access", "Each kind of e-book access Open Library reports, such as for print-disabled readers, with how many books have it.",
                  "books", "ebook_access", "ebook_access"),
        countView("view_writers_by_country", "Each country the writers are citizens of, with how many writers, most first.", "writers", "country", "country"),
        # MORE VIEWS (12 December 2026, Jamal: make sure "the 2026BookRecommendations.db [has] suitable views defined for
        # useful info"): where to get each book, its writers, and what the catalogs did not find.
        ("view_where_to_get_books", "Each book with recorded format evidence, its e-book access and library or audiobook searches.",
         "SELECT title, author, listed_formats, formats_url, formats_checked, coalesce(nullif(ebook_access, ''), '(unknown)') AS ebook_access, archive_url, library_search, librofm_search, overdrive_search "
         "FROM books ORDER BY title COLLATE NOCASE"),
        ("view_books_with_writers", "Each book with its writers and what each writer is known for.",
         "SELECT b.title, w.name AS writer, w.description, w.country FROM books b %s ORDER BY b.title COLLATE NOCASE, w.name COLLATE NOCASE"
         % viaMap("books", "written_by", "writers", "b", "w")),
        ("view_awards_by_writer", "Each writer with awards, with the awards Wikidata lists, the most decorated first.",
         "SELECT name AS writer, country, (length(awards) - length(replace(awards, char(10), '')) + 1) AS award_count, awards FROM writers "
         "WHERE coalesce(trim(awards), '') <> '' ORDER BY award_count DESC, name COLLATE NOCASE"),
        ("view_books_by_length", "Each book with its page count, longest first.",
         "SELECT title, author, genre, pages FROM books WHERE pages IS NOT NULL AND CAST(pages AS INTEGER) > 0 ORDER BY CAST(pages AS INTEGER) DESC, title COLLATE NOCASE"),
        ("view_translated_books", "Each translated book with its translator, by title.",
         "SELECT title, author, translation, publisher FROM books WHERE coalesce(trim(translation), '') <> '' ORDER BY title COLLATE NOCASE"),
        ("view_books_without_catalog_match", "Each book without a recorded Open Library match; a missing match is not evidence of unavailability.",
         "SELECT title, author, publisher FROM books WHERE coalesce(trim(open_library), '') = '' ORDER BY title COLLATE NOCASE"),
    ],

    "Beatles": [
        ("view_songs_by_band_member", "Each Beatle with the songs he wrote or co-wrote, the recordings he sang lead on, and the recordings he is credited on.",
         "SELECT p.name AS member, %s AS songs_written, %s AS lead_vocals, %s AS recordings_credited, %s AS events_named "
         "FROM people p WHERE p.role = 'Band member' ORDER BY songs_written DESC"
         % (mapCount("people", "wrote", "songs", "p"), mapCount("people", "sang_lead_on", "recordings", "p"),
            mapCount("people", "credited_on", "recordings", "p"), mapCount("people", "named_in", "events", "p"))),
        ("view_songwriting_partnerships", "Each pair of people who wrote songs together, with how many, most first: Lennon and McCartney lead.",
         "SELECT p1.name AS writer, p2.name AS partner, count(*) AS songs FROM maps a JOIN maps b ON a.tbl2 = 'songs' AND b.tbl2 = 'songs' "
         "AND a.prime2 = b.prime2 AND a.kind = 'wrote' AND b.kind = 'wrote' AND a.tbl1 = 'people' AND b.tbl1 = 'people' AND a.prime1 < b.prime1 "
         "JOIN people p1 ON p1.prime = a.prime1 JOIN people p2 ON p2.prime = b.prime1 GROUP BY a.prime1, b.prime1 ORDER BY songs DESC, writer COLLATE NOCASE"),
        ("view_solo_songs_by_writer", "Each person with how many songs they wrote alone, without a co-writer, most first.",
         "SELECT p.name AS writer, count(*) AS songs FROM people p %s WHERE (SELECT count(*) FROM maps y WHERE y.tbl2 = 'songs' AND y.prime2 = s.prime "
         "AND y.kind = 'wrote' AND y.tbl1 = 'people') = 1 GROUP BY p.person_id ORDER BY songs DESC, p.name COLLATE NOCASE" % viaMap("people", "wrote", "songs", "p", "s")),
        ("view_lead_vocals_by_singer", "Each singer with how many recordings they sang lead on and how many different songs, most first.",
         "SELECT p.name AS singer, count(*) AS recordings, count(DISTINCT r2.prime2) AS songs FROM people p %s "
         "LEFT JOIN maps r2 ON r2.tbl1 = 'recordings' AND r2.prime1 = r.prime AND r2.kind = 'records_song' "
         "GROUP BY p.person_id ORDER BY recordings DESC, p.name COLLATE NOCASE" % viaMap("people", "sang_lead_on", "recordings", "p", "r")),
        ("view_studio_credits_by_person", "Each producer and engineer with how many recordings they produced and engineered, most first.",
         "SELECT p.name AS person, p.role, %s AS produced, %s AS engineered FROM people p WHERE produced + engineered > 0 "
         "ORDER BY produced + engineered DESC, p.name COLLATE NOCASE" % (mapCount("people", "produced", "recordings", "p"), mapCount("people", "engineered", "recordings", "p"))),
        ("view_events_by_year", "Each year with its concerts, recording sessions, broadcasts, releases and milestones.",
         "SELECT substr(event_date, 1, 4) AS year, sum(category = 'Concert') AS concerts, sum(category = 'Recording session') AS sessions, "
         "sum(category = 'Broadcast') AS broadcasts, sum(category = 'Release') AS releases, sum(category = 'Milestone') AS milestones, count(*) AS events "
         "FROM events WHERE event_date IS NOT NULL GROUP BY year ORDER BY year"),
        ("view_concerts_by_country", "Each country with how many concerts the Beatles played there and the first and last date, most first.",
         "SELECT coalesce(nullif(trim(nation), ''), '(unknown)') AS country, count(*) AS concerts, min(event_date) AS first_date, max(event_date) AS last_date "
         "FROM events WHERE category = 'Concert' GROUP BY 1 ORDER BY concerts DESC, 1 COLLATE NOCASE"),
        ("view_songs_by_releases", "Each song with how many release tracks present it and on how many releases, most released first.",
         "SELECT s.title AS song, s.writer, count(*) AS tracks, count(DISTINCT t.album_id) AS releases FROM songs s "
         "JOIN maps m ON m.tbl2 = 'songs' AND m.prime2 = s.prime AND m.kind = 'presents' AND m.tbl1 = 'tracks' JOIN tracks t ON t.prime = m.prime1 "
         "GROUP BY s.song_id ORDER BY tracks DESC, s.title COLLATE NOCASE"),
        ("view_sessions_by_song", "Each song with how many recording sessions worked on it and the first and last session date, most sessions first.",
         "SELECT s.title AS song, count(*) AS sessions, min(e.event_date) AS first_session, max(e.event_date) AS last_session FROM songs s %s "
         "WHERE e.category = 'Recording session' GROUP BY s.song_id ORDER BY sessions DESC, s.title COLLATE NOCASE" % viaMap("songs", "worked_on_at", "events", "s", "e")),
        ("view_songs_without_writer", "The songs no person is linked to as writer, so the credits can be completed.",
         "SELECT s.title AS song, s.writer, s.category FROM songs s WHERE %s = 0 ORDER BY s.title COLLATE NOCASE" % mapCount("songs", "wrote", "people", "s", False)),
    ],

    "BlindCreations": [
        ("view_works_by_creator", "Each creator with how many apps, books and presentations they made, most works first.",
         "SELECT trim(coalesce(c.first_name, '') || ' ' || coalesce(c.last_name, '')) AS creator, c.roles, %s AS apps, %s AS books, %s AS presentations, "
         "%s + %s + %s AS works FROM creators c ORDER BY works DESC, c.last_name COLLATE NOCASE, c.first_name COLLATE NOCASE"
         % (mapCount("creators", "developer_of", "apps", "c"), mapCount("creators", "author_of", "books", "c"), mapCount("creators", "presenter_of", "presentations", "c"),
            mapCount("creators", "developer_of", "apps", "c"), mapCount("creators", "author_of", "books", "c"), mapCount("creators", "presenter_of", "presentations", "c"))),
        countView("view_apps_by_category", "Each category of app with how many apps it has, most first.", "apps", "category", "category"),
        countView("view_apps_by_platform", "Each platform with how many apps run on it, most first.", "apps", "platform", "platform"),
        countView("view_books_by_category", "Each category of book with how many books it has, most first.", "books", "category", "category"),
        countView("view_books_by_year", "Each year with how many books by blind authors it has, most first.", "books", "substr(year, 1, 4)", "year"),
        ("view_apps_without_creator", "The apps no creator is linked to as developer, so the link can be added.",
         "SELECT a.name AS app, a.by, a.category FROM apps a WHERE %s = 0 ORDER BY a.name COLLATE NOCASE" % mapCount("apps", "developer_of", "creators", "a", False)),
        ("view_creators_without_works", "The creators linked to no app, book or presentation.",
         "SELECT trim(coalesce(c.first_name, '') || ' ' || coalesce(c.last_name, '')) AS creator, c.roles FROM creators c "
         "WHERE NOT EXISTS (SELECT 1 FROM maps x WHERE x.tbl1 = 'creators' AND x.prime1 = c.prime) ORDER BY c.last_name COLLATE NOCASE"),
    ],

    "BlindVibeCoding": [
        ("view_records_by_workflow", "Each workflow with how many prompts, skills, files, guidelines and resources its steps use.",
         "SELECT w.title AS workflow, w.level, count(*) AS records, sum(m.tbl2 = 'prompts') AS prompts, sum(m.tbl2 = 'skills') AS skills, "
         "sum(m.tbl2 = 'configs') AS files, sum(m.tbl2 = 'guidelines') AS guidelines, sum(m.tbl2 = 'resources') AS resources FROM workflows w "
         "JOIN maps m ON m.tbl1 = 'workflows' AND m.prime1 = w.prime AND m.kind = 'uses' GROUP BY w.workflow_id ORDER BY records DESC, w.title COLLATE NOCASE"),
        ("view_skills_by_publisher", "Each publisher of skills with how many skills it has, how many are kept here in full, and their licenses, most first.",
         "SELECT publisher, count(*) AS skills, sum(coalesce(body, '') <> '') AS in_full, group_concat(DISTINCT license) AS licenses FROM skills "
         "GROUP BY publisher ORDER BY skills DESC, publisher COLLATE NOCASE"),
        countView("view_skills_by_topic", "Each subject group of skills with how many skills are in it, most first.", "skills", "topic", "topic"),
        countView("view_prompts_by_task", "Each kind of work the prompts ask for, with how many prompts and words, most first.", "prompts", "task", "task",
                  ", sum(words) AS words"),
        countView("view_resources_by_category", "Each group of resources with how many are in it, most first.", "resources", "category", "category"),
        ("view_guidelines_by_practice", "Each guideline with how many prompts and files put it into practice and how many workflows use it, most first.",
         "SELECT g.title AS guideline, g.area, (SELECT count(*) FROM maps x WHERE x.tbl2 = 'guidelines' AND x.prime2 = g.prime AND x.kind = 'applies') AS practiced, "
         "(SELECT count(*) FROM maps x WHERE x.tbl2 = 'guidelines' AND x.prime2 = g.prime AND x.kind = 'uses') AS workflows FROM guidelines g "
         "ORDER BY practiced DESC, workflows DESC, g.title COLLATE NOCASE"),
        ("view_guidelines_without_practice", "The guidelines no prompt or file puts into practice yet: room for a new prompt.",
         "SELECT g.title AS guideline, g.area, g.source FROM guidelines g WHERE NOT EXISTS (SELECT 1 FROM maps x WHERE x.tbl2 = 'guidelines' "
         "AND x.prime2 = g.prime AND x.kind = 'applies') ORDER BY g.area, g.title COLLATE NOCASE"),
    ],
    "BlindSkills": [
        ("view_lessons_by_skill", "Each skill with how many lessons teach it and their total hours, most lessons first.",
         "SELECT coalesce(nullif(trim(skill), ''), '(none)') AS skill, count(*) AS lessons, round(sum(minutes) / 60.0, 1) AS hours FROM lessons "
         "GROUP BY 1 ORDER BY lessons DESC, 1 COLLATE NOCASE"),
        ("view_lessons_by_presenter", "Each presenter with how many lessons they give and their total hours, most lessons first.",
         "SELECT coalesce(nullif(trim(presenter), ''), '(none)') AS presenter, count(*) AS lessons, round(sum(minutes) / 60.0, 1) AS hours FROM lessons "
         "GROUP BY 1 ORDER BY lessons DESC, 1 COLLATE NOCASE"),
        countView("view_lessons_by_category", "Each category with how many lessons it has, most first.", "lessons", "category", "category", ", round(sum(minutes) / 60.0, 1) AS hours"),
        countView("view_lessons_by_medium", "Each medium, such as audio or video, with how many lessons use it, most first.", "lessons", "medium", "medium"),
    ],

    "BookTrail": [
        countView("view_books_by_status", "Each reading status with how many books have it, most first.", "books", "status", "status"),
        ("view_books_read_by_year", "Each year with how many books were finished in it and their pages, latest first.",
         "SELECT substr(date_read, 1, 4) AS year, count(*) AS books, sum(CAST(pages AS INTEGER)) AS pages FROM books "
         "WHERE coalesce(date_read, '') <> '' GROUP BY year ORDER BY year DESC"),
        countView("view_books_by_author", "Each author with how many of their books are here, most first.", "books", "author", "author"),
        countView("view_books_by_genre", "Each genre with how many books it has, most first.", "books", "genre", "genre"),
        countView("view_books_by_format", "Each format, such as audio or braille, with how many books are in it, most first.", "books", "format", "format"),
    ],

    "ContactTrail": [
        ("view_contacts_by_group", "Each group with how many contacts are in it, most first.",
         "SELECT g.name AS group_name, %s AS contacts FROM groups g ORDER BY contacts DESC, g.name COLLATE NOCASE" % mapCount("groups", "in_group", "contacts", "g", False)),
        countView("view_contacts_by_state", "Each state with how many contacts live in it, most first.", "contacts", "state", "state"),
        countView("view_contacts_by_enterprise", "Each employer or organization with how many contacts work there, most first.", "contacts", "enterprise", "enterprise"),
        ("view_birthdays_by_month", "Every contact with a birthday, by month and day, so the year's birthdays read in order.",
         "SELECT substr(date_of_birth, 6, 2) AS month, substr(date_of_birth, 9, 2) AS day, trim(coalesce(first_name, '') || ' ' || coalesce(last_name, '')) AS contact "
         "FROM contacts WHERE length(coalesce(date_of_birth, '')) >= 10 ORDER BY month, day, contact COLLATE NOCASE"),
    ],

    "DescribedFilms": [
        ("view_films_by_service", "Each service with how many described films it offers and how many have a synthetic voice, most films first.",
         "SELECT service, count(DISTINCT film_id) AS films, sum(voice = 'synthetic') AS synthetic_voice FROM offers WHERE coalesce(service, '') <> '' "
         "GROUP BY service ORDER BY films DESC, service COLLATE NOCASE"),
        ("view_films_on_most_services", "Each film with how many services offer it described, most services first.",
         "SELECT f.title, substr(f.year, 1, 4) AS year, count(DISTINCT o.service) AS services, group_concat(DISTINCT o.service) AS service_names "
         "FROM films f JOIN offers o ON o.film_id = f.film_id GROUP BY f.film_id ORDER BY services DESC, f.title COLLATE NOCASE"),
        countView("view_films_by_rating", "Each rating, such as PG-13 or TV-MA, with how many described films have it, most first.", "films", "rating", "rating"),
        ("view_films_by_year", "Each year of release with how many described films it has, latest first.",
         "SELECT substr(year, 1, 4) AS year, count(*) AS films FROM films WHERE coalesce(year, '') <> '' GROUP BY 1 ORDER BY 1 DESC"),
        ("view_films_without_offers", "The films with no offer from any service, so where to watch them is unknown.",
         "SELECT f.title, substr(f.year, 1, 4) AS year, f.services FROM films f WHERE NOT EXISTS (SELECT 1 FROM offers o WHERE o.film_id = f.film_id) "
         "ORDER BY f.title COLLATE NOCASE"),
    ],

    "DisabilityEmployment": pubsViews() + [
        ("view_conditions_by_publications", "Each disability or condition with how many guides are about it and how many publications mention it, most first.",
         "SELECT c.name AS condition, c.category, %s AS about, %s AS mentions FROM conditions c ORDER BY about + mentions DESC, c.name COLLATE NOCASE"
         % (mapCount("conditions", "about", "pubs", "c", False), mapCount("conditions", "mentions", "pubs", "c", False))),
    ],

    "JobTrail": [
        countView("view_jobs_by_status", "Each status, such as applied or interviewing, with how many jobs have it, most first.", "jobs", "status", "status"),
        ("view_actions_by_job", "Each job with how many actions were taken on it, how many are done, and the latest date, most recent first.",
         "SELECT j.employer, j.title, j.status, count(a.action_id) AS actions, sum(a.done) AS done, max(a.action_date) AS latest "
         "FROM jobs j LEFT JOIN actions a ON a.job_id = j.job_id GROUP BY j.job_id ORDER BY latest DESC, j.employer COLLATE NOCASE"),
        countView("view_actions_by_kind", "Each kind of action, such as an application or interview, with how many there are and how many are done.",
                  "actions", "kind", "kind", ", sum(done) AS done"),
        ("view_actions_by_month", "Each month with how many job-search actions were taken and how many count toward a requirement, latest first.",
         "SELECT substr(action_date, 1, 7) AS month, count(*) AS actions, sum(counts) AS counted FROM actions WHERE coalesce(action_date, '') <> '' "
         "GROUP BY 1 ORDER BY 1 DESC"),
        countView("view_jobs_by_source", "Each source of job leads with how many jobs came from it, most first.", "jobs", "source", "source"),
    ],

    "LifeSkills": [
        ("view_resources_by_path", "Each learning path with how many resources it includes and their total minutes.",
         "SELECT p.title AS path, p.topic, count(*) AS resources, CAST(round(sum(r.seconds) / 60.0) AS INTEGER) AS minutes FROM paths p %s "
         "GROUP BY p.path_id ORDER BY resources DESC, p.title COLLATE NOCASE" % viaMap("paths", "includes", "resources", "p", "r")),
        countView("view_resources_by_topic", "Each topic with how many resources cover it, most first.", "resources", "topic", "topic"),
        countView("view_resources_by_format", "Each format, such as podcast or video, with how many resources are in it, most first.", "resources", "format", "format"),
        countView("view_resources_by_publisher", "Each publisher with how many resources come from it, most first.", "resources", "publisher", "publisher"),
    ],

    "MichaelJackson": [
        ("view_events_by_year", "Each year with how many events it has, by category.",
         "SELECT substr(event_date, 1, 4) AS year, count(*) AS events, group_concat(DISTINCT category) AS categories FROM events "
         "WHERE event_date IS NOT NULL GROUP BY year ORDER BY year"),
        ("view_performances_by_person", "Each person with how many events they performed at, most first.",
         "SELECT p.name AS person, p.role, count(*) AS performances, min(e.event_date) AS first_date, max(e.event_date) AS last_date FROM people p %s "
         "GROUP BY p.person_id ORDER BY performances DESC, p.name COLLATE NOCASE" % viaMap("people", "performed_at", "events", "p", "e")),
        ("view_works_by_director", "Each director with the films and videos they directed, most first.",
         "SELECT p.name AS director, count(*) AS works, group_concat(w.title, '; ') AS titles FROM people p %s "
         "GROUP BY p.person_id ORDER BY works DESC, p.name COLLATE NOCASE" % viaMap("people", "directed", "works", "p", "w")),
        countView("view_events_by_category", "Each category of event with how many there are, most first.", "events", "category", "category"),
        countView("view_events_by_place", "Each place with how many events happened there, most first.", "events", "place", "place"),
    ],

    "MusicTrail": [
        ("view_albums_by_performer", "Each performer with how many of the albums here they recorded and their best rank, most albums first.",
         "SELECT p.name AS performer, count(*) AS albums, min(a.rank) AS best_rank, min(a.year) AS first_year, max(a.year) AS last_year FROM performers p %s "
         "GROUP BY p.performer_id ORDER BY albums DESC, best_rank, p.name COLLATE NOCASE" % viaMap("performers", "recorded", "albums", "p", "a")),
        ("view_albums_by_decade", "Each decade with how many of the albums here came out in it and their average rating.",
         "SELECT (year / 10) * 10 AS decade, count(*) AS albums, round(avg(rating), 1) AS average_rating FROM albums WHERE year IS NOT NULL "
         "GROUP BY decade ORDER BY decade"),
        countView("view_albums_by_genre", "Each genre with how many albums it has, most first.", "albums", "genre", "genre", ", round(avg(rating), 1) AS average_rating"),
        countView("view_performers_by_nationality", "Each nationality with how many performers have it, most first.", "performers", "nationality", "nationality"),
        ("view_band_members_by_band", "Each band with its members, from the member_of maps.",
         "SELECT b.name AS band, count(*) AS members, group_concat(p.name, '; ') AS member_names FROM performers p %s "
         "GROUP BY b.performer_id ORDER BY members DESC, b.name COLLATE NOCASE" % viaMap("performers", "member_of", "performers", "p", "b")),
        ("view_albums_without_performer", "The albums no performer is linked to as recording them.",
         "SELECT a.name AS album, a.artist, a.year FROM albums a WHERE %s = 0 ORDER BY a.name COLLATE NOCASE" % mapCount("albums", "recorded", "performers", "a", False)),
    ],

    "NFBResolutions": resolutionsViews(),

    "RadioTrail": [
        ("view_stations_by_country", "Each country with how many stations it has and their votes and clicks, most stations first.",
         "SELECT coalesce(nullif(trim(country), ''), '(unknown)') AS country, count(*) AS stations, sum(votes) AS votes, sum(clicks) AS clicks "
         "FROM stations GROUP BY 1 ORDER BY stations DESC, 1 COLLATE NOCASE"),
        ("view_stations_by_language", "Each language with how many stations broadcast in it, most first.",
         "SELECT coalesce(nullif(trim(language), ''), '(unknown)') AS language, count(*) AS stations, sum(votes) AS votes FROM stations "
         "GROUP BY 1 ORDER BY stations DESC, 1 COLLATE NOCASE"),
        ("view_stations_by_state", "Each state or province with how many stations it has, for the countries that give one, most first.",
         "SELECT country, state, count(*) AS stations, sum(votes) AS votes FROM stations WHERE coalesce(trim(state), '') <> '' "
         "GROUP BY country, state ORDER BY stations DESC, country COLLATE NOCASE, state COLLATE NOCASE"),
        countView("view_stations_by_codec", "Each audio codec, such as MP3 or AAC, with how many stations stream in it, most first.", "stations", "codec", "codec"),
        countView("view_stations_by_format", "Each format, such as news or country music, with how many stations have it, most first.", "stations", "format", "format"),
        ("view_stations_without_stream", "The stations with no stream url, so they cannot be played from DbDo.",
         "SELECT name, country, state, homepage FROM stations WHERE coalesce(trim(stream_url), '') = '' ORDER BY name COLLATE NOCASE"),
    ],

    "RecipeTrail": [
        ("view_ingredients_by_recipes", "Each ingredient with how many recipes use it, most used first.",
         "SELECT i.name AS ingredient, i.category, %s AS recipes FROM ingredients i ORDER BY recipes DESC, i.name COLLATE NOCASE"
         % mapCount("ingredients", "uses", "recipes", "i", False)),
        ("view_recipes_by_total_time", "Every recipe from quickest to slowest, with its preparation, cooking and total minutes.",
         "SELECT name AS recipe, prep_minutes, cook_minutes, coalesce(prep_minutes, 0) + coalesce(cook_minutes, 0) AS total_minutes, servings "
         "FROM recipes ORDER BY total_minutes, name COLLATE NOCASE"),
        ("view_recipes_by_ingredient_count", "Every recipe with how many ingredients it uses, fewest first.",
         "SELECT r.name AS recipe, r.course, %s AS ingredients FROM recipes r ORDER BY ingredients, r.name COLLATE NOCASE" % mapCount("recipes", "uses", "ingredients", "r")),
        countView("view_recipes_by_cuisine", "Each cuisine with how many recipes it has and their average total minutes.", "recipes", "cuisine", "cuisine",
                  ", round(avg(coalesce(prep_minutes, 0) + coalesce(cook_minutes, 0))) AS average_minutes"),
        countView("view_recipes_by_course", "Each course, such as main or dessert, with how many recipes it has.", "recipes", "course", "course"),
    ],

    "SpeechImpact": [
        ("view_speeches_by_evidence", "Each speech with how many citations give evidence of its impact, most first.",
         "SELECT s.title AS speech, s.speaker, substr(s.date, 1, 4) AS year, s.evidence_grade, %s AS citations FROM speeches s "
         "ORDER BY citations DESC, s.title COLLATE NOCASE" % mapCount("speeches", "has_evidence", "citations", "s")),
        countView("view_speeches_by_impact_type", "Each type of impact with how many speeches had it, most first.", "speeches", "impact_type", "impact_type"),
        countView("view_citations_by_kind", "Each kind of citation, such as a news story or a law, with how many there are, most first.", "citations", "kind", "kind"),
    ],

    "TalkingBookTopics": [
        ("view_books_by_author", "Each author with how many talking books of theirs the magazine announced, most first.",
         "SELECT a.name AS author, count(*) AS books, min(a.first_issue) AS first_issue, max(a.last_issue) AS last_issue FROM authors a "
         "JOIN maps m ON m.tbl2 = 'authors' AND m.prime2 = a.prime AND m.kind = 'written_by' AND m.tbl1 = 'books' GROUP BY a.author_id ORDER BY books DESC, a.name COLLATE NOCASE"),
        ("view_books_by_narrator", "Each narrator with how many talking books they read, most first.",
         "SELECT n.name AS narrator, count(*) AS books, min(n.first_issue) AS first_issue, max(n.last_issue) AS last_issue FROM narrators n "
         "JOIN maps m ON m.tbl2 = 'narrators' AND m.prime2 = n.prime AND m.kind = 'read_by' AND m.tbl1 = 'books' GROUP BY n.narrator_id ORDER BY books DESC, n.name COLLATE NOCASE"),
        ("view_issues_by_size", "Every issue from most books announced to fewest.",
         "SELECT i.title AS issue, i.published, count(b.book_id) AS books FROM issues i JOIN books b ON b.issue_id = i.issue_id "
         "GROUP BY i.issue_id ORDER BY books DESC, i.published DESC"),
        countView("view_books_by_category", "Each category with how many talking books it has, most first.", "books", "category", "category"),
        countView("view_books_by_audience", "Each audience, such as adult or young adult, with how many talking books are for it.", "books", "audience", "audience"),
    ],

    "TechTraining": [
        ("view_presentations_by_presenter", "Each presenter with how many presentations they gave and their total hours, most first.",
         "SELECT coalesce(nullif(trim(presenter), ''), '(none)') AS presenter, count(*) AS presentations, round(sum(minutes) / 60.0, 1) AS hours "
         "FROM presentations GROUP BY 1 ORDER BY presentations DESC, 1 COLLATE NOCASE"),
        ("view_presentations_by_series", "Each series with how many presentations it has and their total hours, most first.",
         "SELECT coalesce(nullif(trim(series), ''), '(none)') AS series, count(*) AS presentations, round(sum(minutes) / 60.0, 1) AS hours "
         "FROM presentations GROUP BY 1 ORDER BY presentations DESC, 1 COLLATE NOCASE"),
        countView("view_presentations_by_category", "Each category with how many presentations it has, most first.", "presentations", "category", "category",
                  ", round(sum(minutes) / 60.0, 1) AS hours"),
        ("view_presentations_by_year", "Each year with how many presentations it has and their total hours, latest first.",
         "SELECT substr(year, 1, 4) AS year, count(*) AS presentations, round(sum(minutes) / 60.0, 1) AS hours FROM presentations "
         "WHERE coalesce(year, '') <> '' GROUP BY 1 ORDER BY 1 DESC"),
    ],

    "WCAG": wcagCriteriaViews() + [
        ("view_techniques_by_criterion", "Each success criterion with how many sufficient, advisory and failure techniques and ACT rules it has, most first.",
         "SELECT c.number, c.name, c.level, %s AS sufficient, %s AS advisory, %s AS failures, %s AS act_rules FROM criteria c "
         "ORDER BY sufficient + advisory + failures DESC, c.seq"
         % (mapCount("criteria", "sufficient_for", "techniques", "c", False), mapCount("criteria", "advisory_for", "techniques", "c", False),
            mapCount("criteria", "failure_of", "techniques", "c", False), mapCount("criteria", "tests", "act_rules", "c", False))),
        ("view_techniques_by_technology", "Each technology, such as HTML or ARIA, with how many techniques it has and how many criteria they serve.",
         "SELECT t.technology, count(DISTINCT t.technique_id) AS techniques, count(DISTINCT m.prime2) AS criteria FROM techniques t "
         "LEFT JOIN maps m ON m.tbl1 = 'techniques' AND m.prime1 = t.prime AND m.tbl2 = 'criteria' GROUP BY t.technology ORDER BY techniques DESC"),
        ("view_terms_by_criteria", "Each defined term with how many success criteria use it, most used first.",
         "SELECT d.term, %s AS criteria FROM definitions d ORDER BY criteria DESC, d.term COLLATE NOCASE" % mapCount("definitions", "uses_term", "criteria", "d", False)),
        ("view_failures_by_level", "Each level with how many failure techniques name a success criterion at that level.",
         "SELECT c.level, count(*) AS failures, count(DISTINCT c.criterion_id) AS criteria FROM criteria c "
         "JOIN maps m ON m.tbl2 = 'criteria' AND m.prime2 = c.prime AND m.kind = 'failure_of' GROUP BY c.level ORDER BY c.level"),
        ("view_criteria_by_understanding_length", "Every success criterion from the longest Understanding document to the shortest, in words.",
         "SELECT number, name, level, words FROM criteria ORDER BY words DESC, seq"),
        ("view_criteria_without_sufficient_techniques", "The success criteria with no sufficient technique linked, so meeting them rests on the criterion's own words.",
         "SELECT c.number, c.name, c.level, c.version FROM criteria c WHERE %s = 0 ORDER BY c.seq" % mapCount("criteria", "sufficient_for", "techniques", "c", False)),
    ],

    "chinook": [
        ("view_sales_by_country", "Each country with its customers, invoices, total sales and average order, highest sales first.",
         "SELECT billing_country AS country, count(DISTINCT customer_id) AS customers, count(*) AS invoices, round(sum(total), 2) AS sales, "
         "round(avg(total), 2) AS average_order FROM invoices GROUP BY billing_country ORDER BY sales DESC"),
        ("view_sales_by_genre", "Each genre with how many tracks were sold and the sales, highest first.",
         "SELECT g.name AS genre, sum(ii.quantity) AS tracks_sold, round(sum(ii.unit_price * ii.quantity), 2) AS sales FROM invoice_items ii "
         "JOIN tracks t ON t.track_id = ii.track_id JOIN genres g ON g.genre_id = t.genre_id GROUP BY g.genre_id ORDER BY sales DESC"),
        ("view_sales_by_artist", "Each artist with how many of their tracks were sold and the sales, highest first.",
         "SELECT ar.name AS artist, sum(ii.quantity) AS tracks_sold, round(sum(ii.unit_price * ii.quantity), 2) AS sales FROM invoice_items ii "
         "JOIN tracks t ON t.track_id = ii.track_id JOIN albums al ON al.album_id = t.album_id JOIN artists ar ON ar.artist_id = al.artist_id "
         "GROUP BY ar.artist_id ORDER BY sales DESC"),
        ("view_sales_by_employee", "Each support employee with their customers and those customers' total sales, highest first.",
         "SELECT e.first_name || ' ' || e.last_name AS employee, count(DISTINCT c.customer_id) AS customers, round(sum(i.total), 2) AS sales "
         "FROM employees e JOIN customers c ON c.employee_id = e.employee_id JOIN invoices i ON i.customer_id = c.customer_id GROUP BY e.employee_id ORDER BY sales DESC"),
        ("view_sales_by_customer", "Each customer with their invoices and total spent, highest first.",
         "SELECT c.first_name || ' ' || c.last_name AS customer, c.country, count(i.invoice_id) AS invoices, round(sum(i.total), 2) AS spent "
         "FROM customers c JOIN invoices i ON i.customer_id = c.customer_id GROUP BY c.customer_id ORDER BY spent DESC"),
    ],

    "OpenKnowledge": [
        countView("view_collections_by_terms", "Each kind of terms, from no conditions to choosing the open items, with how many collections ask it, most first.", "collections", "terms", "terms"),
        countView("view_collections_by_category", "Each group of collections, such as textbooks or museum collections, with how many it holds, most first.", "collections", "category", "category"),
        ("view_collections_with_no_conditions", "The collections whose material may be used any way at all, public domain or CC0, by group.",
         "SELECT title AS collection, category FROM collections WHERE terms = 'No conditions' ORDER BY category COLLATE NOCASE, title COLLATE NOCASE"),
    ],
    "northwind": [
        ("view_sales_by_category", "Each category with its products, units sold and sales after discount, highest first.",
         "SELECT c.name AS category, count(DISTINCT p.product_id) AS products, sum(d.quantity) AS units, "
         "round(sum(d.unit_price * d.quantity * (1 - coalesce(d.discount, 0))), 2) AS sales FROM order_details d "
         "JOIN products p ON p.product_id = d.product_id JOIN categories c ON c.category_id = p.category_id GROUP BY c.category_id ORDER BY sales DESC"),
        ("view_sales_by_product", "Each product with units sold and sales after discount, highest first.",
         "SELECT p.name AS product, sum(d.quantity) AS units, round(sum(d.unit_price * d.quantity * (1 - coalesce(d.discount, 0))), 2) AS sales "
         "FROM order_details d JOIN products p ON p.product_id = d.product_id GROUP BY p.product_id ORDER BY sales DESC"),
        ("view_sales_by_customer", "Each customer with their orders and sales after discount, highest first.",
         "SELECT cu.company AS customer, cu.country, count(DISTINCT o.order_id) AS orders, "
         "round(sum(d.unit_price * d.quantity * (1 - coalesce(d.discount, 0))), 2) AS sales FROM customers cu JOIN orders o ON o.customer_id = cu.customer_id "
         "JOIN order_details d ON d.order_id = o.order_id GROUP BY cu.customer_id ORDER BY sales DESC"),
        ("view_sales_by_employee", "Each employee with the orders they took and their sales after discount, highest first.",
         "SELECT e.first_name || ' ' || e.last_name AS employee, count(DISTINCT o.order_id) AS orders, "
         "round(sum(d.unit_price * d.quantity * (1 - coalesce(d.discount, 0))), 2) AS sales FROM employees e JOIN orders o ON o.employee_id = e.employee_id "
         "JOIN order_details d ON d.order_id = o.order_id GROUP BY e.employee_id ORDER BY sales DESC"),
        ("view_products_above_average_price", "The products priced above the average, most expensive first.",
         "SELECT name AS product, unit_price FROM products WHERE unit_price > (SELECT avg(unit_price) FROM products) ORDER BY unit_price DESC"),
    ],
}

# THE LAST FOUR PERSONAL DATABASES (8 December 2026), from the tables the 11:12 build logged for them.
dViews["AppHelpGuides"] = [
    ("view_articles_by_guide", "Each guide with how many articles it holds and their words, most words first.",
     "SELECT g.name AS guide, count(a.article_id) AS articles, sum(a.words) AS words FROM guides g JOIN articles a ON a.guide_id = g.guide_id "
     "GROUP BY g.guide_id ORDER BY words DESC, g.name COLLATE NOCASE"),
    ("view_guides_by_size", "Every guide from largest to smallest by words, with its articles and when it was gathered.",
     "SELECT name AS guide, title, articles, words, gathered FROM guides ORDER BY words DESC, name COLLATE NOCASE"),
    countView("view_articles_by_category", "Each category of article with how many there are and their words, most first.", "articles", "category", "category", ", sum(words) AS words"),
    ("view_longest_articles", "The 100 longest articles, with the guide each is in.",
     "SELECT title, guide, words FROM articles ORDER BY words DESC LIMIT 100"),
]
dViews["AudioVault"] = [
    countView("view_titles_by_kind", "Each kind of title with how many there are and their total hours, most first.", "titles", "kind", "kind", ", round(sum(minutes) / 60.0, 1) AS hours"),
    ("view_titles_by_decade", "Each decade with how many titles came out in it, latest first.",
     "SELECT (CAST(year AS INTEGER) / 10) * 10 AS decade, count(*) AS titles, round(sum(minutes) / 60.0, 1) AS hours FROM titles "
     "WHERE CAST(year AS INTEGER) > 0 GROUP BY decade ORDER BY decade DESC"),
    countView("view_titles_by_country", "Each country with how many titles it made, most first.", "titles", "country", "country"),
    countView("view_titles_by_director", "Each director with how many titles they directed, most first.", "titles", "director", "director", ", round(sum(minutes) / 60.0, 1) AS hours", "coalesce(trim(director), '') <> ''"),
    countView("view_titles_by_rating", "Each rating, such as PG or TV-14, with how many titles have it, most first.", "titles", "rating", "rating"),
]
dViews["DescribedTours"] = [
    ("view_recordings_by_tour", "Each tour with how many recordings it has and their minutes, most minutes first.",
     "SELECT t.title AS tour, t.place, count(r.recording_id) AS recordings, sum(r.minutes) AS minutes FROM tours t "
     "JOIN recordings r ON r.tour_id = t.tour_id GROUP BY t.tour_id ORDER BY minutes DESC, t.title COLLATE NOCASE"),
    countView("view_tours_by_place", "Each place with how many described tours it has, most first.", "tours", "place", "place", ", sum(minutes) AS minutes"),
    countView("view_tours_by_category", "Each category of tour with how many there are, most first.", "tours", "category", "category"),
    countView("view_tours_by_publisher", "Each publisher with how many tours it offers, most first.", "tours", "publisher", "publisher"),
    countView("view_tours_by_describer", "Each describer with how many tours they described, most first.", "tours", "describer", "describer", "", "coalesce(trim(describer), '') <> ''"),
]
dViews["PodcastDirectories"] = [
    ("view_episodes_by_show", "Each show with how many episodes it has, their hours, and its first and last episode dates, most episodes first.",
     "SELECT s.name AS show, count(e.episode_id) AS episodes, round(sum(e.minutes) / 60.0, 1) AS hours, min(e.published) AS first_published, "
     "max(e.published) AS last_published FROM shows s JOIN episodes e ON e.show_id = s.show_id GROUP BY s.show_id ORDER BY episodes DESC, s.name COLLATE NOCASE"),
    ("view_episodes_by_year", "Each year with how many episodes came out, from how many shows, latest first.",
     "SELECT substr(published, 1, 4) AS year, count(*) AS episodes, count(DISTINCT show_id) AS shows, round(sum(minutes) / 60.0, 1) AS hours "
     "FROM episodes WHERE coalesce(published, '') <> '' GROUP BY year ORDER BY year DESC"),
    ("view_longest_episodes", "The 100 longest episodes, with their shows.",
     "SELECT title, show, minutes, published FROM episodes WHERE minutes > 0 ORDER BY minutes DESC LIMIT 100"),
    countView("view_episodes_by_section", "Each section of the directories with how many episodes it holds, most first.", "episodes", "section", "section"),
]

for sDb in ("BrailleForum", "BrailleMonitor"): dViews[sDb] = magazineViews()
for sDb in ("AccessICT", "AmericanCivics", "ConsumerPubs", "OpenGov", "WritingGuides"): dViews[sDb] = pubsViews()
# THE BANDS (10 December 2026): RollingStones, Eagles and Doors, made by makeBand with one shape, share their views.
def bandViews():
    """A band's database (makeBand): members, writers, producers, releases by decade and concerts by year."""
    return [
        ("view_members_and_their_work", "Each member of the band with the songs they wrote or co-wrote and the recordings they are credited on.",
         "SELECT p.name AS member, p.born, p.died, %s AS songs_written, %s AS recordings_credited FROM people p WHERE p.role = 'Member' "
         "ORDER BY songs_written DESC, p.name COLLATE NOCASE" % (mapCount("people", "wrote", "songs", "p"), mapCount("people", "credited_on", "recordings", "p"))),
        ("view_songwriting_partnerships", "Each pair of people who wrote songs together, with how many, most first.",
         "SELECT p1.name AS writer, p2.name AS partner, count(*) AS songs FROM maps a JOIN maps b ON a.tbl2 = 'songs' AND b.tbl2 = 'songs' "
         "AND a.prime2 = b.prime2 AND a.kind = 'wrote' AND b.kind = 'wrote' AND a.tbl1 = 'people' AND b.tbl1 = 'people' AND a.prime1 < b.prime1 "
         "JOIN people p1 ON p1.prime = a.prime1 JOIN people p2 ON p2.prime = b.prime1 GROUP BY a.prime1, b.prime1 ORDER BY songs DESC, writer COLLATE NOCASE"),
        ("view_songs_by_writer", "Each writer with how many songs here they wrote or co-wrote, most first.",
         "SELECT p.name AS writer, count(*) AS songs, min(s.first_released) AS first_song FROM people p %s "
         "GROUP BY p.person_id ORDER BY songs DESC, p.name COLLATE NOCASE" % viaMap("people", "wrote", "songs", "p", "s")),
        ("view_releases_by_producer", "Each producer with how many releases they produced and the years they span, most first.",
         "SELECT p.name AS producer, count(*) AS releases, min(a.release_date) AS first_release, max(a.release_date) AS last_release FROM people p %s "
         "GROUP BY p.person_id ORDER BY releases DESC, p.name COLLATE NOCASE" % viaMap("people", "produced", "albums", "p", "a")),
        ("view_releases_by_decade", "Each decade with how many albums, singles and EPs came out, and how many tracks they hold.",
         "SELECT substr(release_date, 1, 3) || '0s' AS decade, count(*) AS releases, sum(kind = 'Album') AS studio_albums, sum(track_count) AS tracks "
         "FROM albums WHERE release_date IS NOT NULL GROUP BY decade ORDER BY decade"),
        ("view_concerts_by_year", "Each year with how many concerts and festivals the band played, and where the first was.",
         "SELECT substr(event_date, 1, 4) AS year, count(*) AS events, min(place) AS a_place FROM events WHERE event_date IS NOT NULL GROUP BY year ORDER BY year"),
    ]


# Tupac and VanMorrison (12 December 2026), solo careers by the same builder; a view that finds nothing, such as
# members for one person, is left out by the template check.
for sBand in ("RollingStones", "Eagles", "Doors", "Tupac", "VanMorrison"): dViews[sBand] = bandViews()
# Queen and LedZeppelin (14 December 2026) add the supplement's official videos and books to the bands' views.
for sBand in ("Queen", "LedZeppelin"):
    dViews[sBand] = bandViews() + [
        countView("view_videos_by_category", "Each kind of official video, such as music videos or live performances, with how many there are, most first.", "videos", "category", "category"),
        ("view_songs_with_official_videos", "The songs an official video presents, with how many videos each has, most first.",
         "SELECT s.title AS song, count(*) AS videos FROM songs s JOIN maps m ON m.tbl2 = 'songs' AND m.prime2 = s.prime AND m.kind = 'presents' "
         "GROUP BY s.song_id ORDER BY videos DESC, s.title COLLATE NOCASE"),
        countView("view_events_by_category", "Each kind of event, such as concerts or recording sessions, with how many there are, most first.", "events", "category", "category"),
    ]
dViews["ArtAwards"] = awardsViews("artists", "artist", "name") + [awardsGroupView("artists", "artist", "country", "artists"), awardsGroupView("artists", "artist", "medium", "artists")]
dViews["BookAwards"] = awardsViews("books", "book", "title") + [awardsGroupView("books", "book", "author", "books"), awardsGroupView("books", "book", "genre", "books")] + awardsPeopleViews("books", "book", "title")
dViews["FilmAwards"] = awardsViews("films", "film", "title") + [awardsGroupView("films", "film", "director", "films"), awardsGroupView("films", "film", "country", "films")] + awardsPeopleViews("films", "film", "title")
dViews["JournalismAwards"] = awardsViews("journalists", "journalist", "name") + [awardsGroupView("journalists", "journalist", "country", "journalists")]
dViews["MusicAwards"] = awardsViews("recordings", "recording", "title") + [awardsGroupView("recordings", "recording", "artist", "recordings"), awardsGroupView("recordings", "recording", "genre", "recordings")] + awardsPeopleViews("recordings", "recording", "title")
dViews["ScienceAwards"] = awardsViews("scientists", "scientist", "name") + [awardsGroupView("scientists", "scientist", "field", "scientists"), awardsGroupView("scientists", "scientist", "country", "scientists")]
dViews["SportsAwards"] = awardsViews("athletes", "athlete", "name") + [awardsGroupView("athletes", "athlete", "sport", "athletes"), awardsGroupView("athletes", "athlete", "country", "athletes")]
# MLB (12 December 2026, makeMLB): the leaderboards and honor rolls people look up first, each from the Lahman tables.
def careerView(sName, sDescription, sTable, sStat, sLabel, sWhere=""):
    """Players ranked by a career total of one season column, with their first and last seasons, the top 500."""
    return (sName, sDescription,
            "SELECT b.name AS player, sum(s.%s) AS %s, min(s.year) AS first_season, max(s.year) AS last_season FROM %s s "
            "JOIN ballplayers b ON b.ballplayer_id = s.ballplayer_id%s GROUP BY s.ballplayer_id HAVING sum(s.%s) > 0 "
            "ORDER BY %s DESC, b.name COLLATE NOCASE LIMIT 500" % (sStat, sLabel, sTable, (" WHERE " + sWhere) if sWhere else "", sStat, sLabel))


dViews["MLB"] = [
    careerView("view_career_home_runs", "The 500 players with the most home runs in their careers, most first.", "hitters", "home_runs", "home_runs"),
    careerView("view_career_hits", "The 500 players with the most hits in their careers, most first.", "hitters", "hits", "hits"),
    careerView("view_career_stolen_bases", "The 500 players with the most stolen bases in their careers, most first.", "hitters", "stolen_bases", "stolen_bases"),
    careerView("view_career_wins", "The 500 pitchers with the most wins in their careers, most first.", "pitchers", "wins", "wins"),
    careerView("view_career_strikeouts", "The 500 pitchers with the most strikeouts in their careers, most first.", "pitchers", "strikeouts", "strikeouts"),
    careerView("view_career_saves", "The 500 pitchers with the most saves in their careers, most first.", "pitchers", "saves", "saves"),
    ("view_season_home_runs", "The 500 most home runs anyone hit in one season, most first.",
     "SELECT player, year, team, home_runs, at_bats FROM hitters WHERE home_runs > 0 ORDER BY home_runs DESC, year LIMIT 500"),
    ("view_world_series_winners", "Every World Series, latest first, with the winner, the loser and the games.",
     "SELECT year, winner, loser, wins, losses FROM rounds WHERE round = 'WS' ORDER BY year DESC"),
    ("view_most_valuable_players", "Every Most Valuable Player award, latest first, by league.",
     "SELECT year, league, player FROM awards WHERE award = 'Most Valuable Player' AND result LIKE 'won%' ORDER BY year DESC, league"),
    ("view_hall_of_famers", "Everyone the Hall of Fame has inducted, latest first, with how they were elected.",
     "SELECT name, year, category, voted_by FROM inductees WHERE inducted = 'yes' ORDER BY year DESC, name COLLATE NOCASE"),
    ("view_franchise_records", "Each franchise with its seasons, wins, losses, pennants and World Series titles, most titles first.",
     "SELECT franchise, count(*) AS seasons, sum(wins) AS wins, sum(losses) AS losses, sum(league_champion = 'yes') AS pennants, "
     "sum(world_series_champion = 'yes') AS titles, min(year) AS first_season, max(year) AS last_season FROM teams "
     "GROUP BY franchise ORDER BY titles DESC, pennants DESC, franchise COLLATE NOCASE"),
    ("view_ballplayers_by_debut_decade", "Each decade with how many players first played in it.",
     "SELECT substr(debut, 1, 3) || '0s' AS decade, count(*) AS players FROM ballplayers WHERE debut <> '' GROUP BY 1 ORDER BY 1 DESC"),
]


# A STARTER TEMPLATE KEEPS A VIEW THAT IS EMPTY NOW. ContactTrail, JobTrail, BookTrail and RecipeTrail are filled by the
# person using them, so a view that finds nothing in the sample records (no sample contact has a birthday) still earns its
# place: it fills as they add records. In any other database, a view with no rows shows nothing and is left out.
lsStarterTemplates = ["BookTrail", "ContactTrail", "JobTrail", "RecipeTrail"]


def keepsEmpty(sRoot, sName=""):
    """True when a view is kept even when it finds no rows: any view of a starter template, and an exception view
    (_without_) anywhere, since an empty list of exceptions is good news, and the view still catches one that appears."""
    return sRoot.lower() in [s.lower() for s in lsStarterTemplates] or "_without_" in sName.lower()


def viewsFor(sRoot):
    """The views a template should carry: a list of (name, description, SELECT), or an empty list."""
    for sKey, lViews in dViews.items():
        if sKey.lower() == sRoot.lower(): return lViews
    return []


def displayName(sName):
    """A view's name as DbDo shows and says it: no view_ prefix, spaces for underscores."""
    sShown = sName[len(ViewPrefix):] if sName.lower().startswith(ViewPrefix) else sName
    return sShown.replace("_", " ")



# ---------------------------------------------------------------- the list of views in the user guide

sDocBegin = "<!-- views list begins: written by scripts\\templateViews.py --doc; edit there, not here -->"
sDocEnd = "<!-- views list ends -->"


def publicDatabases(sProject):
    """The databases configs\\Library.inix names: the ones the guide may name. A personal database is never in it."""
    import re
    sPath = os.path.join(sProject, "configs", "Library.inix")
    if not os.path.isfile(sPath): return []
    return re.findall(r"(?m)^\[([^\]]+)\]\s*$", open(sPath, encoding="utf-8-sig").read())


def docSection(sProject):
    """THE VIEWS ARE LISTED FOR THE READER (8 December 2026, Jamal: "somewhere the available views must be summarized for
    the user"). Each public template's views as its database holds them after the build -- a view the build left out is
    not listed -- with the sentence each says in Open View, alphabetical by database, as DbDo shows and says the names;
    then its reports and its scripts, statistics and graphics examples among them."""
    import sqlite3
    lsOut = [sDocBegin, ""]
    for sDb in sorted(publicDatabases(sProject), key=str.lower):
        sPath = os.path.join(sProject, "templates", sDb, sDb + ".db")
        if not os.path.isfile(sPath): continue
        try:
            oDb = sqlite3.connect("file:" + sPath.replace("\\", "/") + "?mode=ro", uri=True)
            lRows = oDb.execute("SELECT v.name, coalesce((SELECT d.descrip FROM defs d WHERE d.tbl = v.name AND coalesce(d.fld, '') = '' "
                                "AND coalesce(d.val, '') = '' LIMIT 1), '') FROM sqlite_master v WHERE v.type = 'view' AND lower(v.name) LIKE ?",
                                (ViewPrefix + "%",)).fetchall()
            oDb.close()
        except Exception:
            continue
        if not lRows: continue
        lRows.sort(key=lambda t: displayName(t[0]).lower())
        lsOut.append("**%s** (%d %s):" % (sDb, len(lRows), "view" if len(lRows) == 1 else "views"))
        lsOut.append("")
        for sName, sDescription in lRows: lsOut.append("- **%s** -- %s" % (displayName(sName), sDescription))
        # WHAT ELSE IT CARRIES (8 December 2026): its reports, for Run Report, and its scripts, for Invoke Script --
        # among them the statistics and graphics examples scripts\templateExtras writes -- so the list shows each
        # database as the package it is.
        sFolder = os.path.dirname(sPath)
        lsReports = []
        # REPORT FILES (11 December 2026): each Report-<Name>.md is a report, heard by its name as Run Report lists it.
        lsReports = sorted((os.path.splitext(f)[0][len("Report-"):].replace("-", " ") for f in os.listdir(sFolder)
                            if f.lower().startswith("report-") and f.lower().endswith(".md")), key=str.lower)
        sReport = os.path.join(sFolder, "report.inix")
        if not lsReports and os.path.isfile(sReport):
            import re
            lsReports = [m.replace("_", " ") for m in re.findall(r"(?m)^\[([^\]]+)\]\s*$", open(sReport, encoding="utf-8-sig", errors="replace").read()) if m.lower() != "global"]
        lsScripts = sorted((os.path.splitext(f)[0].replace("-", " ") for f in os.listdir(sFolder) if f.lower().endswith((".sql", ".dbdo", ".js"))), key=str.lower)
        if lsReports: lsOut.append("- Reports, for Run Report (Alt+Shift+R): " + ", ".join(lsReports) + ".")
        if lsScripts: lsOut.append("- Scripts, for Invoke Script (Alt+V): " + ", ".join(lsScripts) + ".")
        lsOut.append("")
    lsOut.append(sDocEnd)
    return "\n".join(lsOut)


def writeDoc(sProject):
    """Rewrites the list between the markers in help\\DbDo.md; says whether it changed. Exit code 0, or 1 on a problem."""
    sGuide = os.path.join(sProject, "help", "DbDo.md")
    raw = open(sGuide, "rb").read()
    bCrlf = b"\r\n" in raw
    sText = raw.decode("utf-8-sig").replace("\r\n", "\n")
    if sDocBegin not in sText or sDocEnd not in sText:
        print("templateViews --doc: help\\DbDo.md has no views markers, so the list was not written.")
        return 1
    iStart, iEnd = sText.index(sDocBegin), sText.index(sDocEnd) + len(sDocEnd)
    sNew = sText[:iStart] + docSection(sProject) + sText[iEnd:]
    if sNew == sText:
        print("templateViews --doc: the list of views in the user guide is current.")
        return 0
    open(sGuide, "wb").write(b"\xef\xbb\xbf" + (sNew.replace("\n", "\r\n") if bCrlf else sNew).encode("utf-8"))
    print("templateViews --doc: the list of views in the user guide was brought up to date.")
    return 0


if __name__ == "__main__":
    import sys
    if "--doc" in sys.argv: sys.exit(writeDoc(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    print("templateViews.py names the views each template carries. --doc rewrites the list in help\\DbDo.md.")
