"""harvestBeatles.py -- reads the facts in makeBeatles' cached pages: titles, dates, credits, catalogue numbers,
places, track lists and links, never a source's writing.

Written by another Claude session and run there on pages fetched elsewhere (3 December 2026); makeBeatles now fetches
the pages on this computer and calls Collection's steps in the order main() below does. main() still works alone:
harvestBeatles <cache folder> <snapshot.json> <url list.json>...
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import urljoin, unquote
from lxml import html

sBible = "https://www.beatlesbible.com"
sWiki = "https://en.wikipedia.org"
sOfficial = "https://www.thebeatles.com"
sSongList = sWiki + "/wiki/List_of_songs_recorded_by_the_Beatles"
sConcertList = sWiki + "/wiki/List_of_the_Beatles%27_live_performances"
rDayUrl = re.compile(r"/(\d{4})/(\d{2})/(\d{2})/[^/#?]+/?$")
rYear = re.compile(r"\b(?:18|19|20)\d{2}\b")
dAliases = {"lennon":"John Lennon", "mccartney":"Paul McCartney", "harrison":"George Harrison",
            "starr":"Ringo Starr", "starkey":"Ringo Starr", "richardstarkey":"Ringo Starr",
            "richardstarkeyjr":"Ringo Starr", "ringostarr":"Ringo Starr"}
dCoreRoles = {"John Lennon":"Band member", "Paul McCartney":"Band member", "George Harrison":"Band member",
              "Ringo Starr":"Band member", "Pete Best":"Early member", "Stuart Sutcliffe":"Early member",
              "Brian Epstein":"Manager", "George Martin":"Producer", "Geoff Emerick":"Engineer",
              "Phil McDonald":"Engineer", "Norman Smith":"Engineer", "Ken Scott":"Engineer",
              "Glyn Johns":"Engineer and producer", "Phil Spector":"Producer", "Billy Preston":"Guest musician",
              "Andy White":"Session drummer", "Jimmie Nicol":"Tour substitute", "Neil Aspinall":"Road manager",
              "Mal Evans":"Road manager", "Derek Taylor":"Press officer", "Brian Jones":"Guest musician"}

def clean(sText):
    return " ".join(sText.split()).strip()

def key(sText):
    return "".join(c for c in unicodedata.normalize("NFKD", sText.casefold()) if c.isalnum())

def title(sText):
    return clean(sText).strip('“”"‘’').strip()

def words(oNode):
    return clean(oNode.text_content())

def cells(oNode):
    lsParts = []
    for v in oNode.xpath(".//text()[not(ancestor::sup) and not(ancestor::style)]"):
        sPart = clean(str(v))
        if sPart:
            lsParts.append(sPart)
    return clean(" ".join(lsParts))

def infoLines(oNode):
    sHtml = html.tostring(oNode, encoding="unicode")
    return [words(html.fragment_fromstring(x, create_parent="div"))
            for x in re.split(r"<br\s*/?>", sHtml, flags=re.I)]

def date(sText):
    sText = clean(sText)
    for sPattern in ("%d %B %Y", "%d %b %Y", "%B %Y", "%b %Y", "%Y"):
        try:
            oDate = datetime.strptime(sText, sPattern)
            return oDate.strftime("%Y-%m-%d" if "%d" in sPattern else "%Y-%m" if "%B" in sPattern or "%b" in sPattern else "%Y")
        except ValueError:
            continue
    return ""

def dayFromUrl(sUrl):
    oMatch = rDayUrl.search(sUrl)
    return "-".join(oMatch.groups()) if oMatch else ""

def anchors(oNode, sBase):
    return [(title(words(a)), urljoin(sBase, a.get("href"))) for a in oNode.xpath(".//a[@href and not(ancestor::sup)]")
            if words(a) and not a.get("href").startswith("#")]

def expanded(oTable):
    """Expand both spans so dates, catalogue titles and carried credits stay aligned."""
    dSpan = {}
    for n, oRow in enumerate(oTable.xpath(".//tr")):
        dRow = {}
        for iCol, (iEnd, oCell) in list(dSpan.items()):
            if iEnd >= n:
                dRow[iCol] = oCell
        iCol = 0
        for oCell in oRow.xpath("./td|./th"):
            while iCol in dRow:
                iCol += 1
            for i in range(max(1, int(oCell.get("colspan", 1)))):
                dRow[iCol+i] = oCell
                if int(oCell.get("rowspan", 1)) > 1:
                    dSpan[iCol+i] = (n+int(oCell.get("rowspan"))-1, oCell)
            iCol += max(1, int(oCell.get("colspan", 1)))
        yield [dRow[i] for i in sorted(dRow)]

class Collection:
    def __init__(self, oCache, dUrls):
        self.oCache = oCache
        self.dUrls = dUrls
        self.dTables = defaultdict(dict)
        self.dMaps = {}
        self.dPageCounts = Counter()
        self.dMerged = Counter()

    def read(self, sName):
        oPath = self.oCache / (sName + ".html")
        if oPath.is_file():
            self.dPageCounts[sName.split("_")[0]] += 1
            return html.parse(str(oPath), parser=html.HTMLParser(encoding="utf-8"))
        return None

    def add(self, sTable, sKey, **dValues):
        dRows = self.dTables[sTable]
        dRow = dRows.setdefault(sKey, {})
        if dRow:
            self.dMerged[sTable] += 1
        for sField, v in dValues.items():
            if v not in (None, "") and not dRow.get(sField):
                dRow[sField] = v
        return sKey

    def relate(self, sTable1, sKey1, sKind, sTable2, sKey2, sUrl="", sDetail=""):
        self.dMaps.setdefault((sTable1,sKey1,sKind,sTable2,sKey2),(sUrl,sDetail))

    def person(self, sName, sRole="", sUrl=""):
        sName = clean(sName.strip(" ,;"))
        sName = dAliases.get(key(sName),sName)
        sRole = dCoreRoles.get(sName,sRole)
        sName = {"David Mason and three others":"David Mason", "Richard Penniman":"Little Richard",
                 "Richard Drapkin":"Richie Barrett", "Charles Calhoun":"Jesse Stone"}.get(sName,sName)
        if sName in {"CBS","Nippon TV","Holland–Dozier–Holland","Felice BryantBoudleaux Bryant","Jerry LeiberMike Stoller"}:
            return ""
        if not sName or len(sName) > 85 or key(sName) in ("instrumental","none","unknown","thebeatles","various","variousartists"):
            return ""
        lsName = sName.split()
        iLast = 2 if len(lsName)>2 and lsName[-2].lower() in ("de","van","von","du") else 1
        sFirst = lsName[0]
        sLast = " ".join(lsName[-iLast:]) if len(lsName)>1 else ""
        sMiddle = " ".join(lsName[1:-iLast])
        return self.add("people",key(sName),first_name=sFirst,middle_name=sMiddle,last_name=sLast,role=sRole,
                        name=sName,url=sUrl,tags=sRole,notes=f"## Beatles connection\n\nListed as {sRole.lower() or 'an associate'} in the linked material or a related credit.")
 
    def song(self, sTitle, sUrl="", **dFields):
        return self.add("songs",key(sTitle),title=sTitle,url=sUrl,**dFields)

    def event(self, sTitle, sDate, sKind, sUrl, **dFields):
        return self.add("events",sUrl if dayFromUrl(sUrl) else "\t".join((sDate,key(sTitle),dFields.get("place",""),dFields.get("nation",""))),
                        title=sTitle,event_date=sDate,category=sKind,url=sUrl,**dFields)

    def seedPeople(self):
        oDoc = self.read("bibpeople")
        for sName,sRole in dCoreRoles.items():
            sUrl = next((u for n,u in anchors(oDoc.getroot(),sBible) if n==sName and re.fullmatch(sBible+r"/people/[^/]+/",u)), "")
            self.person(sName,sRole,sUrl or (sWiki+"/wiki/"+sName.replace(" ","_")))
        for sName,sUrl in anchors(oDoc.getroot(),sBible):
            if re.fullmatch(sBible+r"/people/[^/]+/",sUrl) and sName not in ("The Beatles","Songs","Biography"):
                if len(sName.split())>=2:
                    self.person(sName.split(" (")[0],"Documented associate",sUrl)

    def wikiSongs(self):
        oDoc = self.read("songs")
        for iTable,oTable in enumerate(oDoc.xpath('//table[contains(@class,"wikitable")]')):
            lsRows=list(expanded(oTable))
            if len(lsRows)<20:
                continue
            for lsCells in lsRows[1:]:
                if len(lsCells) not in (3,6,7) or lsCells[0].tag not in ("td","th"):
                    continue
                sTitle=title(cells(lsCells[0]))
                if not sTitle or sTitle.lower() in ("song","title"):
                    continue
                lLinks=anchors(lsCells[0],sWiki)
                sPage=lLinks[0][1] if lLinks else sSongList
                sKind={1:"Core catalogue",3:"Archive release",5:"Film or documentary",6:"Unreleased entry"}.get(iTable,"Archive listing")
                sWriter=cells(lsCells[2]).rstrip(" †‡#") if len(lsCells)>3 else ""
                sVoice=cells(lsCells[3]).rstrip(" †‡#") if len(lsCells)>3 else ""
                sRelease=cells(lsCells[1]) if len(lsCells)>3 else ""
                sYear=cells(lsCells[4] if len(lsCells)>3 else lsCells[1])
                sRecorded=sYear if len(lsCells)==7 or len(lsCells)==3 else ""
                sReleased=cells(lsCells[5]) if len(lsCells)==7 else sYear if len(lsCells)==6 else ""
                sSong=self.song(sTitle,sPage,writer=sWriter,lead_vocal=sVoice,category=sKind,tags=sKind,
                                notes=f"## Catalogue\n\n- Source: [Song catalogue]({sSongList})\n- Coverage: {sKind}")
                sVariant=sRelease or sKind
                sRec="\t".join((sSong,key(sVariant),sRecorded,sReleased,sKind))
                self.add("recordings",sRec,title=sTitle,version=sVariant,category=sKind,recorded=sRecorded,released=sReleased,
                         source="Wikipedia song catalogue",url=sPage,tags=sKind,notes="## Catalogue entry\n\nRelease or appearance: "+sVariant+
                         "\n\nThis source can group takes or mixes under one entry.\n\n[Source catalogue]("+sSongList+")")
                self.relate("recordings",sRec,"records_song","songs",sSong,sSongList)
                if "Lennon–McCartney" in sWriter or "Lennon-McCartney" in sWriter:
                    lsWriters=[("John Lennon",""),("Paul McCartney","")]
                else:
                    lsWriters=anchors(lsCells[2],sWiki) if len(lsCells)>3 else []
                    if sWriter and all(key(x) in dAliases or x=="Ono" for x in sWriter.split()):
                        lsWriters=[("Yoko Ono" if x=="Ono" else dAliases[key(x)],"") for x in sWriter.split()]
                    elif sWriter=="Holland–Dozier–Holland":
                        lsWriters=[(x,"") for x in ("Brian Holland","Lamont Dozier","Eddie Holland")]
                    if not lsWriters and (key(sWriter) in dAliases or
                                          (re.fullmatch(r"[A-Z][\w.’'-]+(?: [A-Z][\w.’'-]+){1,3}",sWriter) and sWriter!="Traditional")):
                        lsWriters=[(sWriter,"")]
                for sName,sLink in lsWriters:
                    sPerson=self.person(sName,"Songwriter",sLink)
                    if sPerson:self.relate("people",sPerson,"wrote","songs",sSong,sSongList,sWriter)
                for sName in re.split(r"[,/&]|\band\b",sVoice):
                    sName=clean(sName)
                    if key(sName) not in dAliases:
                        continue
                    sPerson=self.person(sName,"Lead vocal")
                    self.relate("people",sPerson,"sang_lead_on","recordings",sRec,sSongList,sVoice)

    def history(self):
        for oPath in sorted(self.oCache.glob("*.html")):
            sName=oPath.stem
            if sName!="bibletimeline" and not sName.startswith(("bible_year_","yearpage_")):
                continue
            oDoc=self.read(sName)
            lsLinks=(oDoc.xpath('//article//h2/a[@rel="bookmark"]') if sName!="bibletimeline" else
                     oDoc.xpath('//div[@itemprop="text"]//a[@href]'))
            for oLink in lsLinks:
                sUrl=urljoin(sBible,oLink.get("href"))
                sDate=dayFromUrl(sUrl)
                sTitle=words(oLink)
                if sDate and sTitle:
                    self.bibleEvent(sTitle,sDate,sUrl)

    def bibleEvent(self,sTitle,sDate,sUrl):
        sSlug=sUrl.rstrip("/").rsplit("/",1)[-1]
        sKind=("Recording session" if re.match(r"(recording|mixing|editing|mono|stereo|overdub)",sSlug) else
               "Concert" if re.match(r"(live-|quarrymen-live)",sSlug) else
               "Broadcast" if re.match(r"(radio|television|tv-|bbc-)",sSlug) else
               "Release" if re.match(r"(uk-|us-|lp-|single-)",sSlug) else "Milestone")
        return self.event(sTitle,sDate,sKind,sUrl,source="The Beatles Bible",tags=sKind,
                          notes=f"## Timeline source\n\n- Date: {sDate}\n- Source: [The Beatles Bible]({sUrl})")

    def live(self):
        oDoc=self.read("concerts")
        for oTable in oDoc.xpath('//table[contains(@class,"wikitable")]'):
            sSection=oTable.xpath("string(preceding::*[(self::h2 or self::h3) and @id][1]/@id)")
            for lsCells in list(expanded(oTable))[1:]:
                if len(lsCells)<4 or len({id(x) for x in lsCells[:4]})<4:
                    continue
                sOriginal,sPlace,sNation,sVenue=[cells(x) for x in lsCells[:4]]
                sDate=date(re.sub(r" \(.*?\)$","",sOriginal))
                if not sVenue or not (sDate or rYear.search(sOriginal)):
                    continue
                sUrl=sConcertList+("#"+sSection if sSection else "")
                self.event("Live at "+sVenue,sDate or sOriginal,"Concert",sUrl,place=sPlace,nation=sNation,venue=sVenue,
                           source="Wikipedia live performances",tags="Concert\n"+sNation,
                           notes="## Concert register\n\n- Source date: "+sOriginal+"\n- Location: "+sVenue+", "+sPlace+", "+sNation+
                           "\n\nThe separate Beatles Bible timeline can describe the same appearance.")
 
    def bibleSongs(self):
        oSongIndex=self.read("biblesongs")
        dSongNames={u:n for n,u in anchors(oSongIndex.getroot(),sBible) if re.fullmatch(sBible+r"/songs/[a-z0-9-]+/",u)}
        for oPath in sorted(self.oCache.glob("song_*.html")):
            sUrl=self.dUrls[oPath.stem]
            oDoc=self.read(oPath.stem)
            sTitle=clean(oDoc.xpath("string(//article//h1[1])")) or dSongNames.get(sUrl,"")
            if not sTitle:
                continue
            sSong=self.song(sTitle,sUrl)
            dSong=self.dTables["songs"][sSong]
            if dSong["url"]!=sUrl:
                dSong["notes"]=dSong.get("notes","## Catalogue")+"\n\n[Song, sessions and credits on The Beatles Bible]("+sUrl+")"
            lsIntro=oDoc.xpath('//div[@itemprop="text"]/p[position()<=4]')
            sRec="\t".join((sSong,"bible","profile"))
            dFacts={}
            for oPara in lsIntro:
                for sLine in infoLines(oPara):
                    oMatch=re.match(r"^(Written by|Recorded|Producer[s]?|Engineer[s]?|Released):\s*(.*)$",sLine,re.I)
                    if oMatch and oMatch[2]:
                        dFacts[oMatch[1].lower()]=oMatch[2]
            if not dSong.get("writer") and dFacts.get("written by"):
                dSong["writer"]=dFacts["written by"]
            lsDates=[]
            for oPara in lsIntro:
                for sLinkTitle,sLink in anchors(oPara,sBible):
                    sDate=dayFromUrl(sLink)
                    if not sDate or not re.search(r"/(?:recording|mixing|editing|overdub)",sLink):
                        continue
                    lsDates.append(sDate)
                    sEvent=sLink
                    if sEvent not in self.dTables["events"]:
                        sEvent=self.bibleEvent("Session for "+sTitle,sDate,sLink)
                    self.relate("songs",sSong,"worked_on_at","events",sEvent,sUrl)
            lsPersonnel=[]
            for oHeading in oDoc.xpath('//*[starts-with(@id,"Personnel")]/parent::h2'):
                oPara=oHeading.getnext()
                while oPara is not None and oPara.tag in ("p","ul","ol") and len(lsPersonnel)<60:
                    lsLines=infoLines(oPara) if oPara.tag=="p" else [words(x) for x in oPara.xpath("./li")]
                    for sLine in lsLines:
                        if re.fullmatch(r"[\w .,’'()\-–]{2,70}:\s*[^.!?]{2,170}",sLine):
                            lsPersonnel.append(sLine)
                    if not lsPersonnel or not any(":" in x for x in lsLines):
                        break
                    oPara=oPara.getnext()
            if dFacts or lsPersonnel or lsDates:
                self.add("recordings",sRec,title=sTitle,version="Song profile credits",category="Session overview",
                         recorded=min(lsDates) if lsDates else "",source="The Beatles Bible",url=sUrl,tags="Session overview",
                         notes="## Recording and personnel\n\n"+ "\n".join(f"- {sLabel.title()}: {sValue}" for sLabel,sValue in dFacts.items())+
                         ("\n\n### Personnel\n\n"+"\n".join("- "+x for x in lsPersonnel) if lsPersonnel else "")+
                         "\n\nA source-level overview. Credits can cover more than one date or version.")
                self.relate("recordings",sRec,"records_song","songs",sSong,sUrl)
                for sLabel,sRole,sKind in (("producer","Producer","produced"),("engineer","Engineer","engineered")):
                    sPeople=dFacts.get(sLabel,dFacts.get(sLabel+"s",""))
                    for sName in re.split(r",|;|\band\b",sPeople):
                        sName=clean(sName)
                        if not re.fullmatch(r"[A-Z][\w.’'-]+(?: [A-Z][\w.’'-]+){1,3}",sName):
                            continue
                        sPerson=self.person(sName,sRole,sUrl)
                        if sPerson:self.relate("people",sPerson,sKind,"recordings",sRec,sUrl,sRole)
                for sCredit in lsPersonnel:
                    sName,sRole=sCredit.split(":",1)
                    if not re.fullmatch(r"[\w.'’ -]+",sName) or len(sName.split())<2:
                        continue
                    sPerson=self.person(sName,"Recording personnel",sUrl)
                    if sPerson:self.relate("people",sPerson,"credited_on","recordings",sRec,sUrl,clean(sRole))
            for oFrame in oDoc.xpath('//article//iframe[@title]')[:1]:
                sEmbed=oFrame.get("data-litespeed-src") or oFrame.get("src") or ""
                oMatch=re.search(r"youtube(?:-nocookie)?\.com/embed/([-_\w]{11})",sEmbed)
                if oMatch:
                    self.video(oMatch[1],sSong,sUrl)

    def video(self,sId,sSong,sEvidence):
        oPath=self.oCache/("oembed_"+sId+".html")
        if not oPath.is_file():
            return
        dMedia=json.loads(oPath.read_text(encoding="utf-8"))
        sChannel=dMedia.get("author_name","")
        if key(sChannel) not in ("thebeatles","thebeatlestopic"):
            return
        sUrl="https://www.youtube.com/watch?v="+sId
        sTitle=clean(dMedia.get("title",""))
        if not sTitle:return
        self.add("videos",sId,title=sTitle,category="Official video or audio",publisher=sChannel,stream_url=sUrl,url=sUrl,
                 tags="YouTube\nOfficial channel",notes=f"## Playback\n\n- Publisher: {sChannel}\n- Metadata: [YouTube]({sUrl})\n- Reference: [Source]({sEvidence})")
        if sSong:self.relate("videos",sId,"presents","songs",sSong,sEvidence)

    def track(self,sAlbum,sTitle,sDisc,iPos,sUrl,sDuration="",sSongTitle="",sVersion=""):
        sAlbumTitle=self.dTables["albums"][sAlbum]["title"]
        sTrack="\t".join((sAlbum,sDisc,str(iPos)))
        sSong=self.song(sSongTitle or sTitle)
        oDuration=re.fullmatch(r"(\d+):(\d\d)",sDuration)
        iSeconds=int(oDuration[1])*60+int(oDuration[2]) if oDuration else None
        self.add("tracks",sTrack,title=sTitle,release=sAlbumTitle,medium_part=sDisc,position=iPos,duration_seconds=iSeconds,album=sAlbum,
                 url=sUrl,tags=self.dTables["albums"][sAlbum]["category"],notes="## Track listing\n\n- Release: "+sAlbumTitle+
                 f"\n- Part: {sDisc}\n- Position: {iPos}"+("\n- Published length: "+sDuration if sDuration else ""))
        self.relate("tracks",sTrack,"presents","songs",sSong,sUrl)
        if sVersion and re.search(r"(?i)\b(take[s]?|mix|demo|rehearsal|mono|stereo|live|BBC|outtake|undubbed)\b",sVersion):
            sBase=self.dTables["songs"][sSong]["title"]
            sRec="\t".join((sSong,key(sVersion),key(sAlbumTitle),"documented variant"))
            self.add("recordings",sRec,title=sBase,version=sVersion,category="Documented variant",
                     source="Published track listing",url=sUrl,tags="Documented variant",
                     notes=f"## Release version\n\n- Release: {sAlbumTitle}\n- Published version: {sVersion}")
            self.relate("recordings",sRec,"records_song","songs",sSong,sUrl)
            self.relate("tracks",sTrack,"contains_recording","recordings",sRec,sUrl)

    def countryReleases(self):
        for oPath in sorted(self.oCache.glob("disc_*.html")):
            sUrl=self.dUrls[oPath.stem]
            oDoc=self.read(oPath.stem)
            sNation=clean(oDoc.xpath("string(//article//h1[1])"))
            sNation=re.sub(r"^(?:The Beatles[’']?\s*)?Discography\s*(?:by country)?\s*[:–-]?\s*","",sNation,flags=re.I)
            if not sNation or "Beatles" in sNation:sNation=oPath.stem[5:].replace("-"," ").title()
            if sNation.casefold()=="united states of america":sNation="United States"
            for oGrid in oDoc.xpath('//div[@class="discography-grid"]'):
                lsCards=oGrid.xpath('./div[@class="discography-card"]')
                sType=clean(oGrid.xpath("string(preceding::h2[1])"))
                if not sType or len(sType)>45:sType="Discography"
                for i in range(0,len(lsCards)-2,3):
                    oDetail,oTracks,_=lsCards[i:i+3]
                    sTitle=title(clean(oDetail.xpath("string(.//strong[1])")))
                    if not sTitle:continue
                    lsInfo=[s for s in infoLines(oDetail) if s]
                    sDate=""
                    for sLine in lsInfo[1:]:
                        sDate=date(sLine)
                        if sDate:break
                    lLinks=anchors(oDetail,sBible)
                    sPage=next((u for _,u in lLinks if dayFromUrl(u)),sUrl)
                    sRef=next((u for _,u in lLinks if "/albums/" in u),"")
                    sLabel="; ".join(s for s in lsInfo[1:] if not date(s))[:550]
                    sAlbum="\t".join((key(sTitle),sNation,sDate,key(sLabel),sType))
                    self.add("albums",sAlbum,title=sTitle,market=sNation,release_date=sDate,catalogue=sLabel,category=sType,source="The Beatles Bible",
                             url=sPage,tags=sType+"\n"+sNation,
                             notes="## Edition\n\n- Catalogue: "+(sLabel or "Unspecified")+"\n- Source: [Country discography]("+sUrl+")"+
                             ("\n- [Album history]("+sRef+")" if sRef else ""))
                    lsTracks=anchors(oTracks,sBible)
                    for iPos,(sSongTitle,sSongUrl) in enumerate(lsTracks,1):
                        if "/songs/" not in sSongUrl:continue
                        self.track(sAlbum,sSongTitle,"Listed sequence",iPos,sSongUrl)

    def officialAlbums(self):
        oDoc=self.read("offalbums")
        for oCard in oDoc.xpath('//div[contains(@class,"standard-views-grid-item")]'):
            lsLink=oCard.xpath('.//div[@class="title"]//a[@href]')
            if not lsLink:continue
            oLink=lsLink[0]
            sTitle=words(oLink)
            sUrl=urljoin(sOfficial,oLink.get("href"))
            sDate=date(clean(oCard.xpath('string(.//div[@class="pre-title"])')))
            sMarket="Official catalogue"
            sAlbum="\t".join((key(sTitle),sMarket,sDate,"","Official listing"))
            oPage=self.read("album_"+sUrl.rsplit("/",1)[-1])
            lsStream=oPage.xpath('//main//a[contains(@href,"lnk.to") and contains(translate(.,"stream","STREAM"),"STREAM")]/@href') if oPage is not None else []
            self.add("albums",sAlbum,title=sTitle,market=sMarket,release_date=sDate,category="Official listing",url=sUrl,
                     source="The Beatles official site",tags="Official catalogue",
                     notes="## Official catalogue\n\n[Album page]("+sUrl+")"+
                     ("\n\n[Open the official listening options]("+lsStream[0]+")" if lsStream else ""))
  
    def wikiTracks(self):
        for oPath in sorted(self.oCache.glob("wiki_album_*.html")):
            sUrl=self.dUrls[oPath.stem]
            oDoc=self.read(oPath.stem)
            sTitle=clean(oDoc.xpath('string(//meta[@property="og:title"]/@content)')).removesuffix(" - Wikipedia")
            sTitle=sTitle or clean(oDoc.xpath("string(//title)")).removesuffix(" - Wikipedia")
            sTitle=re.sub(r" \((?:Beatles |the Beatles )?(?:album|soundtrack)\)$","",sTitle)
            if not sTitle or not oDoc.xpath('//table[contains(@class,"tracklist")]'):continue
            iPage=int(oPath.stem.rsplit("_",1)[-1])
            sMarket="United States" if 25<=iPage<=31 else "United Kingdom" if iPage<13 else "Catalogue reference"
            lsPotential=[k for k,v in self.dTables["albums"].items() if key(v["title"])==key(sTitle) and v.get("market")==sMarket]
            if lsPotential:
                sAlbum=lsPotential[0]
            else:
                sAlbum="\t".join((key(sTitle),sMarket,"","","Track listing reference"))
                self.add("albums",sAlbum,title=sTitle,market=sMarket,category="Track listing reference",source="Wikipedia",url=sUrl,
                         tags="Track listing",notes="## Edition reference\n\n[Track listing and credits]("+sUrl+")")
            for iTable,oTable in enumerate(oDoc.xpath('//table[contains(@class,"tracklist")]'),1):
                sPart=cells(oTable.xpath("./caption")[0]) if oTable.xpath("./caption") else f"List {iTable}"
                sPart=sPart+" ("+str(iTable)+")"
                for lsCells in list(expanded(oTable))[1:]:
                    if len(lsCells)<2:continue
                    oPos=re.fullmatch(r"(\d+)\.",cells(lsCells[0]))
                    sCell=cells(lsCells[1])
                    oQuoted=re.match(r'^["“](.+?)["”]\s*(.*)$',sCell)
                    sSong=title(oQuoted[1] if oQuoted else sCell)
                    sVersion=clean(oQuoted[2]) if oQuoted else ""
                    oVersion=re.match(r"^(.*?)\s+\(([^()]*(?i:mix|take|demo|rehearsal|live|mono|stereo|outtake)[^()]*)\)$",sSong)
                    if oVersion:
                        sSong,sVersion=oVersion[1],oVersion[2]+(" "+sVersion if sVersion else "")
                    if oPos and sSong and len(sSong)<145 and not sSong.startswith("Sometimes I'd borrow"):
                        sLength=next((cells(x) for x in lsCells if x.get("class")=="tracklist-length"),"")
                        self.track(sAlbum,sSong+(" "+sVersion if sVersion else ""),sPart,int(oPos[1]),sUrl+"#Track_listing",sLength,sSong,sVersion)

    def currentReleases(self):
        for sTitle,sDate,sUrl in (
            ("Anthology 4","2025-11-21",sOfficial+"/out-now-beatles-anthology-collection-anthology-4-music-releases"),
            ("Now and Then","2023-11-02",sOfficial+"/now-and-then")):
            lsMatches=[v for v in self.dTables["albums"].values() if key(v["title"])==key(sTitle) and v["market"]=="Catalogue reference"]
            if lsMatches:
                lsMatches[0]["release_date"]=sDate
                lsMatches[0]["notes"]+=f"\n\n[Official release date]({sUrl})"
            else:
                self.add("albums",key(sTitle)+"\tOfficial catalogue",title=sTitle,market="Official catalogue",
                         release_date=sDate,category="Official listing",source="The Beatles official site",
                         url=sUrl,tags="Official catalogue",notes=f"## Official release\n\n[Release page]({sUrl})")

    def publications(self):
        oPath=self.oCache/"openlibrary.html"
        if oPath.is_file():
            for dBook in json.loads(oPath.read_text(encoding="utf-8"))["docs"]:
                if not dBook.get("key") or not dBook.get("title"):continue
                sUrl="https://openlibrary.org"+dBook["key"]
                sBy="; ".join(dBook.get("author_name",[]))
                iYear=dBook.get("first_publish_year")
                sTitle=clean(dBook["title"])
                self.add("books",sUrl,title=sTitle,author=sBy,published=str(iYear or ""),category="Book",source="Open Library",
                         url=sUrl,tags="Book\nOpen Library",notes=f"## Catalogue record\n\n- Author: {sBy or 'Unspecified'}\n- First publication year: {iYear or 'Unspecified'}\n- Editions indexed: {dBook.get('edition_count','unspecified')}")
        for sName,sBase,sFilter in (("biblebooks",sBible,r"/books/[^/?#]+/"),("jpgr","https://jpgr.co.uk",r"/(?:anthology_book|book[^/?#]*)\.html")):
            oDoc=self.read(sName)
            if oDoc is None:continue
            for sTitle,sUrl in anchors(oDoc.getroot(),sBase):
                if not re.fullmatch(re.escape(sBase)+sFilter,sUrl) or sTitle in ("Books","Home","Comments"):
                    continue
                self.add("books",sUrl,title=sTitle,category="Book",source="The Beatles Bible" if sName=="biblebooks" else "JPGR",
                         url=sUrl,tags="Book",notes="## Bibliography\n\n[Open the book entry]("+sUrl+")")
        for sTitle,sBy,sYear,sSlug in [
            ("Love Me Do! The Beatles' Progress","Michael Braun",1964,"braunlovemedo"),
            ("The Complete Beatles Recording Sessions","Mark Lewisohn",1988,"1988"),
            ("The Complete Beatles Chronicle","Mark Lewisohn",1992,"1992"),
            ("Revolution in the Head","Ian MacDonald",1994,"revolutioninthehead"),
            ("The Beatles Anthology","The Beatles",2000,"anthologypb"),
            ("Recording the Beatles","Brian Kehew; Kevin Ryan",2006,"recording")]:
            sUrl="https://beatlesanswers.org/bibliography" if sSlug in {"1988","1992","recording"} else sBible+"/books/"
            self.add("books",key(sTitle)+"_"+str(sYear),title=sTitle,author=sBy,published=str(sYear),category="Reference book",
                     source="Beatles bibliography",url=sUrl,tags="Book\nReference",notes="## Suggested reference\n\n[Bibliography]("+sUrl+")")
        oDoc=self.read("film")
        for i,oTable in enumerate(oDoc.xpath('//table[contains(@class,"wikitable")]')):
            if i not in (0,1,2,3,4,5,6,8,9,10):continue
            lsRows=list(expanded(oTable))
            if not lsRows:continue
            lsNames=[cells(x).lower() for x in lsRows[0]]
            if "title" not in lsNames and "song" not in lsNames:continue
            iTitle=lsNames.index("title") if "title" in lsNames else lsNames.index("song")
            for lsCells in lsRows[1:]:
                if len(lsCells)<=iTitle:continue
                sTitle=title(cells(lsCells[iTitle]))
                if not sTitle or sTitle.lower() in ("title","song"):continue
                sYear=""
                for sField in ("year","date","details"):
                    if sField in lsNames and len(lsCells)>lsNames.index(sField):
                        oMatch=rYear.search(cells(lsCells[lsNames.index(sField)]))
                        if oMatch:sYear=oMatch[0];break
                sURL=sWiki+"/wiki/The_Beatles_in_film"
                lLinks=anchors(lsCells[iTitle],sWiki)
                sUrl=lLinks[0][1] if lLinks else sURL
                sCategory=("Television" if i==4 else "Music video" if i in (5,6) else "Film")
                sBook=key(sTitle)+"_"+sCategory+"_"+sYear
                self.add("books",sBook,title=sTitle,published=sYear,category=sCategory,url=sUrl,source="Wikipedia filmography",
                         tags=sCategory,notes=f"## Screen publication\n\n- Category: {sCategory}\n- [Filmography source]({sURL})")
                for sField in ("director","creator"):
                    if sField not in lsNames or len(lsCells)<=lsNames.index(sField):continue
                    for sPerson,sPersonUrl in anchors(lsCells[lsNames.index(sField)],sWiki):
                        sKey=self.person(sPerson,sField.title(),sPersonUrl)
                        if sKey:self.relate("people",sKey,"credited_on","books",sBook,sURL,sField.title())

    def finish(self):
        self.video("Opxhh9Oh3rg",key("Now and Then"),sOfficial)
        # Pick a useful page for every person and preserve source-based role details in maps.
        for sEvent,dEvent in self.dTables["events"].items():
            for sName in dCoreRoles:
                if re.search(r"(?<!\w)"+re.escape(sName)+r"(?!\w)",dEvent["title"],re.I):
                    self.relate("people",key(sName),"named_in","events",sEvent,dEvent["url"])
        for sBook,dBook in self.dTables["books"].items():
            for sAuthor in dBook.get("author","").split("; "):
                if not sAuthor or not re.fullmatch(r"[\w.'’ -]{4,70}",sAuthor):
                    continue
                sPerson=self.person(sAuthor,"Author",dBook["url"])
                if sPerson:self.relate("people",sPerson,"wrote","books",sBook,dBook["url"])
        for sPerson,dPerson in self.dTables["people"].items():
            dPerson.setdefault("url",sBible+"/people/")
        for sSong,dSong in self.dTables["songs"].items():
            dSong.setdefault("url",sSongList)
            dSong.setdefault("category","Track-list entry")
            dSong.setdefault("tags",dSong["category"])
            dSong.setdefault("notes","## Catalogue entry\n\nSee related tracks or recordings for the source context.")
        return {"tables":dict(self.dTables),"maps":[list(k)+list(v) for k,v in sorted(self.dMaps.items())],
                "harvest":{"pages":dict(self.dPageCounts),"urls":self.dUrls,"merged_source_keys":dict(self.dMerged)}}

def main():
    oArg=argparse.ArgumentParser(description=__doc__)
    oArg.add_argument("cache",type=Path)
    oArg.add_argument("output",type=Path)
    oArg.add_argument("manifests",type=Path,nargs="+")
    oArgs=oArg.parse_args()
    dUrls={k:v for p in oArgs.manifests for k,v in json.loads(p.read_text(encoding="utf-8")).items()}
    oData=Collection(oArgs.cache,dUrls)
    for f in (oData.seedPeople,oData.wikiSongs,oData.history,oData.live,oData.bibleSongs,
              oData.countryReleases,oData.officialAlbums,oData.wikiTracks,oData.currentReleases,oData.publications):
        f()
        print(f.__name__,dict((t,len(r)) for t,r in oData.dTables.items()),flush=True)
    dSnapshot=oData.finish()
    oArgs.output.write_text(json.dumps(dSnapshot,ensure_ascii=False,sort_keys=True,indent=1),encoding="utf-8")
 
if __name__=="__main__":
    main()
