-- Transcripts.sql -- presentations whose words you can read.
--
-- Those with a transcript here first, in transcript, where transcript_source
-- says whether it came from a page or from captions; then those whose
-- resources only link a transcript on the web.

SELECT title, transcript_source, medium, source
FROM presentations
WHERE transcript IS NOT NULL OR resources LIKE '%[Transcript]%'
ORDER BY transcript IS NULL, title;
