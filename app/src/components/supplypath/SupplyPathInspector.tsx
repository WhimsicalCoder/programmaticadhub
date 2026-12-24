import { useState, useCallback } from 'react';

// ===== SSP NAME MAP =====
const SSP_NAMES: Record<string, string> = {
  'google.com': 'Google AdX / AdSense',
  'advertising.com': 'Yahoo / Verizon Media',
  'adtech.com': 'AOL / Verizon',
  'appnexus.com': 'Xandr (AppNexus)',
  'openx.com': 'OpenX',
  'rubiconproject.com': 'Magnite (Rubicon)',
  'pubmatic.com': 'PubMatic',
  'indexexchange.com': 'Index Exchange',
  'contextweb.com': 'PulsePoint',
  'conversantmedia.com': 'Conversant / Epsilon',
  'sovrn.com': 'Sovrn',
  'lijit.com': 'Sovrn (Lijit)',
  'gumgum.com': 'GumGum',
  'triplelift.com': 'TripleLift',
  'sharethrough.com': 'Sharethrough',
  'smartadserver.com': 'Equativ (Smart)',
  'criteo.com': 'Criteo',
  'amazon-adsystem.com': 'Amazon TAM / UAM',
  'media.net': 'Media.net',
  'outbrain.com': 'Outbrain',
  'taboola.com': 'Taboola',
  'teads.tv': 'Teads',
  'richaudience.com': 'Rich Audience',
  'spotxchange.com': 'SpotX (Magnite)',
  'spotx.tv': 'SpotX (Magnite)',
  '33across.com': '33Across',
  'emxdgt.com': 'EMX Digital (Brealtime)',
  'adform.com': 'Adform',
  'improvedigital.com': 'Improve Digital',
  'rhythmone.com': 'RhythmOne',
  'synacor.com': 'Synacor',
  'yahoo.com': 'Yahoo',
  'yieldmo.com': 'Yieldmo',
  'bidtellect.com': 'Bidtellect',
  'kargo.com': 'Kargo',
  'undertone.com': 'Undertone',
  'freewheel.tv': 'FreeWheel (Comcast)',
  'lkqd.com': 'LKQD (Nexstar)',
  'video.unrulymedia.com': 'Unruly',
  'aps.amazon.com': 'Amazon Publisher Services',
  'e-planning.net': 'e-Planning',
  'adcolony.com': 'AdColony',
  'inmobi.com': 'InMobi',
  'smaato.com': 'Smaato',
  'unity.com': 'Unity Ads',
  'verizonmedia.com': 'Verizon Media',
  'themediagrid.com': 'The Media Grid',
  'sonobi.com': 'Sonobi',
  'connectad.io': 'ConnectAd',
  'brightcom.com': 'Brightcom',
  'lockerdome.com': 'LockerDome (Decide)',
  'nativo.com': 'Nativo',
  'onetag.com': 'OneTag',
  'seedtag.com': 'Seedtag',
  'consumable.com': 'Consumable',
  'vidoomy.com': 'Vidoomy',
  'bizzclick.com': 'BizzClick',
  'smartyads.com': 'SmartyAds',
  'adpushup.com': 'AdPushup',
  'mgid.com': 'MGID',
  'revcontent.com': 'RevContent',
  'justpremium.com': 'JustPremium',
  'rise.co': 'Rise',
  'connatix.com': 'Connatix',
  'nextmillennium.io': 'Next Millennium',
  'visx.net': 'VIS.X',
  'aniview.com': 'Aniview',
  'minutemedia.com': 'MinuteMedia',
  'ogury.com': 'Ogury',
  'verve.com': 'Verve Group',
  'loopme.com': 'LoopMe',
  'adkernel.com': 'AdKernel',
  'liveintent.com': 'LiveIntent',
  'concert.io': 'Concert (Vox Media)',
  'beachfront.com': 'Beachfront',
  'xad.com': 'GroundTruth',
  'fyber.com': 'Fyber (DT)',
  'digitalturbine.com': 'Digital Turbine',
  'pubmine.com': 'PubMine',
  'yieldlab.de': 'Yieldlab',
  'amxdt.net': 'AMX',
  'aax.media': 'AAX',
  'lemmatechnologies.com': 'Lemma Technologies',
};

interface AdsTxtEntry {
  domain: string;
  sellerId: string;
  type: 'DIRECT' | 'RESELLER';
  certId: string | null;
  displayName: string;
  line: number;
}

interface SSPGroup {
  domain: string;
  displayName: string;
  entries: AdsTxtEntry[];
  directCount: number;
  resellerCount: number;
}

interface ParsedData {
  entries: AdsTxtEntry[];
  groups: SSPGroup[];
  totalEntries: number;
  totalDirect: number;
  totalReseller: number;
  totalSSPs: number;
}

function parseAdsTxt(text: string): ParsedData {
  const lines = text.split('\n');
  const entries: AdsTxtEntry[] = [];

  lines.forEach((rawLine, lineNum) => {
    const line = rawLine.trim();
    if (!line || line.startsWith('#')) return;

    const cleanLine = line.split('#')[0].trim();
    if (!cleanLine || cleanLine.includes('=')) return;

    const parts = cleanLine.split(',').map(p => p.trim());
    if (parts.length >= 3) {
      const domain = parts[0].toLowerCase();
      const sellerId = parts[1];
      const type = parts[2].toUpperCase() as 'DIRECT' | 'RESELLER';
      const certId = parts[3] || null;

      if (type === 'DIRECT' || type === 'RESELLER') {
        entries.push({
          domain,
          sellerId,
          type,
          certId,
          displayName: SSP_NAMES[domain] || domain,
          line: lineNum + 1,
        });
      }
    }
  });

  const grouped: Record<string, SSPGroup> = {};
  entries.forEach(entry => {
    if (!grouped[entry.domain]) {
      grouped[entry.domain] = {
        domain: entry.domain,
        displayName: entry.displayName,
        entries: [],
        directCount: 0,
        resellerCount: 0,
      };
    }
    grouped[entry.domain].entries.push(entry);
    if (entry.type === 'DIRECT') grouped[entry.domain].directCount++;
    else grouped[entry.domain].resellerCount++;
  });

  const sortedGroups = Object.values(grouped).sort((a, b) => b.entries.length - a.entries.length);

  return {
    entries,
    groups: sortedGroups,
    totalEntries: entries.length,
    totalDirect: entries.filter(e => e.type === 'DIRECT').length,
    totalReseller: entries.filter(e => e.type === 'RESELLER').length,
    totalSSPs: sortedGroups.length,
  };
}

const QUICK_DOMAINS = ['nytimes.com', 'cnn.com', 'espn.com', 'buzzfeed.com'];
const CORS_PROXIES = [
  'https://api.allorigins.win/raw?url=',
  'https://corsproxy.io/?url=',
];
const REQUEST_TIMEOUT_MS = 15000;
const MAX_PROXY_RETRIES = 2;
const RETRY_DELAY_MS = 1000;
const REQUEST_HEADERS = {
  Accept: 'text/plain, */*',
  'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
  'Accept-Encoding': 'identity',
};

const sleep = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

async function fetchWithTimeout(resource: string, options: RequestInit, timeoutMs: number) {
  if (typeof AbortSignal !== 'undefined' && 'timeout' in AbortSignal) {
    return fetch(resource, { ...options, signal: AbortSignal.timeout(timeoutMs) });
  }

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeoutMs);
  try {
    return await fetch(resource, { ...options, signal: controller.signal });
  } finally {
    clearTimeout(timeoutId);
  }
}

export default function SupplyPathInspector() {
  const [domain, setDomain] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<{ title: string; sub: string } | null>(null);
  const [parsedData, setParsedData] = useState<ParsedData | null>(null);
  const [rawText, setRawText] = useState('');
  const [resultDomain, setResultDomain] = useState('');
  const [resultUrl, setResultUrl] = useState('');
  const [filter, setFilter] = useState<'all' | 'DIRECT' | 'RESELLER'>('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [expandedGroups, setExpandedGroups] = useState<Set<string>>(new Set());
  const [showRaw, setShowRaw] = useState(false);
  const [lastScannedDomain, setLastScannedDomain] = useState('');

  const scan = useCallback(async (inputDomain: string) => {
    const clean = inputDomain
      .replace(/^https?:\/\//, '')
      .replace(/^www\./, '')
      .replace(/\/.*$/, '')
      .trim()
      .toLowerCase();

    if (!clean || !clean.includes('.')) {
      setError({ title: 'Invalid domain', sub: 'Please enter a valid domain like "nytimes.com"' });
      return;
    }

    setLastScannedDomain(clean);

    setLoading(true);
    setError(null);
    setParsedData(null);
    setShowRaw(false);
    setFilter('all');
    setSearchQuery('');
    setExpandedGroups(new Set());

    const urls = [
      `https://${clean}/ads.txt`,
      `https://www.${clean}/ads.txt`,
      `http://${clean}/ads.txt`,
    ];

    for (const url of urls) {
      for (const proxy of CORS_PROXIES) {
        for (let attempt = 1; attempt <= MAX_PROXY_RETRIES; attempt++) {
          try {
            const proxyUrl = `${proxy}${encodeURIComponent(url)}&cb=${Date.now()}-${attempt}`;
            const res = await fetchWithTimeout(
              proxyUrl,
              {
                headers: REQUEST_HEADERS,
                cache: 'no-store',
              },
              REQUEST_TIMEOUT_MS
            );

            if (res.ok) {
              const text = await res.text();
              if (text.trim().startsWith('<!') || text.trim().startsWith('<html')) {
                continue;
              }

              const data = parseAdsTxt(text);
              if (data.totalEntries === 0) {
                setError({ title: `Empty ads.txt on ${clean}`, sub: 'The file exists but contains no valid entries.' });
                setLoading(false);
                return;
              }

              setParsedData(data);
              setRawText(text);
              setResultDomain(clean);
              setResultUrl(url);
              setLoading(false);
              return;
            }

            if ([429, 502, 503, 504].includes(res.status) && attempt < MAX_PROXY_RETRIES) {
              await sleep(RETRY_DELAY_MS);
              continue;
            }
          } catch {
            if (attempt < MAX_PROXY_RETRIES) {
              await sleep(RETRY_DELAY_MS);
            }
          }
        }
      }
    }

    setError({
      title: `No ads.txt found on ${clean}`,
      sub: "This site either doesn't sell programmatic ads or hasn't published an ads.txt file.",
    });
    setLoading(false);
  }, []);

  const exportCSV = () => {
    if (!parsedData) return;
    const rows = [['SSP Domain', 'SSP Name', 'Seller ID', 'Type', 'Cert Authority ID']];
    parsedData.entries.forEach(e => {
      rows.push([e.domain, e.displayName, e.sellerId, e.type, e.certId || '']);
    });
    const csv = rows.map(r => r.map(c => `"${c}"`).join(',')).join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `ads-txt-${resultDomain}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const toggleGroup = (domain: string) => {
    setExpandedGroups(prev => {
      const next = new Set(prev);
      if (next.has(domain)) next.delete(domain);
      else next.add(domain);
      return next;
    });
  };

  const getFilteredGroups = (): SSPGroup[] => {
    if (!parsedData) return [];
    let groups = parsedData.groups;

    if (filter !== 'all') {
      groups = groups
        .map(g => {
          const filtered = g.entries.filter(e => e.type === filter);
          if (filtered.length === 0) return null;
          return {
            ...g,
            entries: filtered,
            directCount: filtered.filter(e => e.type === 'DIRECT').length,
            resellerCount: filtered.filter(e => e.type === 'RESELLER').length,
          };
        })
        .filter(Boolean) as SSPGroup[];
    }

    if (searchQuery) {
      const q = searchQuery.toLowerCase();
      groups = groups
        .map(g => {
          const domainMatch = g.domain.includes(q) || g.displayName.toLowerCase().includes(q);
          if (domainMatch) return g;
          const filteredEntries = g.entries.filter(
            e => e.sellerId.toLowerCase().includes(q) || e.domain.includes(q) || e.displayName.toLowerCase().includes(q)
          );
          if (filteredEntries.length === 0) return null;
          return { ...g, entries: filteredEntries };
        })
        .filter(Boolean) as SSPGroup[];
    }

    return groups;
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && domain) scan(domain);
  };

  const s = {
    root: { fontFamily: "'JetBrains Mono', 'SF Mono', 'Fira Code', monospace" } as React.CSSProperties,
    scanBar: { display: 'flex', gap: 8, background: '#0c1118', border: '1px solid #1a2332', borderRadius: 12, padding: 6 } as React.CSSProperties,
    input: { flex: 1, background: 'transparent', border: 'none', padding: '12px 14px', color: '#e8ecf2', fontSize: 14, fontFamily: 'inherit', outline: 'none' } as React.CSSProperties,
    btnScan: { background: '#3b82f6', color: '#fff', border: 'none', borderRadius: 8, padding: '12px 28px', fontSize: 12, fontWeight: 700, fontFamily: 'inherit', letterSpacing: 1, cursor: 'pointer', textTransform: 'uppercase' as const } as React.CSSProperties,
    summaryCard: { background: '#111827', border: '1px solid #1a2332', borderRadius: 10, padding: '18px 12px', textAlign: 'center' as const } as React.CSSProperties,
    summaryValue: { fontSize: 28, fontWeight: 700, lineHeight: 1, marginBottom: 6 } as React.CSSProperties,
    summaryLabel: { fontSize: 9, fontWeight: 700, color: '#4a5568', textTransform: 'uppercase' as const, letterSpacing: 1.5 } as React.CSSProperties,
    filterBtn: (active: boolean) => ({
      background: active ? '#2a3a4e' : 'transparent',
      border: `1px solid ${active ? '#2a3a4e' : '#1a2332'}`,
      color: active ? '#e8ecf2' : '#4a5568',
      padding: '6px 14px', fontSize: 11, fontFamily: 'inherit', fontWeight: 600, borderRadius: 6, cursor: 'pointer',
    }) as React.CSSProperties,
    sspHeader: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '12px 18px', background: '#111827', border: '1px solid #1a2332', cursor: 'pointer', userSelect: 'none' as const } as React.CSSProperties,
  };

  return (
    <div style={s.root}>
      {/* Header */}
      <div style={{ textAlign: 'center', marginBottom: 36 }}>
        <div style={{ display: 'inline-flex', alignItems: 'center', gap: 14, marginBottom: 10 }}>
          <div style={{ width: 44, height: 44, borderRadius: 10, background: 'linear-gradient(135deg, #3b82f6 0%, #6366f1 100%)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 21, boxShadow: '0 4px 24px rgba(59,130,246,0.25)' }}>📡</div>
          <h2 style={{ fontSize: 26, fontWeight: 400, color: '#e8ecf2', fontFamily: "'DM Serif Display', Georgia, serif", margin: 0 }}>Supply Path Inspector</h2>
        </div>
        <a
          href="https://chromewebstore.google.com/detail/idahlmkieckfjioknkapaldojgojgfkp?utm_source=item-share-cb"
          target="_blank"
          rel="noopener noreferrer"
          style={{ display: 'inline-flex', alignItems: 'center', gap: 6, marginTop: 10, fontSize: 13, color: '#8b95a5', textDecoration: 'none', padding: '6px 14px', borderRadius: 8, border: '1px solid rgba(255,255,255,0.08)', background: 'rgba(255,255,255,0.03)', transition: 'all 0.2s' }}
          onMouseEnter={e => { e.currentTarget.style.color = '#3b82f6'; e.currentTarget.style.borderColor = 'rgba(59,130,246,0.3)'; }}
          onMouseLeave={e => { e.currentTarget.style.color = '#8b95a5'; e.currentTarget.style.borderColor = 'rgba(255,255,255,0.08)'; }}
        >
          🧩 Get the Chrome Extension
        </a>
      </div>

      {/* Scan bar */}
      <div style={{ maxWidth: 600, margin: '0 auto 14px' }}>
        <div style={s.scanBar}>
          <input
            style={s.input}
            type="text"
            placeholder="Enter domain — e.g. nytimes.com"
            value={domain}
            onChange={e => setDomain(e.target.value)}
            onKeyDown={handleKeyDown}
          />
          <button
            style={{ ...s.btnScan, opacity: loading ? 0.5 : 1, cursor: loading ? 'not-allowed' : 'pointer' }}
            onClick={() => domain && scan(domain)}
            disabled={loading}
          >
            INSPECT
          </button>
        </div>
        <div style={{ textAlign: 'center', marginTop: 14, fontSize: 11, color: '#4a5568' }}>
          Try:{' '}
          {QUICK_DOMAINS.map((d, i) => (
            <span key={d}>
              {i > 0 && <span style={{ margin: '0 4px' }}>·</span>}
              <span
                style={{ color: '#8b95a5', cursor: 'pointer', borderBottom: '1px dashed #2a3a4e', paddingBottom: 1 }}
                onClick={() => { setDomain(d); scan(d); }}
              >
                {d}
              </span>
            </span>
          ))}
        </div>
      </div>

      {/* Loading */}
      {loading && (
        <div style={{ textAlign: 'center', padding: '80px 20px' }}>
          <div style={{ width: 36, height: 36, border: '3px solid #1a2332', borderTopColor: '#3b82f6', borderRadius: '50%', animation: 'spin 0.7s linear infinite', margin: '0 auto 18px' }} />
          <div style={{ fontSize: 15, color: '#8b95a5', marginBottom: 6 }}>Fetching Supply Details...</div>
          <div style={{ fontSize: 12, color: '#4a5568' }}>{domain}</div>
          <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
        </div>
      )}

      {/* Error */}
      {error && !loading && (
        <div style={{ textAlign: 'center', padding: '60px 20px' }}>
          <div style={{ fontSize: 40, marginBottom: 16, opacity: 0.5 }}>🚫</div>
          <div style={{ fontSize: 18, color: '#ef4444', marginBottom: 8 }}>{error.title}</div>
          <div style={{ fontSize: 12, color: '#4a5568', lineHeight: 1.6, maxWidth: 460, margin: '0 auto 14px' }}>
            This domain&apos;s ads.txt could not be fetched. The site may be blocking automated requests or the file may not exist. Try again.
          </div>
          <button
            onClick={() => (lastScannedDomain || domain) && scan(lastScannedDomain || domain)}
            style={{
              background: 'transparent',
              border: '1px solid #1a2332',
              borderRadius: 8,
              padding: '8px 16px',
              color: '#8b95a5',
              fontSize: 11,
              fontFamily: 'inherit',
              cursor: 'pointer',
              textTransform: 'uppercase',
              letterSpacing: 0.8,
            }}
          >
            Retry Scan
          </button>
        </div>
      )}

      {/* Results */}
      {parsedData && !loading && (
        <div style={{ maxWidth: 920, margin: '0 auto' }}>
          {/* Domain header */}
          <div style={{ marginBottom: 20, paddingBottom: 16, borderBottom: '1px solid #1a2332' }}>
            <div style={{ fontSize: 24, color: '#e8ecf2', fontFamily: "'DM Serif Display', Georgia, serif", marginBottom: 4 }}>{resultDomain}</div>
            <div style={{ fontSize: 11, color: '#4a5568', wordBreak: 'break-all' }}>{resultUrl}</div>
          </div>

          {/* Summary grid */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 10, marginBottom: 20 }}>
            {[
              { label: 'Total Entries', value: parsedData.totalEntries, color: '#e8ecf2' },
              { label: 'Direct', value: parsedData.totalDirect, color: '#10b981' },
              { label: 'Reseller', value: parsedData.totalReseller, color: '#f59e0b' },
              { label: 'SSPs', value: parsedData.totalSSPs, color: '#3b82f6' },
            ].map(item => (
              <div key={item.label} style={s.summaryCard}>
                <div style={{ ...s.summaryValue, color: item.color }}>{item.value}</div>
                <div style={s.summaryLabel}>{item.label}</div>
              </div>
            ))}
          </div>

          {/* Toolbar */}
          <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap', marginBottom: 16 }}>
            {(['all', 'DIRECT', 'RESELLER'] as const).map(f => (
              <button key={f} style={s.filterBtn(filter === f)} onClick={() => setFilter(f)}>
                {f === 'all' ? 'All' : f === 'DIRECT' ? 'Direct' : 'Reseller'}
              </button>
            ))}
            <input
              type="text"
              placeholder="Search SSP or seller ID..."
              value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)}
              style={{ flex: 1, minWidth: 180, background: '#0f1520', border: '1px solid #1a2332', borderRadius: 6, padding: '7px 12px', color: '#e8ecf2', fontSize: 11, fontFamily: 'inherit', outline: 'none' }}
            />
            <button
              onClick={exportCSV}
              style={{ background: 'transparent', border: '1px solid #1a2332', borderRadius: 6, padding: '6px 14px', color: '#4a5568', fontSize: 11, fontFamily: 'inherit', fontWeight: 600, cursor: 'pointer' }}
            >
              Export CSV
            </button>
          </div>

          {/* SSP list */}
          <div style={{ marginBottom: 24 }}>
            {getFilteredGroups().length === 0 ? (
              <div style={{ textAlign: 'center', padding: '40px 20px', color: '#4a5568', fontSize: 12 }}>No matching entries</div>
            ) : (
              getFilteredGroups().map((group) => {
                const expanded = expandedGroups.has(group.domain);
                return (
                  <div key={group.domain} style={{ marginBottom: 8 }}>
                    <div
                      onClick={() => toggleGroup(group.domain)}
                      style={{
                        ...s.sspHeader,
                        borderRadius: expanded ? '10px 10px 0 0' : 10,
                        borderBottomColor: expanded ? 'transparent' : '#1a2332',
                      }}
                    >
                      <div>
                        <div style={{ fontSize: 14, color: '#e8ecf2', fontFamily: "'DM Serif Display', Georgia, serif" }}>{group.displayName}</div>
                        <div style={{ fontSize: 10, color: '#4a5568', marginTop: 2 }}>{group.domain}</div>
                      </div>
                      <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
                        {group.directCount > 0 && (
                          <span style={{ fontSize: 9, fontWeight: 700, padding: '3px 8px', borderRadius: 5, background: 'rgba(16,185,129,0.12)', color: '#10b981', letterSpacing: 0.5 }}>
                            {group.directCount} DIRECT
                          </span>
                        )}
                        {group.resellerCount > 0 && (
                          <span style={{ fontSize: 9, fontWeight: 700, padding: '3px 8px', borderRadius: 5, background: 'rgba(245,158,11,0.12)', color: '#f59e0b', letterSpacing: 0.5 }}>
                            {group.resellerCount} RESELLER
                          </span>
                        )}
                        <span style={{ fontSize: 10, color: '#4a5568', marginLeft: 10, transition: 'transform 0.2s', transform: expanded ? 'rotate(90deg)' : 'none', display: 'inline-block' }}>▶</span>
                      </div>
                    </div>
                    {expanded && (
                      <div style={{ border: '1px solid #1a2332', borderTop: 'none', borderRadius: '0 0 10px 10px', overflow: 'hidden' }}>
                        {group.entries.map((entry, i) => (
                          <div key={i} style={{ display: 'flex', alignItems: 'center', padding: '9px 18px', borderBottom: i < group.entries.length - 1 ? '1px solid #1a2332' : 'none', fontSize: 12, gap: 10 }}>
                            <span style={{ color: '#8b95a5', flex: 1, minWidth: 0, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{entry.sellerId}</span>
                            <span style={{
                              fontSize: 9, fontWeight: 700, padding: '2px 7px', borderRadius: 4, letterSpacing: 0.5,
                              background: entry.type === 'DIRECT' ? 'rgba(16,185,129,0.12)' : 'rgba(245,158,11,0.12)',
                              color: entry.type === 'DIRECT' ? '#10b981' : '#f59e0b',
                            }}>
                              {entry.type}
                            </span>
                            {entry.certId && <span style={{ fontSize: 10, color: '#4a5568' }}>{entry.certId}</span>}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                );
              })
            )}
          </div>

          {/* Raw toggle */}
          <button
            onClick={() => setShowRaw(!showRaw)}
            style={{ width: '100%', background: 'transparent', border: '1px solid #1a2332', borderRadius: 8, padding: 10, color: '#4a5568', fontSize: 11, fontFamily: 'inherit', cursor: 'pointer', marginBottom: 8 }}
          >
            {showRaw ? 'Hide raw ads.txt' : 'View raw ads.txt'}
          </button>
          {showRaw && (
            <div style={{ background: '#111827', border: '1px solid #1a2332', borderRadius: 10, padding: 18, maxHeight: 500, overflowY: 'auto', marginBottom: 16 }}>
              <pre style={{ fontSize: 11, fontFamily: 'inherit', color: '#8b95a5', lineHeight: 1.7, whiteSpace: 'pre-wrap', wordBreak: 'break-all' }}>{rawText}</pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
