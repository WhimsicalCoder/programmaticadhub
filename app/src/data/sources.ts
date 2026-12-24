import { TrendingUp, Mail, Radio, Bookmark, Briefcase, Eye } from 'lucide-react';

export const sources = [
  // Programmatic + AdTech
  { name: 'AdExchanger', url: 'https://www.adexchanger.com/', category: 'Programmatic + AdTech', description: 'Leading source for programmatic advertising news and analysis', color: 'bg-blue-600' },
  { name: 'Adweek', url: 'https://www.adweek.com/', category: 'Programmatic + AdTech', description: 'Breaking news in advertising, media, and marketing', color: 'bg-blue-600' },
  { name: 'Digiday', url: 'https://digiday.com/', category: 'Programmatic + AdTech', description: 'Modern marketing and media news for a digital world', color: 'bg-blue-600' },
  { name: 'ExchangeWire', url: 'https://www.exchangewire.com/', category: 'Programmatic + AdTech', description: 'Global news on ad tech, programmatic, and digital media', color: 'bg-blue-600' },
  { name: 'AdMonsters', url: 'https://www.admonsters.com/', category: 'Programmatic + AdTech', description: 'Ad operations and publisher revenue optimization', color: 'bg-blue-600' },
  { name: 'AdOps Insider', url: 'https://www.adopsinsider.com/', category: 'Programmatic + AdTech', description: 'Inside look at ad operations and technology', color: 'bg-blue-600' },
  { name: 'MarTech Today', url: 'https://martechtoday.com/', category: 'Programmatic + AdTech', description: 'Marketing technology news and analysis', color: 'bg-blue-600' },
  { name: 'AdTech Daily', url: 'https://www.adtechdaily.com/', category: 'Programmatic + AdTech', description: 'Daily digest of advertising technology news', color: 'bg-blue-600' },
  { name: 'The Drum', url: 'https://www.thedrum.com/', category: 'Programmatic + AdTech', description: 'Global media platform covering marketing and advertising', color: 'bg-blue-600' },
  { name: 'Mobile Dev Memo', url: 'https://mobiledevmemo.com/', category: 'Programmatic + AdTech', description: 'Mobile advertising and app monetization insights', color: 'bg-blue-600' },
  { name: 'IAB', url: 'https://www.iab.com/', category: 'Programmatic + AdTech', description: 'Interactive Advertising Bureau standards and research', color: 'bg-blue-600' },
  { name: 'Clearcode', url: 'https://clearcode.cc/resources/', category: 'Programmatic + AdTech', description: 'AdTech resources and technical guides', color: 'bg-blue-600' },
  { name: 'Jounce Media', url: 'https://jouncemedia.com/', category: 'Programmatic + AdTech', description: 'Programmatic advertising insights and consulting', color: 'bg-blue-600' },
  { name: 'The Current', url: 'https://www.thecurrent.com/', category: 'Programmatic + AdTech', description: 'News and insights on modern marketing and advertising from The Trade Desk', color: 'bg-blue-600' },
  { name: 'ANA', url: 'https://www.ana.net/', category: 'Programmatic + AdTech', description: 'Association of National Advertisers — marketing and advertising leadership', color: 'bg-blue-600' },
  { name: 'IAB Tech Lab', url: 'https://iabtechlab.com/', category: 'Programmatic + AdTech', description: 'Technical standards and solutions for the digital advertising industry', color: 'bg-blue-600' },
  { name: 'Fiducia', url: 'https://www.fiducia.eco/', category: 'Programmatic + AdTech', description: 'Sustainable digital advertising and eco-friendly ad tech solutions', color: 'bg-blue-600' },
  
  // MarTech
  { name: 'Chief Martec', url: 'https://chiefmartec.com/', category: 'MarTech', description: 'Marketing technology landscape and strategy by Scott Brinker', color: 'bg-purple-600' },
  { name: 'MarTech Series', url: 'https://martechseries.com/', category: 'MarTech', description: 'Marketing technology news, insights, and interviews', color: 'bg-purple-600' },
  { name: 'MarketingProfs', url: 'https://www.marketingprofs.com/', category: 'MarTech', description: 'Marketing know-how and best practices', color: 'bg-purple-600' },
  { name: 'Marketing Land', url: 'https://marketingland.com/', category: 'MarTech', description: 'Daily coverage of digital marketing and technology', color: 'bg-purple-600' },
  { name: 'CMSWire', url: 'https://www.cmswire.com/', category: 'MarTech', description: 'Customer experience and digital workplace insights', color: 'bg-purple-600' },
  { name: 'ClickZ', url: 'https://www.clickz.com/', category: 'MarTech', description: 'Digital marketing news and expert insights', color: 'bg-purple-600' },
  { name: 'CustomerThink', url: 'https://customerthink.com/', category: 'MarTech', description: 'Customer-centric business management community', color: 'bg-purple-600' },
  { name: 'MarTech Advisor', url: 'https://www.martechadvisor.com/', category: 'MarTech', description: 'Marketing technology reviews and insights', color: 'bg-purple-600' },
  
  // General Marketing
  { name: 'Marketing Dive', url: 'https://www.marketingdive.com/', category: 'General Marketing', description: 'News and analysis for marketing executives', color: 'bg-green-600' },
  { name: 'Campaign', url: 'https://www.campaignlive.com/', category: 'General Marketing', description: 'Global advertising and marketing intelligence', color: 'bg-green-600' },
  { name: 'MediaPost', url: 'https://www.mediapost.com/', category: 'General Marketing', description: 'News and commentary on media and marketing', color: 'bg-green-600' },
  { name: 'Marketing Week', url: 'https://www.marketingweek.com/', category: 'General Marketing', description: 'UK marketing news and career development', color: 'bg-green-600' },
  { name: 'Ad Age', url: 'https://adage.com/', category: 'General Marketing', description: 'Global news and insights on marketing and media', color: 'bg-green-600' },
  { name: 'Business Insider - Advertising', url: 'https://www.businessinsider.com/advertising', category: 'General Marketing', description: 'Advertising industry news and trends', color: 'bg-green-600' },
  { name: 'TechCrunch - Marketing', url: 'https://techcrunch.com/tag/marketing/', category: 'General Marketing', description: 'Tech startup and marketing innovation news', color: 'bg-green-600' },
  { name: 'Forbes - CMO Network', url: 'https://www.forbes.com/cmo-network/', category: 'General Marketing', description: 'Leadership insights for chief marketing officers', color: 'bg-green-600' },
  { name: 'eMarketer', url: 'https://www.emarketer.com/', category: 'General Marketing', description: 'Data-driven marketing research and insights', color: 'bg-green-600' },
  { name: 'MarketingCharts', url: 'https://www.marketingcharts.com/', category: 'General Marketing', description: 'Marketing data and charts from research sources', color: 'bg-green-600' },
  
  // Newsletters
  { name: 'Marketing Brew', url: 'https://www.marketingbrew.com/', category: 'Newsletters', description: 'Daily email newsletter on marketing trends', color: 'bg-orange-600' },
  { name: 'Marketing AI Institute', url: 'https://www.marketingaiinstitute.com/', category: 'Newsletters', description: 'AI applications in marketing', color: 'bg-orange-600' },
  { name: 'AdProfs', url: 'https://adprofs.co/', category: 'Newsletters', description: 'Advertising insights and analysis', color: 'bg-orange-600' },
  { name: 'The Refresh', url: 'https://therefreshnews.com/', category: 'Newsletters', description: 'Marketing and advertising news digest', color: 'bg-orange-600' },
  { name: 'AdTech Weekly', url: 'https://adtechweekly.com/', category: 'Newsletters', description: 'Weekly roundup of AdTech news', color: 'bg-orange-600' },
  { name: 'Reach & Frequency', url: 'https://reachfrequency.substack.com/', category: 'Newsletters', description: 'Advertising and media insights newsletter', color: 'bg-orange-600' },
  { name: 'Occam\'s Razor', url: 'https://www.kaushik.net/avinash/', category: 'Newsletters', description: 'Digital marketing and analytics by Avinash Kaushik', color: 'bg-orange-600' },
  { name: 'Elena Verna', url: 'https://www.elenaverna.com/', category: 'Newsletters', description: 'Growth and product-led strategy insights', color: 'bg-orange-600' },
  { name: 'Six Sells', url: 'https://www.sixsells.co.uk/blog', category: 'Newsletters', description: 'Sales and marketing blog insights', color: 'bg-orange-600' },
  { name: 'AdTech AdTalk Podcast', url: 'https://www.youtube.com/@AdTechAdTalk', category: 'Newsletters', description: 'Video podcast on advertising technology', color: 'bg-orange-600' },
  
  // DOOH
  { name: 'The OOH Insider', url: 'https://www.theoohinsider.com/', category: 'DOOH', description: 'Out-of-home advertising insights and trends', color: 'bg-pink-600' },
  { name: 'Daily DOOH', url: 'http://www.dailydooh.com/', category: 'DOOH', description: 'Digital out-of-home advertising news', color: 'bg-pink-600' },
  { name: 'OOH Today', url: 'https://oohtoday.com/', category: 'DOOH', description: 'Billboard and outdoor advertising updates', color: 'bg-pink-600' },
  { name: 'Signage Info', url: 'https://www.signageinfo.com/', category: 'DOOH', description: 'Digital signage industry news', color: 'bg-pink-600' },
  { name: 'Digital Signage Pulse', url: 'https://digitalsignagepulse.com/', category: 'DOOH', description: 'Digital signage technology and applications', color: 'bg-pink-600' },
  
  // Jobs
  { name: 'Jobs in AdTech', url: 'https://www.jobsinadtech.com/', category: 'Jobs', description: 'Advertising technology career opportunities', color: 'bg-indigo-600' },
  { name: 'Beeler Tech Jobs', url: 'https://www.beeler.tech/job-listings/', category: 'Jobs', description: 'AdTech and MarTech job listings', color: 'bg-indigo-600' },
  { name: 'Matt Lockshin Job Board', url: 'https://www.mattlockshin.com/job-board', category: 'Jobs', description: 'Digital roles in the progressive movement', color: 'bg-indigo-600' },
  { name: 'All Hands Jobs', url: 'https://jobs.all-hands.us/jobs', category: 'Jobs', description: 'Progressive political and advocacy jobs', color: 'bg-indigo-600' },
  { name: "Angie's Career Gazette", url: 'https://www.linkedin.com/newsletters/angie%E2%80%99s-career-gazette-7095304343079247872/', category: 'Jobs', description: 'LinkedIn newsletter for career opportunities', color: 'bg-indigo-600' },
  { name: 'High Impact Job Board', url: 'https://jobs.probablygood.org/', category: 'Jobs', description: 'High-impact career opportunities', color: 'bg-indigo-600' },
  { name: 'LinkedIn Job Time Filter', url: 'https://chromewebstore.google.com/detail/linkedin-job-time-filter/chjeeooccomnalbjgjlnkjaljelkcgpo?utm_source=item-share-cb', category: 'Jobs', description: 'Chrome extension to find fresh job postings', color: 'bg-indigo-600' },

  // Attention Worth
  { name: 'Attention Worth', url: 'https://attentionworth.com/', category: 'Other', description: 'How much the advertising industry has spent $$ on you.', color: 'bg-teal-600' }
];

export const categories = [
  { id: 'all', name: 'All Sources', icon: TrendingUp },
  { id: 'Programmatic + AdTech', name: 'Programmatic + AdTech', icon: Radio },
  { id: 'MarTech', name: 'MarTech', icon: TrendingUp },
  { id: 'General Marketing', name: 'General Marketing', icon: Bookmark },
  { id: 'Newsletters', name: 'Newsletters', icon: Mail },
  { id: 'DOOH', name: 'DOOH', icon: Radio },
  { id: 'Jobs', name: 'Jobs', icon: Briefcase },
  { id: 'Other', name: 'Other', icon: Eye }
];
