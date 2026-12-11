import type { MixLabels } from "@/components/mix";
/**
 * The shape both languages must fill. The rule of the house: never edit one
 * language without the other, and never put copy in components.
 */
export type PageCopy = {
  title: string;
  lead: string;
};

export type Copy = {
  locale: "sv" | "en";
  site: {
    name: string;
    tagline: string;
    description: string;
    navLabel: string;
    cardAlt: string;
    repo: string;
  };
  nav: { href: string; label: string }[];
  languageSwitch: { href: string; label: string };
  themeToggle: string;
  footer: {
    privacy: string;
    source: string;
    repo: { label: string; text: string };
    dataset: { label: string; text: string; href: string };
  };
  home: {
    title: string;
    kicker: string;
    lead: string;
    swedenHeading?: string;
    euHeading?: string;
    swedenLabels?: {
      classA: string;
      classB: string;
      paid: string;
      paidValue: string;
    };
    numberLabels: {
      audits: string;
      recommendations: string;
      citationsResolved: string;
    };
    chain: {
      heading: string;
      intro: string;
      steps: {
        figure: string;
        rows: string;
        paragraph: string;
        document: string;
      };
      figureLead: string;
      toCountry: string;
    };
  };
  sverige?: PageCopy & {
    design: { heading: string; body: string };
    processNote: string;
    resultat: {
      heading: string;
      note: string;
      classLabel: string;
      documents: string;
      masked: string;
      authorities: string;
      classes: { A: string; B: string };
      contrast: string;
      contrastException: string;
      contrastNoException: string;
    };
    kontrastDiagram: {
      heading: string;
      note: string;
      reports: string;
      decisions: string;
      countsNote: string;
      rowTitle: string;
      versus: string;
      limit: string;
    };
    lanJamforelse: {
      heading: string;
      note: string;
      classHeading: { A: string; B: string };
      caption: string;
      intervalNote: string;
      separated: string;
      headers: {
        place: string;
        authority: string;
        documents: string;
        share: string;
        interval: string;
      };
    };
    par: {
      heading: string;
      note: string;
      finding: string;
      limit: string;
    };
    bilagor: {
      heading: string;
      note: string;
      finding: string;
      limit: string;
    };
    register: {
      heading: string;
      lead: string;
      tablesHeading: string;
      note: string;
      reading: string;
      hypothesis: string;
      outcome: string;
      limits: string[];
      mix: MixLabels & {
        heading: string;
        reading: string;
        swing: string;
        bounds: string;
        direction: string;
      };
      species: Record<string, string>;
      categories: Record<"rutin" | "alla", string>;
      headers: {
        county: string;
        unannounced: string;
        deficiency: string;
        n: string;
      };
      associations: {
        heading: string;
        headers: {
          species: string;
          year: string;
          category: string;
          counties: string;
          rho: string;
          p: string;
        };
      };
      /**
       * Tillämpningsnot 12. The outcome paragraphs are the note's pre-written
       * text and come first; figures in braces are filled from the export.
       */
      within: {
        heading: string;
        outcome: string[];
        figures: string;
        explanationsLead: string;
        explanations: string[];
        sources: string;
      };
    };
    notShown: { heading: string; items: string[] };
    overview: {
      heading: string;
      sent: string;
      files: string;
      deliveringAuthorities: string;
      feeNotices: string;
      feeStopped: string;
      paid: string;
      paidValue: string;
    };
    wordings: {
      heading: string;
      note: string;
      items: { label: string; text: string }[];
    };
    feeStopped: {
      heading: string;
      note: string;
      noCopies: string;
      laterDelivered: string;
    };
    toHandlingar: string;
  };
  jamforelse: PageCopy & {
    table: {
      caption: string;
      country: string;
      audits: string;
      recommendations: string;
      shareBasis: string;
      shareAnswered: string;
    };
    notShown: { title: string; body: string };
    charts: {
      tableView: string;
      of: string;
      byYear: { title: string; note: string };
      basis: { title: string };
      answered: { title: string };
      chain: { title: string; note: string };
      yearHeader: string;
      shareHeader: string;
    };
  };
  chain: {
    sourceDocument: string;
    checksum: string;
    recommendationLabel: string;
    recommendationsCount: string;
    legalBasis: string;
    citesHeading: string;
    unresolved: string;
    responseHeading: string;
    backToTable: string;
  };
  uppslag: PageCopy & {
    banner: string;
    examplesHeading: string;
    similarity: string;
    noAnswers: string;
    matning: { heading: string; body: string[] };
  };
  metod: PageCopy & {
    ai: { heading: string; body: string };
    avvikelser: {
      heading: string;
      note: string;
      items: { title: string; body: string }[];
    };
    adr: { heading: string; note: string };
    log: {
      heading: string;
      note: string;
      countLabel: string;
      filterLabel: string;
      all: string;
      headers: {
        date: string;
        time: string;
        channel: string;
        authority: string;
        request: string;
        event: string;
        note: string;
      };
    };
  };
  om?: PageCopy & {
    body: string[];
    photoAlt: string;
    linksHeading: string;
    links: { label: string; href: string; note: string }[];
    contactHeading: string;
    contact: string;
  };
  handlingar?: PageCopy & {
    tavla: {
      heading: string;
      note: string;
      classWord: string;
      documents: string;
      masked: string;
      rowDocuments: string;
      rowMasked: string;
      utanMatning: Record<
        "avgiftsstoppad" | "statistik",
        { short: string; long: string }
      >;
      merged: string;
      area: string;
      interval: string;
      place: string;
      placeOf: string;
      reply: {
        heading: string;
        none: string;
        kinds: { autosvar: string; besked: string; substantiellt: string };
        from: string;
        subject: string;
        attachments: string;
        omitted: string;
        message: string;
        context: string;
        contextLink: string;
      };
      packet: { heading: string; note: string; sent: string; read: string };
      thread: {
        heading: string;
        note: string;
        none: string;
        fromAuthority: string;
        fromMe: string;
      };
      letters: {
        subject: string;
        omitted: string;
        message: string;
        attachments: string;
        repeats: string;
        messagesWord: string;
      };
      sent: {
        missing: string;
        packet: string;
        days: string;
        request: string;
        to: string;
        subject: string;
        omitted: string;
        message: string;
      };
    };
    domstolar: { heading: string; note: string };
    deliveries: {
      heading: string;
      note: string;
      fileWord: string;
      filesWord: string;
      headers: { file: string; bytes: string; sha256: string };
    };
  };
  data?: PageCopy & {
    note: string;
    repo: { before: string; label: string; href: string; after: string };
    headers: { file: string; rows: string; bytes: string; description: string };
    missing: string;
    groups: {
      heading: string;
      note: string;
      files: { path: string; beskrivning: string }[];
    }[];
    licence: {
      heading: string;
      body: string;
      dataset: { before: string; label: string; href: string; after: string };
    };
  };
};
