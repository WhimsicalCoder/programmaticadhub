export interface IABSize {
  width: number;
  height: number;
  name: string;
  category: string;
}

export const IAB_SIZES: IABSize[] = [
  // DOOH
  { width: 1080, height: 1920, name: 'Portrait / Adspot', category: 'DOOH' },
  { width: 1920, height: 1080, name: 'Billboard / Horizontal', category: 'DOOH' },
  { width: 720, height: 1280, name: 'Escalator', category: 'DOOH' },
  { width: 1080, height: 1440, name: 'Custom Portrait', category: 'DOOH' },
  { width: 400, height: 840, name: 'Custom Vertical', category: 'DOOH' },
  { width: 300, height: 250, name: 'Golf Cart', category: 'DOOH' },
  { width: 1080, height: 400, name: 'Banner', category: 'DOOH' },
  { width: 560, height: 160, name: 'Narrow Banner', category: 'DOOH' },
  { width: 1920, height: 674, name: 'Wide Banner', category: 'DOOH' },
  { width: 2880, height: 648, name: 'Spectacular (Landscape)', category: 'DOOH' },
  { width: 624, height: 1104, name: 'Spectacular (Portrait)', category: 'DOOH' },
  { width: 2048, height: 640, name: 'Impact', category: 'DOOH' },
  { width: 2176, height: 1024, name: 'Impact', category: 'DOOH' },
  { width: 2304, height: 1280, name: 'Impact', category: 'DOOH' },
  { width: 720, height: 208, name: 'Billboard', category: 'DOOH' },

  // IAB Mobile
  { width: 300, height: 50, name: 'Smartphone Banner', category: 'Mobile' },
  { width: 320, height: 50, name: 'Smartphone Banner', category: 'Mobile' },
  { width: 320, height: 100, name: 'Large Mobile Banner', category: 'Mobile' },
  { width: 300, height: 250, name: 'Medium Rectangle', category: 'Mobile' },
  { width: 728, height: 90, name: 'Leaderboard', category: 'Mobile' },
  { width: 970, height: 90, name: 'Super Leaderboard', category: 'Mobile' },
  { width: 970, height: 250, name: 'Billboard', category: 'Mobile' },
  { width: 300, height: 1050, name: 'Portrait', category: 'Mobile' },
  { width: 160, height: 600, name: 'Skyscraper', category: 'Mobile' },
  { width: 300, height: 600, name: 'Half Page', category: 'Mobile' },
  { width: 640, height: 1136, name: 'Mobile Interstitial', category: 'Mobile' },
  { width: 750, height: 1334, name: 'Mobile Interstitial', category: 'Mobile' },
  { width: 1080, height: 1920, name: 'Mobile Interstitial', category: 'Mobile' },
  { width: 120, height: 20, name: 'Feature Phone Small', category: 'Mobile' },
  { width: 168, height: 28, name: 'Feature Phone Medium', category: 'Mobile' },
  { width: 216, height: 36, name: 'Feature Phone Large', category: 'Mobile' },

  // IAB Display
  { width: 900, height: 450, name: 'Half Page', category: 'IAB Display' },
  { width: 970, height: 250, name: 'Billboard', category: 'IAB Display' },
  { width: 728, height: 90, name: 'Leaderboard', category: 'IAB Display' },
  { width: 970, height: 90, name: 'Super Leaderboard', category: 'IAB Display' },
  { width: 300, height: 600, name: 'Half Page Vertical', category: 'IAB Display' },
  { width: 300, height: 1050, name: 'Portrait', category: 'IAB Display' },
  { width: 160, height: 600, name: 'Skyscraper', category: 'IAB Display' },
  { width: 300, height: 250, name: 'Medium Rectangle', category: 'IAB Display' },
  { width: 120, height: 60, name: 'Financial', category: 'IAB Display' },
  { width: 900, height: 1600, name: 'Full Page Portrait', category: 'IAB Display' },
  { width: 1200, height: 1920, name: 'Full Page Portrait', category: 'IAB Display' },
  { width: 450, height: 675, name: 'Full Page Portrait', category: 'IAB Display' },
  { width: 900, height: 1200, name: 'Full Page Portrait', category: 'IAB Display' },
  { width: 800, height: 450, name: 'Full Page Landscape', category: 'IAB Display' },
  { width: 1600, height: 900, name: 'Full Page Landscape', category: 'IAB Display' },
  { width: 1920, height: 1200, name: 'Full Page Landscape', category: 'IAB Display' },
  { width: 675, height: 450, name: 'Full Page Landscape', category: 'IAB Display' },
  { width: 1200, height: 900, name: 'Full Page Landscape', category: 'IAB Display' },
  { width: 120, height: 20, name: 'Feature Phone Small', category: 'IAB Display' },
];

const sizeMap = new Map<string, IABSize[]>();
for (const s of IAB_SIZES) {
  const key = `${s.width}x${s.height}`;
  if (!sizeMap.has(key)) sizeMap.set(key, []);
  sizeMap.get(key)!.push(s);
}

export function findIABMatches(w: number, h: number): IABSize[] {
  return sizeMap.get(`${w}x${h}`) || [];
}
