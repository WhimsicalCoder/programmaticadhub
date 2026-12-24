import React, { useState } from 'react';
import { CalculatorCard } from './CalculatorCard';
import { PacingCalculator } from './PacingCalculator';
import { BudgetCalculator } from './BudgetCalculator';
import { UTMBuilder } from './UTMBuilder';
import { Calculator, TrendingUp, DollarSign, Link, ChevronRight } from 'lucide-react';
import { ScrollArea } from '@/components/ui/scroll-area';

interface CalcItem {
  id: string;
  name: string;
  category: string;
  icon?: React.ReactNode;
}

const calculatorList: CalcItem[] = [
  // Tools
  { id: 'pacing', name: 'Pacing Calculator', category: 'Tools' },
  { id: 'budget', name: 'Budget Calculator', category: 'Tools' },
  { id: 'utm', name: 'UTM Builder', category: 'Tools' },
  // Core
  { id: 'cpm', name: 'CPM Calculator', category: 'Core Metrics' },
  { id: 'cpc', name: 'CPC Calculator', category: 'Core Metrics' },
  { id: 'cpa', name: 'CPA Calculator', category: 'Core Metrics' },
  { id: 'ctr', name: 'CTR Calculator', category: 'Core Metrics' },
  { id: 'cvr', name: 'Conversion Rate', category: 'Core Metrics' },
  // Revenue
  { id: 'ecpm', name: 'eCPM Calculator', category: 'Revenue' },
  { id: 'roas', name: 'ROAS Calculator', category: 'Revenue' },
  { id: 'margin', name: 'Margin Calculator', category: 'Revenue' },
  // Forecasting
  { id: 'frequency', name: 'Frequency Calculator', category: 'Forecasting' },
  { id: 'impression-forecast', name: 'Impression Forecast', category: 'Forecasting' },
  { id: 'net-to-gross', name: 'Net Cost to Gross', category: 'Revenue' },
  { id: 'gross-to-net', name: 'Gross Cost to Net', category: 'Revenue' },
  // Attribution
  { id: 'incrementality', name: 'Incrementality Lift', category: 'Attribution' },
  { id: 'cpur', name: 'Cost per Unique Reach', category: 'Attribution' },
  // Mobile
  { id: 'cpi', name: 'CPI Calculator', category: 'Mobile & App' },
  { id: 'retention', name: 'Retention Rate', category: 'Mobile & App' },
  { id: 'ltv', name: 'LTV Calculator', category: 'Mobile & App' },
];

const categories = [...new Set(calculatorList.map(c => c.category))];

export const CalculatorsView = () => {
  const [selectedId, setSelectedId] = useState('pacing');

  const renderCalculator = () => {
    switch (selectedId) {
      case 'pacing': return <PacingCalculator />;
      case 'budget': return <BudgetCalculator />;
      case 'utm': return <UTMBuilder />;
      case 'cpm':
        return <CalculatorCard title="CPM Calculator" description="Cost per Mille (Cost per 1,000 impressions)" formula="CPM = (Spend ÷ Impressions) × 1000" fields={[{ name: 'spend', label: 'Spend ($)', placeholder: '1000' }, { name: 'impressions', label: 'Impressions', placeholder: '100000' }]} calculate={(v) => (v.spend / v.impressions) * 1000} resultLabel="CPM" />;
      case 'cpc':
        return <CalculatorCard title="CPC Calculator" description="Cost per Click" formula="CPC = Spend ÷ Clicks" fields={[{ name: 'spend', label: 'Spend ($)', placeholder: '1000' }, { name: 'clicks', label: 'Clicks', placeholder: '500' }]} calculate={(v) => v.spend / v.clicks} resultLabel="CPC ($)" />;
      case 'cpa':
        return <CalculatorCard title="CPA Calculator" description="Cost per Acquisition" formula="CPA = Spend ÷ Conversions" fields={[{ name: 'spend', label: 'Spend ($)', placeholder: '1000' }, { name: 'conversions', label: 'Conversions', placeholder: '50' }]} calculate={(v) => v.spend / v.conversions} resultLabel="CPA ($)" />;
      case 'ctr':
        return <CalculatorCard title="CTR Calculator" description="Click-through Rate" formula="CTR = (Clicks ÷ Impressions) × 100" fields={[{ name: 'clicks', label: 'Clicks', placeholder: '500' }, { name: 'impressions', label: 'Impressions', placeholder: '100000' }]} calculate={(v) => (v.clicks / v.impressions) * 100} resultLabel="CTR (%)" />;
      case 'cvr':
        return <CalculatorCard title="Conversion Rate" description="CVR Calculator" formula="CVR = (Conversions ÷ Clicks) × 100" fields={[{ name: 'conversions', label: 'Conversions', placeholder: '50' }, { name: 'clicks', label: 'Clicks', placeholder: '500' }]} calculate={(v) => (v.conversions / v.clicks) * 100} resultLabel="CVR (%)" />;
      case 'ecpm':
        return <CalculatorCard title="eCPM Calculator" description="Effective CPM" formula="eCPM = (Revenue ÷ Impressions) × 1000" fields={[{ name: 'revenue', label: 'Revenue ($)', placeholder: '5000' }, { name: 'impressions', label: 'Impressions', placeholder: '1000000' }]} calculate={(v) => (v.revenue / v.impressions) * 1000} resultLabel="eCPM ($)" />;
      case 'roas':
        return <CalculatorCard title="ROAS Calculator" description="Return on Ad Spend" formula="ROAS = Revenue ÷ Spend" fields={[{ name: 'revenue', label: 'Revenue ($)', placeholder: '5000' }, { name: 'spend', label: 'Spend ($)', placeholder: '1000' }]} calculate={(v) => v.revenue / v.spend} resultLabel="ROAS" />;
      case 'margin':
        return <CalculatorCard title="Margin Calculator" description="Take Rate / Profit Margin" formula="Margin = ((Revenue - Cost) ÷ Revenue) × 100" fields={[{ name: 'revenue', label: 'Revenue ($)', placeholder: '5000' }, { name: 'cost', label: 'Media Cost ($)', placeholder: '3000' }]} calculate={(v) => ((v.revenue - v.cost) / v.revenue) * 100} resultLabel="Margin (%)" />;
      case 'frequency':
        return <CalculatorCard title="Frequency Calculator" description="Average frequency of ad exposure" formula="Frequency = Impressions ÷ Reach" fields={[{ name: 'impressions', label: 'Impressions', placeholder: '100000' }, { name: 'reach', label: 'Reach (Unique Users)', placeholder: '25000' }]} calculate={(v) => v.impressions / v.reach} resultLabel="Frequency" />;
      case 'impression-forecast':
        return <CalculatorCard title="Impression Forecast" description="Forecast total impressions" formula="Impressions = (Budget ÷ CPM) × 1000" fields={[{ name: 'budget', label: 'Budget ($)', placeholder: '1000' }, { name: 'cpm', label: 'CPM ($)', placeholder: '5' }]} calculate={(v) => (v.budget / v.cpm) * 1000} resultLabel="Impressions" />;
      case 'net-to-gross':
        return <CalculatorCard title="Net Cost to Gross" description="Calculate gross cost and commission from net cost" formula="Gross = Net ÷ (1 - Commission%/100)" fields={[{ name: 'net', label: 'Net Cost ($)', placeholder: '8500' }, { name: 'commission', label: 'Commission (%)', placeholder: '15' }]} calculate={(v) => v.net / (1 - v.commission / 100)} resultLabel="Gross Cost ($)" resultExtras={(v) => [{ label: 'Commission Amount', value: `$${(v.net / (1 - v.commission / 100) - v.net).toLocaleString(undefined, { maximumFractionDigits: 2 })}` }]} />;
      case 'gross-to-net':
        return <CalculatorCard title="Gross Cost to Net" description="Calculate net cost and commission from gross cost" formula="Net = Gross × (1 - Commission%/100)" fields={[{ name: 'gross', label: 'Gross Cost ($)', placeholder: '10000' }, { name: 'commission', label: 'Commission (%)', placeholder: '15' }]} calculate={(v) => v.gross * (1 - v.commission / 100)} resultLabel="Net Cost ($)" resultExtras={(v) => [{ label: 'Commission Amount', value: `$${(v.gross * v.commission / 100).toLocaleString(undefined, { maximumFractionDigits: 2 })}` }]} />;
      case 'incrementality':
        return <CalculatorCard title="Incrementality Lift" description="Measure true incremental value" formula="Lift = ((Test - Control) ÷ Control) × 100" fields={[{ name: 'test', label: 'Test Conversions', placeholder: '100' }, { name: 'control', label: 'Control Conversions', placeholder: '80' }]} calculate={(v) => ((v.test - v.control) / v.control) * 100} resultLabel="Lift (%)" />;
      case 'cpur':
        return <CalculatorCard title="Cost per Unique Reach" description="CPUR Calculator" formula="CPUR = Spend ÷ Unique Users Reached" fields={[{ name: 'spend', label: 'Spend ($)', placeholder: '5000' }, { name: 'reach', label: 'Unique Users', placeholder: '50000' }]} calculate={(v) => v.spend / v.reach} resultLabel="CPUR ($)" />;
      case 'cpi':
        return <CalculatorCard title="CPI Calculator" description="Cost per Install" formula="CPI = Spend ÷ Installs" fields={[{ name: 'spend', label: 'Spend ($)', placeholder: '1000' }, { name: 'installs', label: 'Installs', placeholder: '500' }]} calculate={(v) => v.spend / v.installs} resultLabel="CPI ($)" />;
      case 'retention':
        return <CalculatorCard title="Retention Rate" description="User retention percentage" formula="Retention = (Returning Users ÷ Total Users) × 100" fields={[{ name: 'returning', label: 'Returning Users', placeholder: '400' }, { name: 'total', label: 'Total Users', placeholder: '1000' }]} calculate={(v) => (v.returning / v.total) * 100} resultLabel="Retention Rate (%)" />;
      case 'ltv':
        return <CalculatorCard title="LTV Calculator" description="Lifetime Value" formula="LTV = ARPU × Average Lifespan (months)" fields={[{ name: 'arpu', label: 'ARPU ($)', placeholder: '10' }, { name: 'lifespan', label: 'Avg Lifespan (months)', placeholder: '12' }]} calculate={(v) => v.arpu * v.lifespan} resultLabel="LTV ($)" />;
      default: return null;
    }
  };

  return (
    <div className="flex gap-6 animate-fade-in min-h-[600px]">
      {/* Sidebar */}
      <div className="w-64 shrink-0 hidden md:block">
        <div className="bg-card border border-border rounded-xl sticky top-8 overflow-hidden">
          <div className="p-4 border-b border-border">
            <div className="flex items-center gap-2">
              <Calculator className="w-5 h-5 text-primary" />
              <h2 className="font-bold text-foreground">Calculators</h2>
            </div>
            <p className="text-xs text-muted-foreground mt-1">{calculatorList.length} tools available</p>
          </div>
          <ScrollArea className="h-[500px]">
            <div className="p-2">
              {categories.map(cat => (
                <div key={cat} className="mb-3">
                  <div className="text-[10px] uppercase tracking-wider text-muted-foreground font-semibold px-3 py-1.5">
                    {cat}
                  </div>
                  {calculatorList.filter(c => c.category === cat).map(calc => (
                    <button
                      key={calc.id}
                      onClick={() => setSelectedId(calc.id)}
                      className={`w-full text-left px-3 py-2 rounded-lg text-sm transition-all flex items-center justify-between group ${
                        selectedId === calc.id
                          ? 'bg-primary/20 text-primary font-medium'
                          : 'text-muted-foreground hover:text-foreground hover:bg-secondary/50'
                      }`}
                    >
                      {calc.name}
                      <ChevronRight className={`w-3 h-3 transition-opacity ${selectedId === calc.id ? 'opacity-100 text-primary' : 'opacity-0 group-hover:opacity-50'}`} />
                    </button>
                  ))}
                </div>
              ))}
            </div>
          </ScrollArea>
        </div>
      </div>

      {/* Mobile selector */}
      <div className="md:hidden w-full">
        <select
          value={selectedId}
          onChange={e => setSelectedId(e.target.value)}
          className="w-full mb-4 bg-card border border-border rounded-lg px-3 py-2.5 text-foreground text-sm"
        >
          {categories.map(cat => (
            <optgroup key={cat} label={cat}>
              {calculatorList.filter(c => c.category === cat).map(calc => (
                <option key={calc.id} value={calc.id}>{calc.name}</option>
              ))}
            </optgroup>
          ))}
        </select>
        {renderCalculator()}
      </div>

      {/* Main content */}
      <div className="flex-1 hidden md:block">
        {renderCalculator()}
      </div>
    </div>
  );
};
