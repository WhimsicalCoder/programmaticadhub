import React, { useState } from 'react';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card } from '@/components/ui/card';
import { TrendingUp } from 'lucide-react';

export const PacingCalculator = () => {
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [budget, setBudget] = useState('');
  const [spend, setSpend] = useState('');

  const calculate = () => {
    if (!startDate || !endDate || !budget) return null;
    const start = new Date(startDate);
    const end = new Date(endDate);
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    
    const totalDays = Math.max(1, Math.ceil((end.getTime() - start.getTime()) / (1000 * 60 * 60 * 24)));
    const elapsedDays = Math.max(0, Math.ceil((today.getTime() - start.getTime()) / (1000 * 60 * 60 * 24)));
    const remainingDays = Math.max(1, totalDays - elapsedDays);
    
    const totalBudget = parseFloat(budget) || 0;
    const totalSpend = parseFloat(spend) || 0;
    const remainingBudget = totalBudget - totalSpend;
    
    const idealDailyBudget = totalBudget / totalDays;
    const idealSpendToDate = idealDailyBudget * elapsedDays;
    const pacingPercent = idealSpendToDate > 0 ? (totalSpend / idealSpendToDate) * 100 : 0;
    const recommendedDailySpend = remainingBudget / remainingDays;

    return { totalDays, elapsedDays, remainingDays, remainingBudget, idealDailyBudget, pacingPercent, recommendedDailySpend };
  };

  const result = calculate();
  const pacingStatus = result ? (result.pacingPercent > 110 ? 'Overpacing' : result.pacingPercent < 90 ? 'Underpacing' : 'On Track') : null;
  const pacingColor = pacingStatus === 'On Track' ? 'text-green-400' : pacingStatus === 'Overpacing' ? 'text-red-400' : 'text-yellow-400';

  return (
    <div className="space-y-4 animate-fade-in">
      <Card className="bg-card border-border p-6">
        <div className="flex items-center gap-3 mb-6">
          <div className="bg-gradient-to-br from-primary to-accent p-2.5 rounded-lg">
            <TrendingUp className="w-5 h-5 text-primary-foreground" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-foreground">Pacing Calculator</h3>
            <p className="text-sm text-muted-foreground">Track campaign spend pacing against budget</p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
          <div>
            <Label className="text-muted-foreground text-sm mb-1.5 block">Start Date</Label>
            <Input type="date" value={startDate} onChange={e => setStartDate(e.target.value)} className="bg-secondary/50 border-border text-foreground" />
          </div>
          <div>
            <Label className="text-muted-foreground text-sm mb-1.5 block">End Date</Label>
            <Input type="date" value={endDate} onChange={e => setEndDate(e.target.value)} className="bg-secondary/50 border-border text-foreground" />
          </div>
          <div>
            <Label className="text-muted-foreground text-sm mb-1.5 block">Total Budget ($)</Label>
            <Input type="number" placeholder="10000" value={budget} onChange={e => setBudget(e.target.value)} className="bg-secondary/50 border-border text-foreground" />
          </div>
          <div>
            <Label className="text-muted-foreground text-sm mb-1.5 block">Spend to Date ($)</Label>
            <Input type="number" placeholder="3500" value={spend} onChange={e => setSpend(e.target.value)} className="bg-secondary/50 border-border text-foreground" />
          </div>
        </div>

        {result && (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <div className="bg-secondary/50 border border-border rounded-lg p-3 text-center">
              <div className="text-xs text-muted-foreground mb-1">Pacing</div>
              <div className={`text-xl font-bold ${pacingColor}`}>{result.pacingPercent.toFixed(0)}%</div>
              <div className={`text-xs font-medium ${pacingColor}`}>{pacingStatus}</div>
            </div>
            <div className="bg-secondary/50 border border-border rounded-lg p-3 text-center">
              <div className="text-xs text-muted-foreground mb-1">Remaining Budget</div>
              <div className="text-xl font-bold text-foreground">${result.remainingBudget.toLocaleString(undefined, { maximumFractionDigits: 0 })}</div>
            </div>
            <div className="bg-secondary/50 border border-border rounded-lg p-3 text-center">
              <div className="text-xs text-muted-foreground mb-1">Days Remaining</div>
              <div className="text-xl font-bold text-foreground">{result.remainingDays}</div>
            </div>
            <div className="bg-secondary/50 border border-border rounded-lg p-3 text-center">
              <div className="text-xs text-muted-foreground mb-1">Rec. Daily Spend</div>
              <div className="text-xl font-bold gradient-text">${result.recommendedDailySpend.toLocaleString(undefined, { maximumFractionDigits: 2 })}</div>
            </div>
          </div>
        )}
      </Card>
    </div>
  );
};
