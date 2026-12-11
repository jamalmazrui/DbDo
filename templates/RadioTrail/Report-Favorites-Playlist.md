---
table: stations
filter: status = 'favorite'
sort: name
description: A playlist any player opens.
output: m3u
---
#EXTM3U

{{#each records}}
#EXTINF:-1,{{name}}
{{stream_url}}
{{/each}}
