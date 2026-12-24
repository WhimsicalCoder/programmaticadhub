import { useParams } from 'react-router-dom';
import { CalculatorsView } from '@/components/calculators/CalculatorsView';
import { CreativeResizer } from '@/components/creative/CreativeResizer';
import AuctionSimulator from '@/components/openrtb/AuctionSimulator';
import SupplyPathInspector from '@/components/supplypath/SupplyPathInspector';
import NotFound from './NotFound';

const tools = [
  { id: 'calculators', name: 'Calculators', view: <CalculatorsView /> },
  { id: 'creative-resizer', name: 'Creative resizer', view: <CreativeResizer /> },
  { id: 'openrtb', name: 'OpenRTB auction', view: <AuctionSimulator /> },
  { id: 'supply-path', name: 'Supply path', view: <SupplyPathInspector /> },
];

const Tools = () => {
  const { tool } = useParams();
  const current = tools.find(t => t.id === tool);
  if (!current) return <NotFound />;
  return (
    <main className="max-w-7xl mx-auto px-5 py-8">
      <h1 className="sr-only">{current.name}</h1>
      <nav className="flex flex-wrap gap-2 mb-8" aria-label="Tools">
        {tools.map(t => (
          <a
            key={t.id}
            href={`${import.meta.env.BASE_URL}tools/${t.id}/`}
            aria-current={t.id === tool ? 'page' : undefined}
            className={`px-4 py-2 rounded-lg text-sm font-medium border ${
              t.id === tool ? 'bg-primary border-primary text-white' : 'border-border text-muted-foreground hover:text-foreground'}`}
          >
            {t.name}
          </a>
        ))}
      </nav>
      {current.view}
    </main>
  );
};

export default Tools;
