import type { Copy } from "./types";
import { wordingItems } from "./sv";

export const en: Copy = {
  locale: "en",
  site: {
    name: "Antumbra",
    tagline:
      "An evidence base on the equivalence of animal welfare supervision.",
    repo: "https://github.com/MartinBlomqvistDev/antumbra",
    description:
      "A measurement of Swedish animal welfare supervision, with the " +
      "EU's audits of member state control systems as its baseline. " +
      "Every figure can be followed to its source, and in the European " +
      "layer all the way to the exact sentence in the audit report.",
    navLabel: "Main navigation",
    cardAlt:
      "Antumbra, a measurement of the equivalence of Swedish animal " +
      "welfare supervision. 64.1 per cent of the inspection reports " +
      "carry at least one redaction, and 22.9 per cent of the " +
      "injunction decisions.",
  },
  nav: [
    { href: "/en/", label: "Home" },
    { href: "/en/sverige/", label: "Sweden" },
    { href: "/en/jamforelse/", label: "EU comparison" },
    { href: "/en/uppslag/", label: "Reference" },
    { href: "/en/metod/", label: "Method" },
    { href: "/en/om/", label: "About" },
  ],
  languageSwitch: { href: "/", label: "Svenska" },
  themeToggle: "Switch colour scheme",
  footer: {
    privacy: "No cookies, no tracking.",
    source:
      "Source data: the authorities' own documents, obtained under the " +
      "Swedish principle of public access, and DG SANTE's published " +
      "audit reports.",
    repo: { label: "Code repository", text: "github.com/MartinBlomqvistDev/antumbra" },
    dataset: {
      label: "Dataset",
      text: "huggingface.co/datasets/MartinBlomqvist/djurskyddstillsyn",
      href: "https://huggingface.co/datasets/MartinBlomqvist/djurskyddstillsyn",
    },
  },
  home: {
    title: "Antumbra",
    kicker: "A measurement of Swedish animal welfare supervision",
    lead:
      "Two identically worded freedom-of-information requests to all 21 " +
      "county administrative boards and a third to the Swedish Board of " +
      "Agriculture, handled under a pre-written protocol: the differences " +
      "in the answers are the measurement. The baseline is the EU's audits " +
      "of member state controls. Every figure on the site can be followed " +
      "to its source, and in the European layer all the way to the exact " +
      "sentence in the audit report.",
    swedenHeading: "Sweden, collection closed",
    euHeading: "The EU comparison, 1998–2026",
    swedenLabels: {
      classA:
        "of the inspection reports carry at least one redaction, " +
        "{dokument} documents from {lan} counties",
      classB:
        "of the enforcement decisions carry at least one redaction, " +
        "{dokument} documents from {lan} counties",
      paid: "fees paid in the whole collection",
      paidValue: "0 kr",
    },
    numberLabels: {
      audits: "audits",
      recommendations: "recommendations",
      citationsResolved: "of citations resolved to their paragraph",
    },
    chain: {
      heading: "The chain, in one example",
      intro:
        "The same path sits behind every figure on this site: from the " +
        "aggregate, through the rows, to the verbatim paragraph and the " +
        "document's checksum. The Swedish half ends at the checksum. Those " +
        "documents carry personal data and are never published, so what " +
        "stands open is the manifest with a sha256 per file and the " +
        "authorities' own replies verbatim.",
      steps: {
        figure: "The figure",
        rows: "The rows behind it",
        paragraph: "The paragraph, verbatim",
        document: "The source document",
      },
      figureLead: "recommendations to Sweden in the EU's audits",
      toCountry: "The full underlying record for Sweden",
    },
  },
  sverige: {
    title: "Sweden",
    lead:
      "Is animal welfare supervised equivalently across the country, " +
      "and can the supervision be examined from outside? The " +
      "investigation measures this with the county administrative " +
      "boards' own answers.",
    design: {
      heading: "How the measurement is built",
      body:
        "Two requests went to all 21 county administrative boards with " +
        "identical wording: A concerns the most recent inspection " +
        "reports, B the most recent injunction decisions. A third " +
        "request, C, concerns statistics from the Swedish Board of " +
        "Agriculture's animal welfare inspection register. Every answer " +
        "is handled under a protocol written in advance: the same " +
        "narrowing when a fee is raised, the same request for a formal " +
        "decision, the same deadlines. When the questions are identical " +
        "and the handling predetermined, it is the authorities that " +
        "differences in outcome reflect.",
    },
    processNote:
      "The collection is closed. All 43 requests reached a final status, " +
      "and every authority concerned received its own figures on 2 October " +
      "2026 with three weeks to reply. The register table on the Sweden page " +
      "was added after that, which the method page states. " +
      "The authorities' replies stand " +
      "verbatim beside the figures on the Swedish page Handlingar, and a " +
      "missing reply is written out as a missing reply. The refusal by the " +
      "Swedish Board of Agriculture of the cross-tabulation in request C, " +
      "notice status against deficiency, was tried by the Administrative " +
      "Court of Appeal in Jönköping, which rejected the appeal on 19 " +
      "November 2026 in case 3339-26.",
    resultat: {
      heading: "Redaction in the two document classes",
      note:
        "A document counts as redacted when a filled rectangle covers text " +
        "or when text is missing under the rectangle. The measure is " +
        "machine-made and described in full in the method. It measures " +
        "whether the authority released the information. What the " +
        "information says lies outside the measure.",
      classLabel: "Class",
      documents: "Documents",
      masked: "With at least one redaction",
      authorities: "Authorities",
      classes: {
        A: "A, inspection reports with annexes",
        B: "B, injunction decisions with annexes",
      },
      contrast:
        "The contrast measure under point P1 of the protocol is the " +
        "difference inside the same authority. Across the {counties} " +
        "counties that delivered in both classes the median difference is " +
        "{share} percentage points in the share of redacted documents and " +
        "{area} percentage points in redacted area.",
      contrastException:
        "The two measures pull apart, and that is reported rather than " +
        "evened out by the median: {names} redact a larger share of their " +
        "class B documents than of their class A documents. No county " +
        "redacts a larger area in class B.",
      contrastNoException:
        "No county redacts more in class B than in class A, on either " +
        "measure.",
    },
    kontrastDiagram: {
      heading: "The difference between document types, county by county",
      note:
        "One row per county that delivered in both classes. The dot is the " +
        "share of documents carrying at least one redaction, the grey bar " +
        "behind it is a 95 per cent Wilson interval, and the rows are " +
        "sorted by the size of the gap between the classes.",
      reports: "inspection reports",
      decisions: "injunction decisions",
      countsNote:
        "Share of documents with at least one redaction, per county and " +
        "class. The figures on the right are redacted out of released, " +
        "inspection reports first.",
      rowTitle:
        "{county}: {reportsShare} of the inspection reports ({reports}), " +
        "{decisionsShare} of the decisions ({decisions})",
      versus: "against",
      limit:
        "What the chart does not say: which county redacts most. A county " +
        "with few documents gets a wide interval, and two rows whose " +
        "intervals overlap are held apart by nothing. The chart shows the " +
        "difference between document types within one authority, which is " +
        "the comparison the measurement can establish.",
    },
    lanJamforelse: {
      heading: "The counties in the order the measure gives",
      note:
        "The order is the one every authority received in its own material " +
        "before publication. Authorities with the same share hold the same " +
        "place, " +
        "because the measure does not separate them, and the order implies " +
        "no judgement of their handling.",
      classHeading: {
        A: "Class A, inspection reports",
        B: "Class B, injunction decisions",
      },
      caption:
        "The share of documents with at least one redaction, per authority. " +
        "The number of documents differs between authorities, because the " +
        "request had a cap and some authorities raised a fee that led to a " +
        "narrowing.",
      intervalNote:
        "A county with five documents and five redactions and a county with " +
        "twenty-three both read as a hundred per cent, while the intervals " +
        "in the column beside them differ widely, so the same hundred means " +
        "different things. The interval is a 95 per cent Wilson interval, " +
        "and it is also a floor: a county's documents are not independent " +
        "draws but consecutive cases, often handled by the same officer, so " +
        "the real uncertainty is wider than the one printed.",
      separated:
        "The measure separates only {separated} of {pairs} pairs of " +
        "counties. For the rest there is no saying which county redacts " +
        "more, because the intervals overlap.",
      headers: {
        place: "Place",
        authority: "Authority",
        documents: "Documents",
        share: "With at least one redaction",
        interval: "Interval",
      },
    },
    par: {
      heading: "The same cases in both classes",
      note:
        "Point P1 of the protocol names the strongest comparison: cases where " +
        "the same inspection appears both as a free-standing report in class A " +
        "and as a document in class B. The authority, the period and the cases " +
        "are then the same, and what differs is the document's legal status.",
      finding:
        "{counties} counties carry the authority's own case numbers in their " +
        "file names in both classes, and in one of them, {county}, the same " +
        "cases appear in both. It has {pairs} such cases: {maskedA} of " +
        "{documentsA} " +
        "inspection reports are redacted in class A, against {maskedB} of " +
        "{documentsB} documents from the same cases in class B. The classes " +
        "hold different documents from one case. The same document is never " +
        "measured twice.",
      limit:
        "The comparison cannot be made in the other counties. {unnumbered} of " +
        "{files} files carry no case number in the name, and without it " +
        "nothing ties a report to a decision.",
    },
    bilagor: {
      heading: "The annexes",
      note:
        "The request covered annexes, and withholding a whole annex is the " +
        "strongest redaction there is. Annexes are therefore measured on their " +
        "own and never pooled with the area measure.",
      finding:
        "{files} annex files arrived in the whole collection, from {counties} " +
        "counties. {refers} documents refer to content in an annex, and " +
        "{template} of them do so with one sentence from the national " +
        "inspection report template: that photographs taken are in an annex. " +
        "That sentence stands in the template whether or not a photograph was " +
        "taken.",
      limit:
        "The pre-registered annex measures therefore cannot be computed, and " +
        "they are reported as a gap with the reason written out. The material " +
        "does not separate an annex that was held back from one that never " +
        "existed, nothing links an annex file to its document, the annex file " +
        "is read from the file name and is therefore a floor, and " +
        "{unreadable} files have no text layer to read. Finding out which " +
        "applies would take a question to the authorities, and it is not " +
        "asked.",
    },
    register: {
      heading:
        "The Board of Agriculture's register: unannounced inspections and the share finding a deficiency",
      tablesHeading: "All four species, per county and year",
      lead:
        "The share of unannounced cattle inspections differs widely between " +
        "counties, and the difference tracks closely how many of a county's " +
        "inspections fell outside routine. It should therefore not be read as " +
        "how often a county chooses to arrive unannounced.",
      note:
        "Request C asked for counts from the animal welfare inspection " +
        "register: inspections per county, year and species, split by " +
        "unannounced against announced, by inspection type, and by whether a " +
        "deficiency was found. The Board released the extract in two parts: " +
        "a spreadsheet with inspection type and deficiency, and {reports} " +
        "reports with the notice status per county, species and year, " +
        "delivered on 21 August 2026 after first stating that the figure " +
        "could not be produced per county. The cross between notice and " +
        "deficiency was refused in a decision, on the ground that it would " +
        "take processing beyond routine measures. The Administrative Court " +
        "of Appeal in Jönköping rejected the appeal on 19 November 2026.",
      reading:
        "The table carries two figures per county and year. The unannounced " +
        "share is taken over all inspection types, because every report " +
        "covers all of them. The deficiency share is taken over routine " +
        "inspections, because five inspection types carry the outcome in " +
        "their own name, such as complaint with deficiencies, and would let " +
        "the mix of inspection types decide a county's deficiency share. " +
        "The counts beside each share are its basis: inspections for the " +
        "notice status, keeper rows for the deficiency.",
      hypothesis:
        "The hypothesis was written before any request went out: " +
        "unannounced inspections find deficiencies more often than announced " +
        "ones, and the unannounced share explains part of the spread between " +
        "counties. Step 28 tested the second half as a rank correlation " +
        "across counties. In that test, only cattle has enough counties " +
        "reaching the floor on both sides. The first half cannot be tested " +
        "as written. On 11 December 2026 a comparison within counties was " +
        "run in its place, with the share of No answers as the measure. Its " +
        "outcome has its own heading further down.",
      outcome:
        "In the clean measure, routine inspections, there is no support: " +
        "2024 gives nothing and 2025 a positive association short of " +
        "significance. The only significant association sits in the measure " +
        "over all inspection types, where the mix of types can produce the " +
        "pattern mechanically. The test does not separate a weak positive " +
        "association from none. The unannounced share is also taken over all " +
        "inspection types and tracks the mix, so the test mostly measures how " +
        "many of a county's inspections fell outside routine. It therefore " +
        "says little about what an unannounced routine inspection finds.",
      limits: [
        "A row in the extract is one animal keeper at an inspection. An inspection with two keepers becomes two rows, and the file carries no identifier that would let them be collapsed. The deficiency share is a share over keeper rows.",
        "The deficiency flag sits on the inspection. An inspection covering several species can carry a deficiency found in an animal other than the one the row is counted under.",
        "The difference in deficiency share between unannounced and announced inspections within the same county cannot be computed, because the notice status was never crossed with the deficiency in the extract. The within-county comparison below counts the share of No answers in the reports of 8 December 2026 instead.",
        "No intervals are shown here, because the rows are not independent inspections. Two counties with different shares are not to be read as separated just because the figures differ.",
        "The routine reports cover the inspection type group Normalkontroll. Its types carry other names than the spreadsheet's routine types. That they refer to the same inspections is a reading the Board has not confirmed. In 19 of 42 counties and years the reports count as many inspections as the spreadsheet has routine rows. In 40 the figures differ by at most ten per cent.",
        "The mix is counted in keeper rows from the spreadsheet and the notice status from the reports. The range assumed that the duplicated rows are spread evenly across inspection types. The routine reports count inspections and need no such assumption.",
      ],
      mix: {
        heading: "The unannounced share tracks the mix of inspections",
        reading:
          "Each dot is a county. The horizontal axis shows how many of the " +
          "cattle inspections fell outside routine: complaints, follow-ups and " +
          "other types. The vertical axis shows the unannounced share. A county " +
          "on the dashed line has as many unannounced inspections as inspections " +
          "outside routine. The mix comes from the spreadsheet " +
          "and the notice status from the reports, two separate fields. This " +
          "reading was not pre-registered: it was made on 30 October 2026, " +
          "after publication, and is reported as exploratory.",
        swing:
          "The mix can change a great deal in a year. In Skåne the routine rows " +
          "went from {routineFrom} to {routineTo} between 2024 and 2025, while " +
          "the unannounced share fell from {shareFrom} to {shareTo}.",
        bounds:
          "The August extract did not split the notice status by inspection " +
          "type. The share of unannounced inspections among routine ones " +
          "could at first only be given as a range. On 8 December 2026 the " +
          "Board of Agriculture released the same kind of reports, limited to " +
          "the inspection type group Normalkontroll. The table shows the " +
          "share from them, with the number of routine inspections beside it. " +
          "In 2024, {share2024} of {total2024} routine cattle inspections " +
          "were unannounced. Across all inspection types the share was " +
          "{all2024}. In 2025 it was {share2025} of {total2025} routine " +
          "inspections and {all2025} across all types. In {inside} of {cells} " +
          "counties and years the share lies inside the range calculated " +
          "before the delivery. Örebro 2025 lies above the range. There the " +
          "reports count nearly twice as many inspections as the spreadsheet " +
          "has routine rows. Stockholm 2025 lies just below. Article 9(4) of " +
          "Regulation (EU) 2017/625 reads: \"Official controls shall be " +
          "performed without prior notice, except where such notice is " +
          "necessary and duly justified for the official control to be " +
          "carried out.\" The data do not show the reasons for any single " +
          "notice. The share therefore does not measure whether notice was " +
          "justified.",
        direction:
          "The pattern comes more from follow-ups than from complaints, and " +
          "follow-ups come after earlier inspections. The association may " +
          "therefore run the opposite way to the hypothesis: a county finding " +
          "more deficiencies may need more follow-ups, and follow-ups may more " +
          "often be unannounced. The deficiency share and the follow-up share " +
          "are linked with different strength in the two years, so this is a " +
          "possibility the data cannot settle.",
        axisX: "Share of inspections outside routine",
        axisY: "Unannounced share",
        line: "equal shares",
        chartLabel:
          "{year}: the unannounced share against the share of inspections " +
          "outside routine, one dot per county. The dots follow the dashed " +
          "line. Every figure is in the table under the chart.",
        dotTitle: "{county}: {outside} outside routine, {unannounced} unannounced",
        summary: "The figures per county, cattle",
        headers: {
          county: "County",
          routine: "Routine",
          unannounced: "Unannounced",
          range: "Unannounced among routine",
          n: "n",
        },
        rangeFormat: "{low} to {high}%",
        exactFormat: "{share} of {n}",
        outsideFormat: "{share} of {n}, outside the range",
        associations: {
          heading: "The associations across counties, cattle",
          note:
            "Spearman's rho measures whether the counties stand in the same " +
            "order on two lists: 1 means the same order and 0 no link. The " +
            "figure p shows how easily chance gives an association this strong, " +
            "in either direction. The lowest value 2,000 permutations can give " +
            "is 0.0005.",
          headers: {
            measure: "Comparison",
            year: "Year",
            counties: "Counties",
            rho: "Spearman's rho",
            p: "p, permutation",
          },
          measures: {
            ej_rutin: "Share outside routine against unannounced share",
            klagomal: "Share of complaints against unannounced share",
            uppfoljning: "Share of follow-ups against unannounced share",
            brist_uppfoljning: "Deficiency share, routine, against share of follow-ups",
          },
        },
      },
      species: {
        nötkreatur: "Cattle",
        gris: "Pigs",
        ">350 värphöns": "Laying hens, more than 350",
        slaktkyckling: "Broilers",
      },
      categories: { rutin: "routine inspections", alla: "all inspection types" },
      headers: {
        county: "County",
        unannounced: "Unannounced",
        deficiency: "Deficiency, routine",
        n: "n",
      },
      associations: {
        heading: "The association across counties, as step 28 tested it",
        headers: {
          species: "Species",
          year: "Year",
          category: "Category",
          counties: "Counties",
          rho: "Spearman's rho",
          p: "p, permutation",
        },
      },
      within: {
        heading:
          "The within-county comparison, as the twelfth application note " +
          "pre-registered it",
        outcome: [
          "The within-county comparison gave support for the unannounced " +
            "hypothesis. For routine inspections of cattle in 2024 and 2025, " +
            "the share of No answers among assessed checkpoints was on average " +
            "higher at unannounced inspections than at pre-announced " +
            "inspections in the same county and year. The difference was " +
            "{difference} percentage points. The share of No answers at " +
            "pre-announced inspections was {announcedLevel} percent. The basis " +
            "was {unannounced} unannounced and {announced} pre-announced " +
            "inspections in {counties} of 21 counties. The one-sided p-value " +
            "was {p} ({hits} of {patterns} patterns).",
          "The comparison does not show what notice status itself does. " +
            "Whether an inspection is announced is decided per inspection. The " +
            "reasons are not visible in the reports. The measure counts answers " +
            "per checkpoint. It replaces the measure pre-registered in August " +
            "2026: the share of inspections with deficiencies. That share " +
            "cannot be computed from the reports. The group Normalkontroll " +
            "covers seven inspection types, which the reports do not separate.",
        ],
        figures:
          "Both levels are weighted. Each county and year is weighted by the " +
          "product of its pre-announced and unannounced inspection counts, " +
          "divided by their sum. With those weights, the share of No answers " +
          "among assessed checkpoints at unannounced inspections was " +
          "{unannouncedLevel} percent. The test flips the sign of a county's " +
          "whole contribution, both years together. It counts through every " +
          "pattern of signs. The p-value is the share of patterns that reach " +
          "at least the observed value. The smallest difference that would " +
          "have given support was {smallest} percentage points. The " +
          "difference was positive in {positive} of the {counties} counties.",
        explanationsLead:
          "The comparison cannot separate notice status from other " +
          "explanations. The note listed them in advance:",
        explanations: [
          "Selection within the group. Normalkontroll covers targeted, risk-based and randomly selected inspections. If the unannounced inspections go where problems are suspected, the share of No answers is higher without notice status playing any part. If the targeted inspections go to pre-announced visits, a real difference is hidden. The reports do not show the reasons.",
          "Reverse direction. Earlier deficiencies can lead to unannounced visits to the same keeper.",
          "The mix of inspection types within the group can pull either way.",
          "The make-up of the herd decides which checkpoints apply. The dataset has the checkpoint-by-checkpoint comparison. It also gives the number of checkpoints per inspection that were assessed, Not applicable or Not checked.",
          "At an unannounced visit the keeper or the records can be missing, so that more checkpoints end up as Not checked. The dataset gives the number of Not checked answers per inspection under both notice statuses.",
          "The comparison within county and year holds the county's practice fixed. The practice of individual inspectors can still differ between inspections.",
          "The reports cover whole years without dates, so the season can vary with notice status.",
          "The field Aviserad says whether notice was given. It says nothing about how far in advance it was given.",
          "Deficiencies that appear only under Övrigt, the row for other deficiencies, are not counted.",
          "An inspection with many No answers weighs as much as many inspections with one.",
        ],
        sources:
          "The protocol's twelfth application note pre-registered the " +
          "comparison before the answers in the reports were read. " +
          "Stockholm's two tables for pre-announced inspections are the " +
          "exception. They were printed in full on 10 December 2026, as the " +
          "note records. Stockholm is not part of the main test. The analysis " +
          "ran once, with step 56 from the note's own commit. The answers per " +
          "checkpoint and the difference per county and year are in the " +
          "dataset. So is the full outcome, with the secondary tests, the " +
          "sensitivity checks and the descriptive figures.",
      },
    },
    notShown: {
      heading: "What this page does not show",
      items: [
        "The documents themselves. They contain personal data and are never published; the listing with a checksum per file is on the Swedish page Handlingar.",
        "Any claim that an authority has broken the law. The law is unsettled and the Supreme Administrative Court has not decided the question. Four decisions were appealed and three are decided. On 23 October 2026 the Administrative Court of Appeal in Stockholm rejected the appeal against Gotland's decision and found no reason to depart from the county's own assessment. On 19 November 2026 the Administrative Court of Appeal in Jönköping rejected the appeal against the Board of Agriculture's refusal in request C and found no reason to question the Board's statement that the figures cannot be produced with routine measures. On 7 December 2026 the same court set aside the decision of the County Administrative Board of Kalmar and referred the case back to the board for a new examination. The court named information on how animals had been grouped, when they were let out to pasture, that they had had enough space and that they were in normal body condition. It wrote that such and similar information must on average be regarded as harmless and can be disclosed without hindrance from chapter 30, section 23 of the Public Access to Information and Secrecy Act. One case is undecided.",
        "Three counties that declined the copies once a fee remained after the narrowing. They carry a fee figure but no documents in the redaction measure, and the loss is never counted as a release or as a refusal.",
        "Pigs as a comparison. Eighteen documents have pigs as their dominant animal, spread across ten counties. Only Uppsala has material on both sides, three documents in A and one in B.",
        "What a document is when an authority bundles several into one file. The measure counts the delivered file, and two of the 343 files hold five documents each. One is Norrbotten's class B delivery, which therefore stands at one document where the county released five decisions; the redaction share is unaffected, since all five are unredacted. The other sits outside the class figures.",
        "The limits of the measure. They are in the method, together with the deviations from the pre-registration and the errors corrected during the work.",
      ],
    },
    overview: {
      heading: "The state of play in numbers",
      sent: "requests sent",
      files: "files received, verified with sha256",
      deliveringAuthorities: "of 22 authorities released documents or figures",
      feeNotices: "authorities raised a fee",
      feeStopped: "requests fee-stopped",
      paid: "fees paid",
      paidValue: "0 kr",
    },
    wordings: {
      heading: "The exact wording of the requests",
      note:
        "The requests were made in Swedish and are reproduced verbatim " +
        "below. The same text went to all 21 county administrative " +
        "boards on 3 August 2026, one request per e-mail; request C " +
        "went to the Swedish Board of Agriculture the same day.",
      items: wordingItems,
    },
    feeStopped: {
      heading: "Fee-stopped requests",
      note:
        "Requests where a fee remained after the protocol's narrowing. " +
        "Copies are then declined, a written decision on the fee is " +
        "requested, and the outcome is documented. No fee has been " +
        "paid. The fee question took 41 written exchanges, spread over " +
        "the 16 counties that announced a fee, most of them in " +
        "Jönköping, Kalmar and Örebro with five each. The outcomes: the " +
        "fee fell away after the narrowing in 12 counties, no fee was " +
        "announced in 5, a decision was issued in 2, a decision was " +
        "refused in 1, one county answered with a general policy " +
        "document, and no county left the question unanswered.",
      noCopies: "no copies were collected",
      laterDelivered: "the documents arrived later, without a fee",
    },
    toHandlingar:
      "Every received file is listed with its checksum on the Swedish " +
      "page Handlingar.",
  },
  jamforelse: {
    title: "The EU comparison",
    lead:
      "The EU's audits of member state control systems, country by " +
      "country and year by year. Every chart has a table view and " +
      "supporting rows down to the paragraph.",
    table: {
      caption:
        "Recommendations in DG SANTE audits per country, full period. " +
        "Click a country for the underlying rows down to the paragraph.",
      country: "Country",
      audits: "Audits",
      recommendations: "Recommendations",
      shareBasis: "State their basis",
      shareAnswered: "Answered",
    },
    notShown: {
      title: "What this page does not show",
      body:
        "The page covers the EU countries, whose reports are fetched in " +
        "full text; other countries' audits exist in the register but " +
        "are not paragraph-indexed here. Shares are always shown next to " +
        "their counts: a share over four recommendations is not the same " +
        "fact as a share over four hundred.",
    },
    charts: {
      tableView: "Table view",
      of: "of",
      byYear: {
        title: "Recommendations per year",
        note:
          "All recommendations in the EU countries' audit reports, by " +
          "audit year.",
      },
      basis: { title: "State their basis, per country" },
      answered: { title: "Answered by the member state, per country" },
      chain: {
        title: "The chain closes, per country",
        note:
          "The chain closes when the recommendation states its basis, " +
          "the basis resolves to a verbatim paragraph, and an action " +
          "plan answers it. Anything less counts as a partial chain, " +
          "never rounded up.",
      },
      yearHeader: "Year",
      shareHeader: "Share",
    },
  },
  chain: {
    sourceDocument: "Source document",
    checksum: "sha256",
    recommendationLabel: "Recommendation",
    recommendationsCount: "recommendations",
    legalBasis: "Legal basis",
    citesHeading: "The recommendation states as its basis",
    unresolved:
      "The citation could not be resolved to a numbered paragraph in " +
      "the report.",
    responseHeading: "Member state response",
    backToTable: "Back to the comparison",
  },
  uppslag: {
    title: "Reference",
    lead:
      "Six questions run against 81,292 paragraphs from DG SANTE's audit " +
      "reports. Answers are always verbatim quotations with country, " +
      "reference and paragraph number.",
    banner:
      "Retrieval finds where a topic is discussed. What was concluded " +
      "shows only in the quotation, so read it.",
    examplesHeading: "Example questions",
    similarity: "similarity",
    noAnswers:
      "No paragraph above the similarity threshold. An empty answer stands " +
      "as an empty answer and is never filled with a guess.",
    matning: {
      heading: "Why the search box is gone",
      body: [
        "Retrieval was measured on 26 October 2026 against 2,115 questions " +
          "built from the citation graph, each with 3.54 correct paragraphs " +
          "on average. Three methods were tried. BM25 finds at least one " +
          "correct paragraph among ten for 49.6 per cent of the questions. " +
          "Dense vector search manages 31.4 per cent. The hybrid that " +
          "stood here managed 45.2 per cent, worse than plain BM25 on " +
          "every figure, " +
          "and a reranker on top of it did worse still.",
        "The condition was written before the measurement: a search box that " +
          "does not beat plain BM25 goes. It is gone, and the service that " +
          "answered is deleted. The six example answers below remain, because " +
          "they are run through the same code and can be checked against the " +
          "source.",
        "One concrete outcome: the word debeaking stands in three paragraphs " +
          "of the corpus, and the box returned nothing for it. The figures " +
          "are in data/retrieval_matning.json and " +
          "data/retrieval_omrankning.json, the questions in " +
          "data/retrieval_eval.jsonl.",
      ],
    },
  },
  metod: {
    title: "Method",
    lead:
      "The protocol, the event log, the decisions and their reasons. " +
      "Everything needed to repeat the measurement.",
    ai: {
      heading: "AI assistance",
      body:
        "Collection, logging and analysis are AI-assisted, and ADR-0014 " +
        "sets out the division of work with dates. An AI agent (Claude, " +
        "via Claude Code) has written the pipeline code and the tests, " +
        "built the dimensional model and the website, prepared the drafts " +
        "of requests, letters and texts, and kept the protocol log. The " +
        "person has made every scoping decision, settled the templates and " +
        "the protocol, read every request and every letter before it went " +
        "out, and sent all 43 requests. Every log row and published " +
        "figure is reviewed by the person before it is committed. No figure " +
        "on this site has a language model as its source; everything " +
        "traces to a source document with a checksum.",
    },
    avvikelser: {
      heading: "Deviations from the pre-registration",
      note:
        "The measures and the hypothesis were timestamped in the repository " +
        "before any request was sent. Five points could not be carried out " +
        "as written. The first three concern the measures and the " +
        "hypothesis. The last two concern the collection. They stand here, " +
        "on top, with what was done instead.",
      items: [
        {
          title: "The field measure could not be computed literally",
          body:
            "Redaction was pre-registered as masked area plus masked " +
            "fields. The documents are running prose and carry no field " +
            "structure, so the field half cannot be computed. It was " +
            "replaced on 17 August 2026 by a measure of covered content, " +
            "decided in ADR-0017, and the outcome was a null result. No " +
            "document hides body text under a light covering. Of the 494 " +
            "hidden characters, 236 are a page header under the authority's " +
            "own white box. The other 258 sit in the OCR layer of three " +
            "Norrbotten documents, beneath the page image, so the measure " +
            "counts them as hidden. One of the three is flagged for that " +
            "reason, though nothing in it is masked.",
        },
        {
          title: "The area measure points the wrong way for one technique",
          body:
            "Where the text under the blacking has been removed, the area " +
            "measures how the boxes were drawn. It says nothing about how " +
            "much is held back. For that technique the character count is " +
            "the better measure. The limit belongs to the pre-registered area " +
            "figure and is to be read beside every area number.",
        },
        {
          title: "Within counties, the deficiency share cannot be split by notice status",
          body:
            "The pre-registration asks both for the correlation across " +
            "counties and for the difference in deficiency share between " +
            "unannounced and announced inspections within county, species " +
            "and inspection type. Across counties, the test does not separate " +
            "a weak positive correlation from none. Within counties, the " +
            "difference needs the notice field crossed with the deficiency " +
            "field. That extract was not released. A null-result text written " +
            "in advance asserts the outcome of a test that was never made. It " +
            "was struck in August 2026 and is not reproduced. On 8 December " +
            "2026 the Board delivered reports that sum the answers per " +
            "checkpoint without tying any answer to an inspection. A " +
            "comparison within counties was therefore made with the share of " +
            "No answers among assessed checkpoints, for routine inspections of " +
            "cattle and without a split by inspection type. Its measure was " +
            "pre-registered in the protocol's twelfth application note before " +
            "the answers were read, except in Stockholm's two tables for " +
            "pre-announced inspections, which the note names. The outcome is " +
            "on the Sweden page.",
        },
        {
          title: "The reserve route for request C is not used",
          body:
            "The protocol said request C would go to the 21 county " +
            "administrative boards if the Board of Agriculture's refusal " +
            "stood in the court of appeal. The Administrative Court of " +
            "Appeal in Jönköping rejected the appeal on 19 November 2026. The " +
            "wave is still not sent. The notice status and the deficiency " +
            "are recorded in the same register at the Board, which decided " +
            "that they cannot be produced together with routine measures, so " +
            "the counties would most likely give the same refusal. The " +
            "pre-registered comparison of the deficiency share within " +
            "counties therefore remains untested. The reasons are in the " +
            "protocol's tenth application note. A replacement using the share " +
            "of No answers was tested instead on the Board's reports of 8 " +
            "December 2026, under the twelfth application note.",
        },
        {
          title: "The register table was not in the packets",
          body:
            "The extract from the Board of Agriculture's register was put on " +
            "the Sweden page on 27 October 2026, the day after publication, and " +
            "the reading of the inspection mix followed on 30 October. The data " +
            "files were public from the first day. The packets of 2 October said " +
            "they carried what would be published about each authority. The " +
            "counties' rows from the register were not among it, so the counties " +
            "have not received them with time to reply. The figures come from " +
            "the Board's own extract, the table carries no assessment of any " +
            "county, and the decision is logged. If a county writes, its reply " +
            "is published in full.",
        },
      ],
    },
    adr: {
      heading: "Decision log (ADR)",
      note:
        "Every method and architecture decision is dated and documented " +
        "with its reasons and rejected alternatives.",
    },
    log: {
      heading: "Event log",
      note:
        "The log is kept as the collection runs. Each row is one event " +
        "with a verified timestamp; nothing is written after the fact. " +
        "Entries are in Swedish, the language of the record.",
      countLabel: "events up to and including",
      filterLabel: "Filter by authority",
      all: "All authorities",
      headers: {
        date: "Date",
        time: "Time",
        channel: "Channel",
        authority: "Authority",
        request: "Request",
        event: "Event",
        note: "Note",
      },
    },
  },
  om: {
    title: "About the measurement and who made it",
    lead:
      "Every request carried my name and my email address, so the " +
      "authorities have known who was asking since 3 August 2026.",
    body: [
      "My name is Martin Blomqvist and I work as a data scientist. I sent " +
        "the 43 requests, read and signed every letter before it went, and " +
        "handled every reply under the protocol. The collection, the logging " +
        "and the analysis were done with AI assistance, declared and dated on " +
        "the method page. No fact in the material has a language model as its " +
        "source.",
      "A named request stands as decision 3 in the project log, written " +
        "before any letter went out. An appeal requires a party, an email " +
        "address is not anonymous in any case, and the same sender to all 22 " +
        "authorities removes the sender as a variable. Anonymous requests are " +
        "protected by the constitution, but they would have made the refusal " +
        "branch of the measurement impossible to pursue.",
      "Nobody commissioned or funded the work. The budget is zero kronor, so " +
        "no fee was accepted whatever the amount, and none has been paid. " +
        "Officials are never named in the material; where a decision names " +
        "its decision-maker and its rapporteur, the role is written instead.",
      "I want to know about errors in the material. Send the corrected fact " +
        "and where it comes from, so that the correction is made in the " +
        "underlying data and reaches the text from there, logged with its date.",
    ],
    linksHeading: "Other work",
    links: [
      {
        label: "github.com/MartinBlomqvistDev",
        href: "https://github.com/MartinBlomqvistDev",
        note: "The code repositories, this project's among them.",
      },
      {
        label: "linkedin.com/in/martin-blomqvist",
        href: "https://www.linkedin.com/in/martin-blomqvist",
        note: "Professional background and earlier work.",
      },
      {
        label: "kattochkod.se",
        href: "https://kattochkod.se",
        note:
          "The consultancy I run, unconnected to this measurement. " +
          "The site is in Swedish.",
      },
      {
        label: "huggingface.co/MartinBlomqvist",
        href: "https://huggingface.co/MartinBlomqvist",
        note: "Datasets and models, among them this measurement's aggregates.",
      },
    ],
    photoAlt: "Martin Blomqvist",
    contactHeading: "Contact",
    contact: "cm.blomqvist@gmail.com",
  },
};
