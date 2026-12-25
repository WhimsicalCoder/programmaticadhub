"""Friendly names for ad system domains. Domains sharing a name count as one partner,
so moving from one of a company's domains to another is not reported as a partner change."""
NAMES = {
    "google.com": "Google", "rubiconproject.com": "Magnite", "spotx.tv": "Magnite",
    "spotxchange.com": "Magnite", "tremorhub.com": "Magnite", "telaria.com": "Magnite",
    "pubmatic.com": "PubMatic", "openx.com": "OpenX", "indexexchange.com": "Index Exchange",
    "appnexus.com": "Xandr (Microsoft)", "triplelift.com": "TripleLift", "sovrn.com": "Sovrn",
    "lijit.com": "Sovrn", "33across.com": "33Across", "sharethrough.com": "Sharethrough",
    "criteo.com": "Criteo", "amazon-adsystem.com": "Amazon", "aps.amazon.com": "Amazon",
    "smartadserver.com": "Equativ", "media.net": "Media.net", "yahoo.com": "Yahoo",
    "taboola.com": "Taboola", "outbrain.com": "Outbrain", "teads.tv": "Teads",
    "gumgum.com": "GumGum", "kargo.com": "Kargo", "krushmedia.com": "Krush Media",
    "thetradedesk.com": "The Trade Desk", "freewheel.tv": "FreeWheel",
    "conversantmedia.com": "Epsilon", "contextweb.com": "PulsePoint",
    "improvedigital.com": "Improve Digital", "adform.com": "Adform", "onetag.com": "OneTag",
    "rhythmone.com": "Nexxen", "video.unrulymedia.com": "Nexxen", "unrulymedia.com": "Nexxen",
    "seedtag.com": "Seedtag", "undertone.com": "Undertone", "vidazoo.com": "Vidazoo",
    "minutemedia.com": "Minute Media", "ogury.com": "Ogury", "smaato.com": "Smaato",
    "loopme.com": "LoopMe", "inmobi.com": "InMobi", "colossusssp.com": "Colossus SSP",
    "richaudience.com": "Rich Audience", "sonobi.com": "Sonobi", "nativo.com": "Nativo",
    "connatix.com": "Connatix", "primis.tech": "Primis", "medianet.com": "Media.net",
    "xandr.com": "Xandr (Microsoft)", "themediagrid.com": "The MediaGrid", "yieldmo.com": "Yieldmo",
    "amxrtb.com": "AMX RTB", "facebook.com": "Meta", "liveramp.com": "LiveRamp", "adyoulike.com": "Adyoulike",
}


def canonical(domain):
    return NAMES.get(domain, domain)
