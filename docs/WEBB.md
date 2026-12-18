# Webbplatsen: från siffra till källa på två klick

Plan beslutad 2026-08-05, utökad till fullt omfång 2026-08-06.

## Tesen

Det som skiljer Antumbra från varje annan tillsynssida är kedjan: varje
aggregat vilar på rader, varje rad på ett ordagrant stycke, varje stycke på
ett dokument med sha256. Sidans bärande princip är att läsaren alltid kan
klicka sig från ett tal till den exakta meningen hos källan. Principen är
samtidigt användarvänlighetens (läsaren behöver aldrig lita, bara klicka),
slagkraftens (ingen annan gör det) och ärlighetens (varje påstående bär sitt
belägg).

Kedjan är inte en finess per sida utan en komponent som byggs en gång:
underlagets JSON-form och interaktionen siffra → rad → stycke → hash
designas före varje diagram, och återanvänds på Hem, /jamforelse och
/handlingar. Varje ny visualisering blir därmed billig och automatiskt
belagd.

*Tillagt 2026-10-26.* Tesen ovan står kvar för EU-lagret, där kedjan går hela
vägen till den exakta meningen. **Den duger inte längre som sajtens devis.**
Den svenska halvan är sajtens fokus sedan 2026-08-07, och där slutar kedjan i
kontrollsumman: handlingarna bär personuppgifter och publiceras aldrig, så
"från siffra till källa på två klick" lovar för den halva som betyder mest
något som inte går att inlösa. Sidfotens devis är därför *Ett
kunskapsunderlag om djurskyddskontrollens likvärdighet*, alltså samma ord som
de 22 P12-breven använde om projektet, och likvärdighet är regeringens eget ord
i Statskontorets uppdrag.

## Struktur

Omdisponerad 2026-08-07: den svenska undersökningen är sajtens fokus och
fick en egen sida näst först i menyn; EU-lagret heter uttryckligen
EU-jämförelsen. Hem leder med den svenska mätningen och visar två
sifferrader, Sverige först. Ingen svensk analys publiceras i förtid:
/sverige visar mätningens uppbyggnad och processen i realtid ur loggen,
resultaten kommer när insamlingen är stängd.

| Sida | Innehåll |
| --- | --- |
| Hem | Svensk kicker, tesen, två sifferrader: den svenska insamlingen (levande ur loggen) och EU-lagret; kedjeexemplet interaktivt: klicka talet, se raderna, klicka raden, se stycket markerat med referens och hash |
| /sverige | Undersökningens uppbyggnad (tre likalydande begäranden, protokollstyrd hantering), läget i siffror ur loggen, begärandenas exakta lydelser, avgiftsstoppen; länsjämförelsens resultat när insamlingen stängts |
| /jamforelse | Hela BI-vyn: land/år/ämnes-matris, small multiples, citeringsgrafen som egen vy (96 % upplösta citeringar över 4 690 revisioner, uppföljningskedjor land för land); tabellvy, "visa underlaget" och "Vad sidan inte visar" vid varje diagram; länsdimensionen läggs ovanpå samma komponenter i fas 2 |
| /uppslag | Retrieval som uppslagsverk utan chatt: sökruta, land- och årsfilter, bakade exempelfrågor; svar är alltid ordagranna citat med land, referens och styckenummer, och länkar vidare till revisionens post; omgivande stycken på begäran, fortfarande ordagrant; stående banderoll om att sökningen hittar var ett ämne behandlas, medan vad som konstaterats bara framgår av citatet |
| /metod | Protokollet, händelseloggen renderad som filtrerbar tidslinje per län, ADR-indexet, AI-deklarationen, de förskrivna nollresultaten, korrigeringsloggen |
| /handlingar | Leveransmanifestet, och en statustavla per län: dagar till leverans, avgiftshållning, maskningspraxis, bilagepraxis; tavlan är mätningen, och blir i fas 2 det svenska resultatets hemvist |
| /data | Nedladdningsbara aggregat, schemadokumentation, licens, länk till HF-datasetet; granskningsbar utifrån betyder att vem som helst kan räkna om |

**Språk:** svenska primärt. Engelsk spegel av EU-lagrets sidor (Hem,
/jamforelse, /uppslag, /metod) med content-filer per språk som aldrig
redigeras enskilt. De svenska resultatsidorna förblir svenska; mottagarna är
svenska myndigheter.

*Tillägg 2026-12-17.* Tre saker ovan gäller inte längre. Hem har ingen
kicker: etiketterna ovanför rubrikerna togs bort i b5d0600. Sverige och Om
har engelska speglar, /en/sverige och /en/om. Söket på /uppslag och tjänsten
`antumbra-retrieval` på Cloud Run är borttagna efter mätningen den 26 oktober
2026, där retrievallagret kom trea av tre efter ren BM25 (ADR-0015). Sidan
visar de sex bakade exempelsvaren och måtten som tog bort sökrutan.

## Avfärdade utformningar

**Portal med verktygen i flikar:** tre verktyg utan berättelse är ingens
sida, och en chatt-UI bjuder in till den läsning retrievallagret inte tål,
eftersom modellen matchar ämne utan att matcha polaritet (docs/DGSANTE.md).

**Berättelsedriven scrollsida:** berättelsen får inte skrivas före datan; de
svenska svaren är inte inne och analysen inte gjord. Hemsidans berättelse
skrivs i fas 2, efter resultaten.

**Nedskalad fas 1** (färre sidor, bantad BI-vy, avvägd mot jobbsökandets
kalender): avfärdad 2026-08-06. Sajten byggs på projektets premisser i full
omfattning; jobb- och nätverksmålen följer av det, i den riktningen.

## Form

Inga kakor, ingen spårning, ljust och mörkt läge, den validerade paletten
(#2A78D6/#EB6834 med mörklägesvarianter), tabellalternativ till varje
visualisering, och "Vad sidan inte visar" på varje resultatsida. Frånvaron
av spårning och närvaron av begränsningar är trovärdighetssignaler mot
myndighetsläsaren, utöver etik.

Kvalitetsribbor utöver detta: WCAG 2.1 AA uttryckligen, eftersom en sajt
riktad till myndigheter som själv uppfyller DOS-lagens nivå är en
trovärdighetssignal i sig; palettvalidatorn körd för både ljust och mörkt
läge; allt utom livesöket fungerar utan JavaScript; utskriftsstilmall,
eftersom läsekretsen skriver ut; sökfrågor loggas inte, och det sägs på
sidan.

*Tillägg 2026-11-03:* sökrutan togs bort den 26 oktober 2026, och meningen om
sökfrågor stod kvar i sidfoten till den 3 november. Den är struken på båda språken.

## Formen om, 2026-10-25: handlingen i stället för instrumentpanelen

Den första formen var teknikens standardutseende: IBM Plex Sans, mörk
produktyta, tre kort i rad med ett blått streck över och en stor siffra i
varje. Den säger SaaS, och materialet är myndighetshandlingar. Formen är
därför gjord om, och besluten står här.

**Papper utan produktmärkning.** Ljus varm yta som grund, svart bläck,
hårfina linjer. Mörkt läge är samma sida inverterad, utan eget språk.

*Tillägg 2026-12-18.* Grunden prövades på nytt efter revisionen den 11
december. Startsidan ställdes mot en neutral grå grund, utan accentfärg och
med tre olika accentfärger på länkarna. Skillnaden syntes knappt. Papperet
hör till vad sidan är: ett register i bläck där maskningen är det enda svarta
fältet. Den varma grunden och de varma grå tonerna behålls, i båda lägena.

**En röst för allt en människa skrivit.** Spectral i brödtext, rubriker och
tal. Ingen andra brödtextfamilj; skillnaden mellan rubrik och text bärs av
storlek och vikt. Fragment Mono används enbart för det ingen människa
formulerat: filnamn, kontrollsummor, meddelande-id, klockslag, fältnamn. Den
som ser monospace på sidan ser maskindata. Båda ligger som
`@fontsource`-paket i bygget, alltså självvärdade: sidan hämtar ingenting
från Google och löftet om ingen spårning gäller även typsnitten.

*Tillagt 2026-10-26.* Första uppsättningen var Source Serif 4 och IBM Plex
Mono, och den föll på samma invändning som den mörka produktytan: det är
exakt de två familjer en genererad sajt väljer. Fem uppsättningar ställdes
mot samma rubrik, samma sifferrader, samma tabell och samma kontrollsumma, och
valet föll på Spectral med Fragment Mono. Spectral är ritad för skärm i
stället för anpassad till den, och den är sval i detaljen där de andra
kandidaterna var antingen litterära eller redaktionella. Brödtexten gick
samtidigt från 17 till 18 pixlar, eftersom Spectral sätter mindre vid samma
grad.

**Inga kort.** Tal står i tabeller med hårlinjer, som i en statistisk
bilaga: värdet till vänster, underlaget till höger. Ett kort med färgad
överkant är en produktkomponent och säger ingenting om innehållet.

**Ingen accentfärg i kromet.** Länkar är understrukna i bläck. De två
validerade färgerna #2A78D6 och #EB6834 lever kvar, men bara i diagrammens
märken, där validering mot färgblindhet gjordes. Chromet har noll färg, och
betoning kommer ur storlek, linjer och vitrum.

**Ingen etikett över rubriken.** Den lilla versala raden ovanför en
rubrik, och dess variant i monospace, är den mest igenkännliga formen för
en genererad sajt. Den finns inte någonstans här. En rubrik säger vad
avsnittet handlar om, och det som förut stod som etikett är antingen
rubriken själv eller en bildtext i samma röst som texten, en storlek ned,
placerad intill sin tabell i stället för över sidan. Tabellhuvuden får vara
egna, men i registrets röst: samma monospace som datan under dem, utan
versaler.

**Ett ornament, och det är projektets eget.** Den svarta rektangeln är vad
mätningen räknar. Den används en enda gång, som märke före ordbilden i
sidhuvudet, och ingen annanstans. CSS-klassen `.redaction` finns för text
som ska täckas med behållen markerbarhet, på samma sätt som i de handlingar
som mäts.

Allt i avsnittet Form ovan gäller fortfarande: inga kakor, ingen spårning,
tabellalternativ, "Vad sidan inte visar", WCAG 2.1 AA, utskriftsstilmall.

## Genomgången 2026-10-26, och de fem felen den hittade

Hela regelverket läst om före snittet, och sidorna gångna igenom mot det.
Formbesluten ovan stod sig; det som föll var sakuppgifter, och de står här
eftersom de alla har samma orsak: ett tal eller en frånvaro som hämtats ur
loggen utan att den som skrev raden kontrollerade vad loggen räknar.

1. **Sidan Handlingar sade tjugo av tjugoen.** Arton av de tjugoen
   länsstyrelserna har dokument i maskningsmätningen. Talet tjugo var hämtat
   från sidan Sveriges egen rad, som räknar något annat.
2. **Raden myndigheter har levererat handlingar räknade en rad för hela
   insamlingen.** Projektets egna loggrader bär `samtliga` i myndighetsfältet,
   och de räknades som en myndighet. Talet är nitton av tjugotvå, med
   Jordbruksverkets statistikuttag inräknat, och etiketten säger numera det.
3. **Avgiftsstoppade begäranden stod som tio och listade två rader som inte är
   begäranden.** Samma orsak: `samtliga · A+B` och `samtliga · A+B+C` låg i
   listan. Talet är åtta, fyra län med två begäranden var.
4. **Listan dolde att ett av de fyra länen senare fick sina handlingar.**
   Kalmars avgift föll efter avsmalningen och båda klasserna kom in utan
   avgift. Varje rad bär nu sitt utfall, läst ur om klassen har tal och inte
   skrivet för hand.
5. **Uppslag sade att livesöket öppnar tillsammans med sajten.** Det gjorde
   det inte, så sidan fick först en rad om att söket inte var öppnat. Den raden
   var i sin tur det svagaste på hela sajten, eftersom den gjorde ett i övrigt
   färdigt material ofärdigt i läsarens ögon. Mitt första försök att rätta den
   var att skriva om sidan till sex frågor med svar, alltså att måla om en
   lucka till en funktion, vilket är precis vad projektet aldrig gör med sina
   egna nollresultat. Det försöket är återtaget. Tjänsten byggdes i stället:
   `antumbra-retrieval` i europe-north1, 2 GiB, skalar till noll, med modellen
   och alla 81 292 stycken inbakade så att en kallstart inte behöver nät.
   Söket svarar live på sidan sedan 2026-10-26. *Tillägg 2026-12-17:* söket
   och tjänsten är borttagna efter mätningen samma dag, se tillägget under
   Språk ovan och ADR-0015.

**Och en frånvaro som inte längre står naken.** Fyra myndigheter saknar tal i
maskningsmätningen, och raden sade bara att dokument saknas. P5 kräver att
bortfallet redovisas öppet, utan att nämnaren tystas ned, så
steg 41 läser skälet ur händelseloggen, per myndighet: ett avstående enligt P5
för de tre avgiftsstoppade länen, en avsändning av begäran C för
Jordbruksverket. Västmanlands tavla bär på samma sätt P0b-flaggan, eftersom
länet svarade samlat och hela leveransen därför ligger under klass B. Inget av
detta är skrivet i contentfilen; sidan skriver ut det loggen säger.

Formfel som rättats samtidigt: sju element bar klassen `-lg`, resten av ett
`rounded-lg` som klippts bort, myndighetsnamnet satt ihop med sina tal i
textinnehållet eftersom mellanrummet var en marginal och inget blanksteg,
`1 filer` stod i singularfallen, mapplistan sorterade `kalmar_B` efter
`kalmar_avslagsbeslut`, sidan Sverige hade kvar sifferkorten med svart
överkant, och rubriken över varje sifferblock på Hem var fortfarande liten grå
text ovanför stor text.

## Teknik

Next.js statiskt på Cloudflare för allt utom söket, enligt samma mönster som
kattochkod (statisk export, assets-only Worker, bygge vid push). Retrieval
som FastAPI på Cloud Run scale-to-zero; tjänsten importerar `src/retrieval`
rakt av så att verbatimgarantin och stale-vakten gäller även via HTTP.
Embeddingsmatrisen och all-MiniLM-L6-v2 i containern; CPU räcker.
Exempelfrågornas svar bakas statiskt genom samma kodväg så att en kall start
aldrig möter första besöket. Vilokostnad noll. Billing aktiveras på
antumbra-504411, vilket samtidigt lyfter BigQuery-sandlådans
60-dagarsutgång.

## Det övriga publika avtrycket

- **README på engelska** med tvåminuterstestet som färdigkriterium: vad och
  varför i ett stycke, kedjeprincipen, resultaten hittills,
  arkitekturskiss, stacken, reproducerbarhet steg för steg, skärmdumpar av
  Power BI och sajten.
- **CITATION.cff** så att projektet är citerbart som forskningsartefakt.
- **Licenser:** AGPL-3.0 för kod, CC BY 4.0 för data.
- **GitHub-metadata** svept enligt ytlistan: reponamn, beskrivning, topics,
  pinnad plats.
- **Power BI:** `.pbix` i repot enligt docs/POWERBI.md över EU-lagret,
  skärmdumpar i README. Står i projektets stackdeklaration och byggs
  därefter.
- **HF-dataset:** korpusen som `MartinBlomqvist/dgsante` med styckena,
  rekommendationerna och citeringsgrafen, dataset-kort enligt
  hewb-standarden. Kommissionens dokument är återanvändbara med attribution
  (beslut 2011/833/EU); licensraden verifieras före publicering.

## Byggplan

Två klockor styr ordningen: BigQuery-sandlådan går ut runt 2 oktober, så
exporten görs först och siten är därefter GCP-fri i bygget; protokollet
tillåter ingenting publikt före dag 40 (måndag 28 september).

**Tillägg 2026-10-06: båda klockorna har ändrats, och ingen av dem står
kvar som den skrevs.** Faktureringen aktiverades 2026-08-06 och samma dag
verifierades att inget dataset och ingen tabell i `antumbra-504411` har
någon utgångstid, så sandlådans sextio dagar gäller inte och exporten är
inte längre tidsstyrd. Publiceringsgolvet flyttades av tillämpningsnot 8,
som slår fast att öppnandet av en yta är publicering enligt P12: dag 40 är
inte längre datumet, utan dagen efter att P12:s tre veckor löpt ut. P12
gick 2026-10-02 med svarstid till den 23 oktober, så varje *tidigast dag
40* i det här dokumentet ska läsas som tidigast lördag 2026-10-24.
Ordningen på publiceringsdagen står i `docs/PUBLICERING.md`.

1. **AP1 Dataexport:** aggregat per land/år/ämne, underlag per land på
   styckenivå som separata filer, korpusartefakterna för HF-datasetet;
   committad JSON med manifest och radantal, rerunnbar.
2. **AP2 Skelett:** `web/`, sv/en-contentstruktur, sex sidor ruttade,
   palett-tokens, ljust/mörkt läge.
3. **AP3 Kedjekomponenten:** siffra → rad → stycke → hash, byggd en gång,
   testad mot exporten.
4. **AP4 /uppslag:** FastAPI-tjänsten, bakade exempelsvar,
   end-to-end-testet återanvänt mot tjänsten, frontend med banderoll.
5. **AP5 /jamforelse:** diagramkomponenter i egen SVG enligt
   dataviz-proceduren, citeringsgrafvyn, validerad palett.
6. **AP6 /metod och /handlingar:** tidslinjen, statustavlan.
7. **AP7 Hem:** plockar ur allt ovan.
8. **AP8 Power BI.**
9. **AP9 README på engelska, CITATION.cff, licenser, GitHub-metadata.**
10. **AP10 HF-dataset med kort.**
11. **Lanseringschecklista, tidigast dag 40:** PII-svep över hela ytlistan,
    författarskapsrevision på hela historiken, antumbraprojektet.se pekas om
    till Cloudflare,
    Cloudflare- och Cloud Run-deploy, LinkedIn-post.
12. **Fas 2:** länsdimensionen på /jamforelse och /handlingar, den svenska
    berättelsen, outreach till journalister och Statskontoret i god tid
    före 31 mars 2027.

Omfattning: fem till sju veckors arbete i lugn takt, vilket landar färdigt
ungefär vid dag 40 om AP1 startar nu.

## Fasning, låst till protokollet

1. **Fas 0, nu:** byggs lokalt i privata repot; ingenting publiceras.
2. **Fas 1, tidigast dag 40:** EU-lagret i full bredd enligt byggplanen;
   domänen pekas om först här. Den är `antumbraprojektet.se`, registrerad
   2026-10-23; planen sade `antumbra.org` till den dagen, se noten i
   `BEGARANMALL.md`.
3. **Fas 2, när den svenska analysen är klar:** länsdimensionen, den
   svenska berättelsen, outreach.

## Hero-exemplet

En förifylld fråga i ämnesform: **"advance notice of farm inspections"**.
Den ger bland annat Lettland ("it is standard practice to provide farmers
with brief advance notice of the inspection, typically on the morning it is
scheduled", CT-2025-0182 §82) och Frankrike ("inspections are usually
announced unless there are specific grounds", 2019-6651 §70) ordagrant.

Valet är motiverat i tre led: frågan är ämnesformad och modellerar därmed
rätt användning av sökningen i stället för att exponera polaritetsgränsen;
ämnet är administrativt neutralt så att första intrycket är mätning och inte
agenda; och den kopplar rakt till projektets svenska fråga om föranmälda
kontroller, där Jordbruksverkets siffror den dag de finns kan stå bredvid
EU-citaten. En påståendeformad och laddad kandidat ("cattle were not stunned
effectively before slaughter") avfärdades på samtliga tre grunder.
