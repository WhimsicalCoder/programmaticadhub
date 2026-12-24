import { useState, useEffect, useCallback, useRef } from "react";

interface Term {
  term: string;
  definition: string;
  category: string;
}

interface Question {
  correct: Term;
  options: Term[];
  correctIdx: number;
}

interface BidRequest {
  publisher: string;
  format: string;
  floorCpm: string;
  bidId: string;
}

interface Feedback {
  type: "win" | "loss" | "timeout";
  reward?: number;
  timeBonus?: number;
  correctTerm?: string;
  cost?: number;
  picked?: string;
}

interface HistoryEntry {
  term: string;
  result: "win" | "loss" | "timeout";
  category: string;
}

const TERMS: Term[] = [
  { term: "Programmatic Advertising", definition: "Automated buying and selling of digital ad inventory using software, algorithms, and real-time data — replacing manual negotiation", category: "Core" },
  { term: "RTB", definition: "Auction process where ad impressions are bought and sold in milliseconds as a page loads", category: "Core" },
  { term: "Ad Auction", definition: "The instantaneous competitive process where multiple advertisers bid for a single ad impression", category: "Core" },
  { term: "First-Price Auction", definition: "Winner pays exactly what they bid — now the dominant auction model across most major exchanges", category: "Core" },
  { term: "Second-Price Auction", definition: "Winner pays the second-highest bid + $0.01 — largely legacy since most exchanges shifted to first-price by 2019–2020", category: "Core" },
  { term: "Bid Shading", definition: "DSP technique that reduces bids in first-price auctions toward estimated clearing price to avoid overpaying", category: "Core" },
  { term: "Clearing Price", definition: "The final price at which an impression is sold in an auction", category: "Core" },
  { term: "Floor Price", definition: "Minimum CPM a publisher will accept for their inventory — can be static or dynamic", category: "Core" },
  { term: "DSP", definition: "Platform used by advertisers/buyers to purchase ad inventory programmatically across multiple exchanges", category: "Infrastructure" },
  { term: "SSP", definition: "Platform used by publishers to manage, sell, and optimize their ad inventory", category: "Infrastructure" },
  { term: "Ad Exchange", definition: "Virtual marketplace where SSPs and DSPs connect to buy/sell inventory in real time", category: "Infrastructure" },
  { term: "Ad Server", definition: "Technology used by advertisers and publishers to serve, track, and report on ads", category: "Infrastructure" },
  { term: "Ad Network", definition: "Platform that aggregates publisher inventory and sells it to advertisers — less prominent in modern programmatic but still exists", category: "Infrastructure" },
  { term: "DMP", definition: "Platform that collects and organizes audience data to improve ad targeting — being gradually replaced by CDPs post-cookie", category: "Infrastructure" },
  { term: "CDP", definition: "Integrates with DSPs to collect and activate first-party data for campaign optimization", category: "Infrastructure" },
  { term: "Trading Desk", definition: "Team or platform managing programmatic ad buying on behalf of advertisers", category: "Infrastructure" },
  { term: "Independent Trading Desk", definition: "Independently owned company specializing in programmatic buying across multiple platforms — not tied to a holding company", category: "Infrastructure" },
  { term: "CPM", definition: "Cost per 1,000 ad impressions — the standard pricing unit in programmatic", category: "Pricing" },
  { term: "eCPM", definition: "Total revenue divided by total impressions × 1,000 — measures actual yield regardless of pricing model", category: "Pricing" },
  { term: "RPM", definition: "Publisher-side metric: revenue earned per 1,000 pageviews", category: "Pricing" },
  { term: "CPC", definition: "Advertiser pays only when a user clicks the ad", category: "Pricing" },
  { term: "CPA", definition: "Advertiser pays per completed conversion or action", category: "Pricing" },
  { term: "CPV", definition: "Pricing model for video ads — advertiser pays only when ad is viewed, typically 30 seconds or completion", category: "Pricing" },
  { term: "ROAS", definition: "Revenue generated divided by ad spend — measures campaign efficiency", category: "Pricing" },
  { term: "Win Rate", definition: "Percentage of auctions won vs. total bids submitted", category: "Pricing" },
  { term: "Fill Rate", definition: "Percentage of ad requests that are successfully filled with an ad", category: "Pricing" },
  { term: "Viewability", definition: "Whether an ad was actually seen — 50% of pixels visible for 1+ second for display, 2+ seconds for video", category: "Pricing" },
  { term: "CTR", definition: "Clicks divided by Impressions — measures ad engagement", category: "Pricing" },
  { term: "GRP", definition: "Measure of campaign size relative to total target audience — 1 GRP = reaching 1% of the target audience one time", category: "Pricing" },
  { term: "Media CPM", definition: "The CPM paid purely for the media placement itself, excluding agency fees, data costs, tech fees, and ad serving costs", category: "Pricing" },
  { term: "Open Auction", definition: "Any advertiser can bid on available inventory in real time — highest volume, lowest price, least control", category: "Deals" },
  { term: "PMP", definition: "Invite-only auction where publishers offer premium inventory to select buyers — higher CPMs but better quality", category: "Deals" },
  { term: "Preferred Deal", definition: "Non-guaranteed, fixed-price deal — buyer gets first look before inventory goes to open auction", category: "Deals" },
  { term: "Programmatic Guaranteed", definition: "Reserved inventory at a fixed price and impression volume — closest to traditional direct buying, transacted programmatically", category: "Deals" },
  { term: "Deal ID", definition: "Unique identifier assigned to a PMP or PG deal so DSPs can target it specifically", category: "Deals" },
  { term: "Programmatic Direct", definition: "Programmatic transaction between a publisher and advertiser with guaranteed inventory — encompasses PG and other direct-sold formats", category: "Deals" },
  { term: "Behavioral Targeting", definition: "Targeting users based on past browsing, purchases, and online behavior — increasingly restricted by privacy regulations", category: "Targeting" },
  { term: "Contextual Targeting", definition: "Matching ads to page content rather than user data — growing in importance as third-party cookies phase out", category: "Targeting" },
  { term: "Retargeting", definition: "Re-engaging users who previously visited a site or interacted with an ad", category: "Targeting" },
  { term: "Audience Segmentation", definition: "Dividing users into groups based on demographics, interests, or behavior for targeted ad delivery", category: "Targeting" },
  { term: "Lookalike Audiences", definition: "Targeting new users who share traits with your existing customers — modeled from first-party data", category: "Targeting" },
  { term: "Geo-Targeting", definition: "Serving ads based on user location — country, city, zip code, or radius", category: "Targeting" },
  { term: "Frequency Cap", definition: "Limit on how many times one user sees a specific ad within a time period — critical for managing ad fatigue", category: "Targeting" },
  { term: "Dayparting", definition: "Scheduling ads to run only during specific times of day or days of week", category: "Targeting" },
  { term: "Display Ads", definition: "Standard banner ads in IAB sizes — 728×90, 300×250, 160×600, 320×50, etc.", category: "Formats" },
  { term: "Native Ads", definition: "Ads styled to match the surrounding content — less intrusive, typically higher engagement", category: "Formats" },
  { term: "Video Ads", definition: "Pre-roll, mid-roll, post-roll, or outstream video ad units", category: "Formats" },
  { term: "VAST", definition: "IAB standard protocol for serving video ads — VAST 4.3 is the current latest version", category: "Formats" },
  { term: "VPAID", definition: "Video Player Ad Interface Definition — enabled interactive video ads, now deprecated by the IAB in favor of SIMID", category: "Formats" },
  { term: "SIMID", definition: "IAB replacement for VPAID — enables interactive video ad experiences with better security and cross-platform support", category: "Formats" },
  { term: "Rich Media", definition: "Interactive ad formats with video, audio, or expandable elements", category: "Formats" },
  { term: "CTV (Format)", definition: "Programmatic ads served on smart TVs and streaming devices", category: "Formats" },
  { term: "OTT", definition: "Video content delivered via internet, bypassing traditional cable — ad-supported versions use programmatic", category: "Formats" },
  { term: "DOOH (Format)", definition: "Programmatic ads on digital billboards and screens in public spaces", category: "Formats" },
  { term: "AVOD (Format)", definition: "Advertising Video on Demand — free streaming content monetized through ads", category: "Formats" },
  { term: "Cookie", definition: "Small browser file used to track users and enable targeting — third-party cookies being phased out across major browsers", category: "Privacy" },
  { term: "Third-Party Cookie", definition: "Tracking cookie set by an external domain — was central to programmatic targeting, now deprecated in most browsers", category: "Privacy" },
  { term: "First-Party Data", definition: "Data collected directly by a publisher or advertiser from their own users — increasingly valuable as third-party signals decline", category: "Privacy" },
  { term: "UID2", definition: "Privacy-conscious open-source identity solution using hashed and encrypted emails to replace third-party cookies", category: "Privacy" },
  { term: "Clean Room", definition: "Secure environment where two parties match first-party data without exposing raw user data to each other", category: "Privacy" },
  { term: "GDPR", definition: "EU General Data Protection Regulation governing data privacy and consent for advertising", category: "Privacy" },
  { term: "CPRA", definition: "California Privacy Rights Act — US state-level privacy law affecting ad targeting and data collection", category: "Privacy" },
  { term: "PII", definition: "Personally Identifiable Information — any data that can identify a specific individual, tightly regulated in ad tech", category: "Privacy" },
  { term: "CMP", definition: "Consent Management Platform — tool managing user consent for data collection under GDPR/CPRA", category: "Privacy" },
  { term: "Contextual Targeting (Privacy)", definition: "Targeting based on page content alone, without user data — growing as the primary post-cookie targeting method", category: "Privacy" },
  { term: "Brand Safety", definition: "Ensuring ads don't appear next to harmful or inappropriate content", category: "Safety" },
  { term: "Ad Fraud", definition: "Invalid traffic — bots, click farms — inflating impressions or clicks fraudulently, costs the industry billions annually", category: "Safety" },
  { term: "IVT", definition: "Non-human traffic — includes general (GIVT) like bots and crawlers, and sophisticated (SIVT) like click farms and ad injection", category: "Safety" },
  { term: "Sellers.json (Safety)", definition: "IAB-standard file SSPs use to declare authorized sellers of their inventory", category: "Safety" },
  { term: "Ads.txt (Safety)", definition: "IAB-standard text file publishers use to authorize digital sellers — prevents domain spoofing and unauthorized reselling", category: "Safety" },
  { term: "Attribution", definition: "Determining which ad touchpoints contributed to a conversion", category: "Safety" },
  { term: "Brand Lift", definition: "Measuring how advertising affects brand awareness, recall, and perception — typically via control/exposed survey methodology", category: "Safety" },
  { term: "Viewability Rate", definition: "Percentage of served ads that met the viewability threshold", category: "Safety" },
  { term: "OpenRTB", definition: "IAB open standard protocol for real-time bidding communication between DSPs and SSPs — current version is 2.6", category: "Technical" },
  { term: "Bid Request", definition: "Signal sent by SSP to DSPs containing impression data — site, user, device, floor price — and asking for bids", category: "Technical" },
  { term: "Bid Response", definition: "DSP reply to a bid request — contains bid price, creative data, and advertiser information", category: "Technical" },
  { term: "Header Bidding", definition: "Publishers offer inventory to multiple SSPs simultaneously before the ad server call — client-side via Prebid.js or server-side", category: "Technical" },
  { term: "Prebid.js", definition: "Open-source header bidding wrapper — the industry-standard client-side implementation", category: "Technical" },
  { term: "Ad Tag", definition: "Snippet of code placed on a webpage that calls the ad server to load an ad", category: "Technical" },
  { term: "Pixel", definition: "1×1 image or JavaScript code used for tracking conversions or building audiences", category: "Technical" },
  { term: "Latency", definition: "Delay in the ad auction/loading process — impacts fill rate, win rate, and user experience", category: "Technical" },
  { term: "Passback", definition: "When an ad server passes the request to another network if the primary fails to fill — creates a daisy-chain waterfall", category: "Technical" },
  { term: "CTV", definition: "Internet-connected televisions that stream content via apps — includes smart TVs and streaming devices like Roku, Fire TV, Apple TV", category: "CTV" },
  { term: "OTT (CTV)", definition: "Video content delivered over the internet, bypassing traditional cable/satellite distribution", category: "CTV" },
  { term: "AVOD", definition: "Free streaming content monetized through ads — viewers watch for free, publishers earn from programmatic ad revenue", category: "CTV" },
  { term: "SVOD", definition: "Paid subscription streaming — many SVOD platforms now offer ad-supported lower-price tiers", category: "CTV" },
  { term: "FAST", definition: "Linear-style streaming channels that run ads — increasingly bundled into major smart TV platforms and programmatically monetized", category: "CTV" },
  { term: "Linear TV", definition: "Traditional scheduled broadcast/cable TV — being disrupted by CTV and streaming", category: "CTV" },
  { term: "Addressable TV", definition: "Serving different ads to different households watching the same program — enabled by set-top boxes and smart TV data", category: "CTV" },
  { term: "ACR", definition: "Automatic Content Recognition — smart TV technology that identifies what a user is watching for targeting and measurement", category: "CTV" },
  { term: "VAST for CTV", definition: "Standard VAST protocol adapted for CTV environments — VAST 4.3 is the current latest version", category: "CTV" },
  { term: "Ad Pod", definition: "A sequence of multiple ads in a single commercial break — standard in CTV/streaming ad experiences", category: "CTV" },
  { term: "Competitive Separation", definition: "Rule preventing two competing brands from appearing in the same ad pod", category: "CTV" },
  { term: "Co-Viewing", definition: "Multiple people watching the same CTV screen — complicates individual audience measurement and inflates per-person impression counts", category: "CTV" },
  { term: "HbbTV", definition: "Hybrid Broadcast Broadband TV — European standard enabling interactive and addressable TV ads over broadband-connected TVs", category: "CTV" },
  { term: "DAI", definition: "Dynamic Ad Insertion — technology that inserts ads dynamically into video streams in real time, replacing static ad breaks", category: "CTV" },
  { term: "SSAI", definition: "Server-Side Ad Insertion — ads stitched server-side into video stream, bypasses ad blockers, seamless playback, dominant in CTV", category: "CTV" },
  { term: "CSAI", definition: "Client-Side Ad Insertion — ad loaded separately on user's device, more vulnerable to blocking but allows interactive formats", category: "CTV" },
  { term: "Reach & Frequency (CTV)", definition: "Measuring unduplicated audience reach and how often they saw an ad — critical for cross-platform exposure management", category: "CTV" },
  { term: "Cross-Screen Measurement", definition: "Attribution methodology connecting ad exposure across CTV, mobile, desktop, and linear TV into unified reporting", category: "CTV" },
  { term: "Household Graph", definition: "Data map connecting devices within a single household — used for unified targeting, frequency management, and measurement", category: "CTV" },
  { term: "Incremental Reach", definition: "New unique audience reached by CTV that wasn't reached by linear TV buys — key metric for justifying CTV investment", category: "CTV" },
  { term: "DOOH", definition: "Digitally displayed ads in public spaces — billboards, transit screens, retail displays, airports", category: "DOOH" },
  { term: "OOH", definition: "Broader category including all static and digital advertising in public spaces", category: "DOOH" },
  { term: "pDOOH", definition: "DOOH inventory bought and sold programmatically via DSPs and SSPs in real time", category: "DOOH" },
  { term: "Screen Network", definition: "A group of DOOH screens managed by one operator — sold as a package to advertisers", category: "DOOH" },
  { term: "Dwell Time", definition: "Average time a person spends within view of a DOOH screen — key metric for estimating attention and engagement", category: "DOOH" },
  { term: "Impressions (DOOH)", definition: "Estimated number of people who saw a DOOH ad — modeled from mobile location data and foot traffic sensors, not clicks", category: "DOOH" },
  { term: "Audience Multiplier", definition: "Factor applied to physical location traffic data to estimate ad exposures per play — supplemented by mobile location data and modeled methodologies", category: "DOOH" },
  { term: "Play", definition: "Single instance of an ad being displayed on a DOOH screen", category: "DOOH" },
  { term: "Loop", definition: "The cycle of ads playing in rotation on a DOOH screen — e.g., a 60-second loop with 4 × 15s spots", category: "DOOH" },
  { term: "Share of Voice", definition: "Percentage of total loop time a brand's ads occupy on a screen or network", category: "DOOH" },
  { term: "Geofencing", definition: "Creating a virtual boundary around a location to trigger mobile retargeting after DOOH exposure", category: "DOOH" },
  { term: "Moment-Based Buying", definition: "Triggering DOOH ads based on real-time conditions — weather, time of day, sports scores, traffic", category: "DOOH" },
  { term: "Trigger-Based Creative", definition: "Dynamic DOOH creatives that change based on live data feeds — temperature, events, stock prices", category: "DOOH" },
  { term: "Place-Based Media", definition: "DOOH screens in specific venue types — gyms, bars, doctors' offices, grocery stores", category: "DOOH" },
  { term: "Transit Advertising", definition: "DOOH screens in buses, subways, train stations, and airports", category: "DOOH" },
  { term: "Programmatic Guaranteed (DOOH)", definition: "Reserved DOOH plays at a fixed price — mirrors PG deals in display programmatic", category: "DOOH" },
  { term: "DPAA", definition: "Digital Place-Based Advertising Association — industry body for DOOH standards and advocacy", category: "DOOH" },
  { term: "OpenDirect (DOOH)", definition: "IAB standard for programmatic direct buying of DOOH inventory", category: "DOOH" },
  { term: "Geopath", definition: "US industry body providing DOOH audience measurement and location data standards — uses mobile location data and modeled impressions", category: "DOOH" },
  { term: "SPO", definition: "Supply Path Optimization — reducing the number of supply paths to reach inventory, cutting fees, latency, and fraud risk", category: "SPO" },
  { term: "DPO", definition: "Demand Path Optimization — publisher-side equivalent of SPO, reducing DSPs/buyers to streamline auction complexity and improve yield", category: "SPO" },
  { term: "Supply Path", definition: "The full chain of intermediaries between an advertiser's DSP bid and a publisher's impression", category: "SPO" },
  { term: "Hops", definition: "Number of intermediary platforms a bid passes through — fewer hops = cleaner path, lower fees, less fraud risk", category: "SPO" },
  { term: "Reseller", definition: "An SSP or intermediary that sells inventory it doesn't directly own — declared in sellers.json", category: "SPO" },
  { term: "Direct Seller", definition: "An entity that owns or directly controls the inventory it sells — preferred in SPO", category: "SPO" },
  { term: "Sellers.json", definition: "IAB-standard file hosted by SSPs declaring who is authorized to sell their inventory — key SPO audit tool", category: "SPO" },
  { term: "Ads.txt", definition: "IAB publisher-side file declaring authorized digital sellers — paired with sellers.json for full supply chain transparency", category: "SPO" },
  { term: "App-ads.txt", definition: "Mobile app equivalent of ads.txt — declared in the developer's app store domain", category: "SPO" },
  { term: "SupplyChain Object", definition: "OpenRTB schain field showing every node in the supply chain from publisher to DSP — enables full path auditing", category: "SPO" },
  { term: "Authorized Seller", definition: "An entity explicitly listed in a publisher's ads.txt as permitted to sell their inventory", category: "SPO" },
  { term: "Unauthorized Reselling", definition: "Selling publisher inventory without explicit authorization — a major source of ad fraud and wasted spend", category: "SPO" },
  { term: "Domain Spoofing", definition: "Fraudulent practice where low-quality inventory is disguised as premium publisher inventory", category: "SPO" },
  { term: "Bid Duplication", definition: "Same impression bid request sent to a DSP multiple times through different paths — inflates auction competition", category: "SPO" },
  { term: "Fee Transparency", definition: "Disclosure of how much each intermediary takes from the advertiser's CPM before the publisher receives payment", category: "SPO" },
  { term: "Take Rate", definition: "Percentage of CPM an intermediary retains — typically 10–20% per SSP, though full chain can consume 40–60%+ of total spend", category: "SPO" },
  { term: "Net CPM", definition: "What a publisher actually receives after all intermediary fees are deducted from gross CPM", category: "SPO" },
  { term: "Gross CPM", definition: "The full price an advertiser pays before any fees are taken by SSPs or other intermediaries", category: "SPO" },
  { term: "MFA", definition: "Made for Advertising — low-quality sites designed to generate ad revenue with little real content, ~15% of programmatic spend", category: "SPO" },
  { term: "Curated Marketplace", definition: "Pre-vetted premium supply paths packaged by SSPs — combining inventory quality with audience data", category: "SPO" },
  { term: "Deal Curation", definition: "SSP or data provider packages specific inventory + audience data into a Deal ID for targeted buying", category: "SPO" },
  { term: "Preferred SSP", definition: "A DSP's designated primary SSP for a specific publisher — outcome of SPO negotiations", category: "SPO" },
  { term: "Inventory Quality", definition: "Measure of supply legitimacy including viewability, brand safety, fraud rate, and audience accuracy", category: "SPO" },
  { term: "Bid Landscape", definition: "Data showing how bids are distributed across auctions — used by traders for SPO decisions and bid optimization", category: "SPO" },
  { term: "Log-Level Data", definition: "Raw impression-level auction data from SSPs — critical for SPO analysis, supply path auditing, and fee transparency", category: "SPO" },
];

const CATEGORIES = [...new Set(TERMS.map(t => t.category))];

const CAT_COLORS: Record<string, { bg: string; accent: string; dim: string }> = {
  Core: { bg: "#0a0a0a", accent: "#00ff88", dim: "#00ff8830" },
  Infrastructure: { bg: "#0a0a0a", accent: "#00d4ff", dim: "#00d4ff30" },
  Pricing: { bg: "#0a0a0a", accent: "#ff6b35", dim: "#ff6b3530" },
  Deals: { bg: "#0a0a0a", accent: "#ffd700", dim: "#ffd70030" },
  Targeting: { bg: "#0a0a0a", accent: "#ff44cc", dim: "#ff44cc30" },
  Formats: { bg: "#0a0a0a", accent: "#8b5cf6", dim: "#8b5cf630" },
  CTV: { bg: "#0a0a0a", accent: "#06b6d4", dim: "#06b6d430" },
  DOOH: { bg: "#0a0a0a", accent: "#f97316", dim: "#f9731630" },
  SPO: { bg: "#0a0a0a", accent: "#ef4444", dim: "#ef444430" },
  Privacy: { bg: "#0a0a0a", accent: "#a78bfa", dim: "#a78bfa30" },
  Safety: { bg: "#0a0a0a", accent: "#34d399", dim: "#34d39930" },
  Technical: { bg: "#0a0a0a", accent: "#60a5fa", dim: "#60a5fa30" },
};

const PUBLISHERS = [
  "nytimes.com", "espn.com", "cnn.com", "weather.com", "hulu.com",
  "bloomberg.com", "twitch.tv", "reddit.com", "spotify.com", "peacock.com",
  "forbes.com", "wired.com", "bbc.com", "tubi.tv", "pluto.tv",
];

const FORMATS = ["Display 300×250", "Display 728×90", "Video Pre-Roll", "CTV :30", "Native In-Feed", "DOOH Billboard", "Video Mid-Roll", "Display 160×600"];

function shuffle<T>(arr: T[]): T[] {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

function generateBidRequest(): BidRequest {
  return {
    publisher: PUBLISHERS[Math.floor(Math.random() * PUBLISHERS.length)],
    format: FORMATS[Math.floor(Math.random() * FORMATS.length)],
    floorCpm: (Math.random() * 8 + 1).toFixed(2),
    bidId: Math.random().toString(36).substring(2, 10).toUpperCase(),
  };
}

function generateQuestion(allTerms: Term[], usedIndices: Set<number>): Question {
  let available = allTerms.map((_, i) => i).filter(i => !usedIndices.has(i));
  if (available.length === 0) {
    usedIndices.clear();
    available = allTerms.map((_, i) => i);
  }
  const correctIdx = available[Math.floor(Math.random() * available.length)];
  const correct = allTerms[correctIdx];
  const wrongPool = allTerms.filter((_, i) => i !== correctIdx);
  const wrongs = shuffle(wrongPool).slice(0, 3);
  const options = shuffle([correct, ...wrongs]);
  return { correct, options, correctIdx };
}

const TIMER_DURATION = 12;

export default function AuctionSimulator() {
  const [screen, setScreen] = useState<"menu" | "game" | "results">("menu");
  const [selectedCats, setSelectedCats] = useState<Set<string>>(new Set(CATEGORIES));
  const [activeTerms, setActiveTerms] = useState<Term[]>(TERMS);
  const [question, setQuestion] = useState<Question | null>(null);
  const [bidRequest, setBidRequest] = useState<BidRequest | null>(null);
  const [score, setScore] = useState(0);
  const [budget, setBudget] = useState(1000);
  const [round, setRound] = useState(0);
  const [totalRounds, setTotalRounds] = useState(15);
  const [streak, setStreak] = useState(0);
  const [bestStreak, setBestStreak] = useState(0);
  const [feedback, setFeedback] = useState<Feedback | null>(null);
  const [timer, setTimer] = useState(TIMER_DURATION);
  const [timerActive, setTimerActive] = useState(false);
  const [selected, setSelected] = useState<string | null>(null);
  const [stats, setStats] = useState({ wins: 0, losses: 0, timeouts: 0, spent: 0 });
  const [usedIndices] = useState<Set<number>>(() => new Set());
  const [history, setHistory] = useState<HistoryEntry[]>([]);
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const accent = question ? (CAT_COLORS[question.correct.category]?.accent || "#00ff88") : "#00ff88";
  const dim = question ? (CAT_COLORS[question.correct.category]?.dim || "#00ff8830") : "#00ff8830";

  const nextRound = useCallback((terms?: Term[]) => {
    const t = terms || activeTerms;
    const q = generateQuestion(t, usedIndices);
    usedIndices.add(q.correctIdx);
    setQuestion(q);
    setBidRequest(generateBidRequest());
    setFeedback(null);
    setSelected(null);
    setTimer(TIMER_DURATION);
    setTimerActive(true);
  }, [activeTerms, usedIndices]);

  const startGame = useCallback(() => {
    const filtered = TERMS.filter(t => selectedCats.has(t.category));
    if (filtered.length < 4) return;
    setActiveTerms(filtered);
    setScore(0);
    setBudget(1000);
    setRound(0);
    setStreak(0);
    setBestStreak(0);
    setStats({ wins: 0, losses: 0, timeouts: 0, spent: 0 });
    setHistory([]);
    usedIndices.clear();
    setScreen("game");
    nextRound(filtered);
  }, [selectedCats, nextRound, usedIndices]);

  useEffect(() => {
    if (!timerActive || timer <= 0) return;
    timerRef.current = setTimeout(() => setTimer(t => t - 1), 1000);
    return () => { if (timerRef.current) clearTimeout(timerRef.current); };
  }, [timer, timerActive]);

  const handleTimeout = useCallback(() => {
    if (!bidRequest || !question) return;
    setTimerActive(false);
    const cost = parseFloat(bidRequest.floorCpm) * 2;
    setBudget(b => Math.max(0, b - cost));
    setStreak(0);
    setStats(s => ({ ...s, timeouts: s.timeouts + 1, spent: s.spent + cost }));
    setFeedback({ type: "timeout", correctTerm: question.correct.term, cost });
    setHistory(h => [...h, { term: question.correct.term, result: "timeout", category: question.correct.category }]);
  }, [bidRequest, question]);

  useEffect(() => {
    if (timer === 0 && timerActive && !feedback) {
      handleTimeout();
    }
  }, [timer, timerActive, feedback, handleTimeout]);

  const handleBid = (option: Term) => {
    if (feedback || selected || !question || !bidRequest) return;
    setTimerActive(false);
    setSelected(option.term);
    const isCorrect = option.term === question.correct.term;
    const timeBonus = Math.max(0, timer);
    const baseCpm = parseFloat(bidRequest.floorCpm);

    if (isCorrect) {
      const reward = Math.round(baseCpm * 10 + timeBonus * 5 + streak * 15);
      setScore(s => s + reward);
      setStreak(s => {
        const ns = s + 1;
        setBestStreak(b => Math.max(b, ns));
        return ns;
      });
      setStats(s => ({ ...s, wins: s.wins + 1 }));
      setFeedback({ type: "win", reward, timeBonus });
      setHistory(h => [...h, { term: question.correct.term, result: "win", category: question.correct.category }]);
    } else {
      const cost = baseCpm * 1.5;
      setBudget(b => Math.max(0, b - cost));
      setStreak(0);
      setStats(s => ({ ...s, losses: s.losses + 1, spent: s.spent + cost }));
      setFeedback({ type: "loss", correctTerm: question.correct.term, cost, picked: option.term });
      setHistory(h => [...h, { term: question.correct.term, result: "loss", category: question.correct.category }]);
    }
  };

  const advance = () => {
    const nextR = round + 1;
    if (nextR >= totalRounds || budget <= 0) {
      setRound(nextR);
      setScreen("results");
    } else {
      setRound(nextR);
      nextRound();
    }
  };

  const toggleCat = (cat: string) => {
    setSelectedCats(s => {
      const ns = new Set(s);
      if (ns.has(cat)) { if (ns.size > 1) ns.delete(cat); }
      else ns.add(cat);
      return ns;
    });
  };

  const winRate = stats.wins + stats.losses + stats.timeouts > 0
    ? Math.round((stats.wins / (stats.wins + stats.losses + stats.timeouts)) * 100) : 0;

  // ── MENU ──
  if (screen === "menu") {
    const filteredCount = TERMS.filter(t => selectedCats.has(t.category)).length;
    return (
      <div style={{ minHeight: "60vh", background: "#050505", color: "#e0e0e0", fontFamily: "'JetBrains Mono', 'SF Mono', 'Fira Code', monospace", padding: "24px", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", borderRadius: 12 }}>
        <div style={{ maxWidth: 520, width: "100%" }}>
          <div style={{ marginBottom: 40, textAlign: "center" }}>
            <div style={{ fontSize: 11, letterSpacing: 4, color: "#555", marginBottom: 8, textTransform: "uppercase" }}>Programmatic</div>
            <h2 style={{ fontSize: 28, fontWeight: 700, color: "#fff", margin: 0, letterSpacing: -0.5 }}>Auction Simulator</h2>
            <div style={{ fontSize: 12, color: "#666", marginTop: 8 }}>You're a DSP. Bid requests come in. Identify the term to win the impression.</div>
          </div>

          <div style={{ marginBottom: 28 }}>
            <div style={{ fontSize: 10, letterSpacing: 3, color: "#555", marginBottom: 12, textTransform: "uppercase" }}>Categories</div>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
              {CATEGORIES.map(cat => {
                const active = selectedCats.has(cat);
                const c = CAT_COLORS[cat];
                return (
                  <button key={cat} onClick={() => toggleCat(cat)} style={{
                    padding: "6px 12px", fontSize: 11, fontFamily: "inherit", cursor: "pointer",
                    background: active ? c.dim : "transparent",
                    border: `1px solid ${active ? c.accent + "60" : "#222"}`,
                    color: active ? c.accent : "#444",
                    borderRadius: 4, transition: "all 0.15s",
                  }}>{cat}</button>
                );
              })}
            </div>
            
          </div>

          <div style={{ marginBottom: 28 }}>
            <div style={{ fontSize: 10, letterSpacing: 3, color: "#555", marginBottom: 12, textTransform: "uppercase" }}>Rounds</div>
            <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
              {[10, 15, 25, 50].map(n => (
                <button key={n} onClick={() => setTotalRounds(n)} style={{
                  padding: "6px 16px", fontSize: 12, fontFamily: "inherit", cursor: "pointer",
                  background: totalRounds === n ? "#00ff8820" : "transparent",
                  border: `1px solid ${totalRounds === n ? "#00ff8860" : "#222"}`,
                  color: totalRounds === n ? "#00ff88" : "#444",
                  borderRadius: 4, transition: "all 0.15s",
                }}>{n}</button>
              ))}
              <button onClick={() => setTotalRounds(filteredCount)} style={{
                padding: "6px 16px", fontSize: 12, fontFamily: "inherit", cursor: "pointer",
                background: totalRounds === filteredCount ? "#ff44cc20" : "transparent",
                border: `1px solid ${totalRounds === filteredCount ? "#ff44cc60" : "#222"}`,
                color: totalRounds === filteredCount ? "#ff44cc" : "#444",
                borderRadius: 4, transition: "all 0.15s",
              }}>Marathon ({filteredCount})</button>
            </div>
          </div>

          <button onClick={startGame} disabled={filteredCount < 4} style={{
            width: "100%", padding: "14px", fontSize: 13, fontFamily: "inherit", fontWeight: 600,
            cursor: filteredCount >= 4 ? "pointer" : "not-allowed",
            background: filteredCount >= 4 ? "#00ff88" : "#222",
            color: filteredCount >= 4 ? "#000" : "#555",
            border: "none", borderRadius: 6, letterSpacing: 1, textTransform: "uppercase",
            transition: "all 0.15s",
          }}>
            {filteredCount >= 4 ? "Enter Auction" : "Select more categories (need 4+ terms)"}
          </button>
        </div>
      </div>
    );
  }

  // ── RESULTS ──
  if (screen === "results") {
    const grade = winRate >= 90 ? "SPO'd to Perfection" : winRate >= 75 ? "Preferred Buyer" : winRate >= 60 ? "Open Market Trader" : winRate >= 40 ? "Passback Chain" : "MFA Traffic";
    const gradeColor = winRate >= 90 ? "#00ff88" : winRate >= 75 ? "#00d4ff" : winRate >= 60 ? "#ffd700" : winRate >= 40 ? "#ff6b35" : "#ef4444";

    return (
      <div style={{ minHeight: "60vh", background: "#050505", color: "#e0e0e0", fontFamily: "'JetBrains Mono', 'SF Mono', 'Fira Code', monospace", padding: "24px", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", borderRadius: 12 }}>
        <div style={{ maxWidth: 480, width: "100%" }}>
          <div style={{ textAlign: "center", marginBottom: 36 }}>
            <div style={{ fontSize: 10, letterSpacing: 4, color: "#555", textTransform: "uppercase", marginBottom: 8 }}>Campaign Complete</div>
            <div style={{ fontSize: 42, fontWeight: 700, color: gradeColor, marginBottom: 4 }}>{grade}</div>
            <div style={{ fontSize: 13, color: "#666" }}>Win Rate: {winRate}%</div>
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, marginBottom: 24 }}>
            {[
              { label: "Score", value: score.toLocaleString(), color: "#00ff88" },
              { label: "Budget Left", value: `$${budget.toFixed(0)}`, color: budget > 500 ? "#00ff88" : budget > 200 ? "#ffd700" : "#ef4444" },
              { label: "Best Streak", value: String(bestStreak), color: "#00d4ff" },
              { label: "Wasted Spend", value: `$${stats.spent.toFixed(0)}`, color: "#ef4444" },
            ].map(({ label, value, color }) => (
              <div key={label} style={{ background: "#0a0a0a", border: "1px solid #1a1a1a", borderRadius: 6, padding: "14px 16px" }}>
                <div style={{ fontSize: 10, color: "#555", letterSpacing: 2, textTransform: "uppercase", marginBottom: 4 }}>{label}</div>
                <div style={{ fontSize: 20, fontWeight: 700, color }}>{value}</div>
              </div>
            ))}
          </div>

          <div style={{ background: "#0a0a0a", border: "1px solid #1a1a1a", borderRadius: 6, padding: "16px", marginBottom: 24 }}>
            <div style={{ fontSize: 10, color: "#555", letterSpacing: 2, textTransform: "uppercase", marginBottom: 10 }}>Auction Log</div>
            <div style={{ display: "flex", flexDirection: "column", gap: 4, maxHeight: 200, overflowY: "auto" }}>
              {history.map((h, i) => (
                <div key={i} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", fontSize: 11, padding: "4px 0", borderBottom: "1px solid #111" }}>
                  <span style={{ color: "#888" }}>{h.term}</span>
                  <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                    <span style={{ color: CAT_COLORS[h.category]?.accent || "#666", fontSize: 10 }}>{h.category}</span>
                    <span style={{ color: h.result === "win" ? "#00ff88" : h.result === "loss" ? "#ef4444" : "#ffd700", fontSize: 10, fontWeight: 600 }}>
                      {h.result === "win" ? "WON" : h.result === "loss" ? "LOST" : "TIMEOUT"}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <button onClick={() => setScreen("menu")} style={{
            width: "100%", padding: "14px", fontSize: 13, fontFamily: "inherit", fontWeight: 600, cursor: "pointer",
            background: "transparent", color: "#00ff88", border: "1px solid #00ff8840",
            borderRadius: 6, letterSpacing: 1, textTransform: "uppercase",
          }}>New Campaign</button>
        </div>
      </div>
    );
  }

  // ── GAME ──
  if (!question || !bidRequest) return null;

  const timerPct = (timer / TIMER_DURATION) * 100;
  const timerColor = timer > 6 ? "#00ff88" : timer > 3 ? "#ffd700" : "#ef4444";

  return (
    <div style={{ minHeight: "60vh", background: "#050505", color: "#e0e0e0", fontFamily: "'JetBrains Mono', 'SF Mono', 'Fira Code', monospace", padding: "16px", display: "flex", flexDirection: "column", alignItems: "center", borderRadius: 12 }}>
      <div style={{ maxWidth: 560, width: "100%" }}>
        {/* HUD */}
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16, fontSize: 11 }}>
          <div style={{ display: "flex", gap: 16 }}>
            <span style={{ color: "#00ff88" }}>◆ {score.toLocaleString()}</span>
            <span style={{ color: budget > 500 ? "#666" : budget > 200 ? "#ffd700" : "#ef4444" }}>${budget.toFixed(0)}</span>
          </div>
          <div style={{ display: "flex", gap: 16 }}>
            {streak > 0 && <span style={{ color: "#ff44cc" }}>×{streak}</span>}
            <span style={{ color: "#444" }}>{round + 1}/{totalRounds}</span>
          </div>
        </div>

        {/* Timer bar */}
        <div style={{ height: 2, background: "#111", borderRadius: 1, marginBottom: 20, overflow: "hidden" }}>
          <div style={{ height: "100%", width: `${timerPct}%`, background: timerColor, transition: "width 1s linear, background 0.3s" }} />
        </div>

        {/* Bid Request */}
        <div style={{ background: "#0a0a0a", border: `1px solid ${dim}`, borderRadius: 8, padding: "16px 20px", marginBottom: 20 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
            <div style={{ fontSize: 10, letterSpacing: 3, color: "#555", textTransform: "uppercase" }}>Bid Request</div>
            <div style={{ fontSize: 10, color: "#333", fontFamily: "inherit" }}>{bidRequest.bidId}</div>
          </div>
          <div style={{ display: "flex", gap: 16, fontSize: 11, color: "#666", marginBottom: 16, flexWrap: "wrap" }}>
            <span>{bidRequest.publisher}</span>
            <span style={{ color: "#333" }}>|</span>
            <span>{bidRequest.format}</span>
            <span style={{ color: "#333" }}>|</span>
            <span>Floor ${bidRequest.floorCpm}</span>
          </div>
          <div style={{ fontSize: 10, letterSpacing: 2, color: accent, textTransform: "uppercase", marginBottom: 8 }}>{question.correct.category}</div>
          <div style={{ fontSize: 15, color: "#ccc", lineHeight: 1.6 }}>{question.correct.definition}</div>
        </div>

        {/* Options */}
        <div style={{ display: "flex", flexDirection: "column", gap: 8, marginBottom: 20 }}>
          {question.options.map((opt, i) => {
            const isCorrect = opt.term === question.correct.term;
            const isSelected = selected === opt.term;
            const showResult = feedback !== null;

            let bg = "#0a0a0a";
            let borderColor = "#1a1a1a";
            let textColor = "#999";

            if (showResult) {
              if (isCorrect) { bg = "#00ff8812"; borderColor = "#00ff8850"; textColor = "#00ff88"; }
              else if (isSelected && !isCorrect) { bg = "#ef444412"; borderColor = "#ef444450"; textColor = "#ef4444"; }
              else { textColor = "#333"; borderColor = "#111"; }
            }

            return (
              <button key={i} onClick={() => handleBid(opt)} disabled={!!feedback} style={{
                padding: "12px 16px", fontSize: 13, fontFamily: "inherit", cursor: feedback ? "default" : "pointer",
                background: bg, border: `1px solid ${borderColor}`, color: textColor,
                borderRadius: 6, textAlign: "left" as const, transition: "all 0.15s", display: "flex", alignItems: "center", gap: 10,
              }}>
                <span style={{ fontSize: 10, color: showResult && isCorrect ? "#00ff88" : "#333", fontWeight: 600, minWidth: 16 }}>{i + 1}</span>
                {opt.term}
              </button>
            );
          })}
        </div>

        {/* Feedback */}
        {feedback && (
          <div style={{ marginBottom: 16 }}>
            {feedback.type === "win" && (
              <div style={{ background: "#00ff8808", border: "1px solid #00ff8830", borderRadius: 6, padding: "12px 16px", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <span style={{ color: "#00ff88", fontSize: 12 }}>Impression won</span>
                <span style={{ color: "#00ff88", fontSize: 13, fontWeight: 700 }}>+{feedback.reward}</span>
              </div>
            )}
            {feedback.type === "loss" && (
              <div style={{ background: "#ef444408", border: "1px solid #ef444430", borderRadius: 6, padding: "12px 16px" }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 6 }}>
                  <span style={{ color: "#ef4444", fontSize: 12 }}>Wrong bid — wasted spend</span>
                  <span style={{ color: "#ef4444", fontSize: 13, fontWeight: 700 }}>-${feedback.cost?.toFixed(1)}</span>
                </div>
                <div style={{ fontSize: 11, color: "#666" }}>Correct: <span style={{ color: "#999" }}>{feedback.correctTerm}</span></div>
              </div>
            )}
            {feedback.type === "timeout" && (
              <div style={{ background: "#ffd70008", border: "1px solid #ffd70030", borderRadius: 6, padding: "12px 16px" }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 6 }}>
                  <span style={{ color: "#ffd700", fontSize: 12 }}>Auction expired — latency penalty</span>
                  <span style={{ color: "#ffd700", fontSize: 13, fontWeight: 700 }}>-${feedback.cost?.toFixed(1)}</span>
                </div>
                <div style={{ fontSize: 11, color: "#666" }}>Answer: <span style={{ color: "#999" }}>{feedback.correctTerm}</span></div>
              </div>
            )}
            <button onClick={advance} style={{
              width: "100%", padding: "12px", fontSize: 12, fontFamily: "inherit", fontWeight: 600, cursor: "pointer",
              background: "transparent", color: accent, border: `1px solid ${accent}40`,
              borderRadius: 6, marginTop: 12, letterSpacing: 1, textTransform: "uppercase",
            }}>
              {round + 1 >= totalRounds || budget <= 0 ? "See Results" : "Next Bid Request"}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
