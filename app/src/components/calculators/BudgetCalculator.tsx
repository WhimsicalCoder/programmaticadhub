import React, { useState } from 'react';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card } from '@/components/ui/card';
import { DollarSign } from 'lucide-react';

export const BudgetCalculator = () => {
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [budget, setBudget] = useState('');

  const calculate = () => {
    if (!startDate || !endDate || !budget) return null;
    const start = new Date(startDate);
    const end = new Date(endDate);
    const totalDays = Math.max(1, Math.ceil((end.getTime() - start.getTime()) / (1000 * 60 * 60 * 24)));
    const totalBudget = parseFloat(budget) || 0;
    const dailyBudget = totalBudget / totalDays;
    const weeklyBudget = dailyBudget * 7;
    const weekdays = Math.ceil(totalDays * (5 / 7));
    const weekdayBudget = totalBudget / weekdays;

    return { totalDays, dailyBudget, weeklyBudget, weekdays, weekdayBudget };
  };

  const result = calculate();

  return (
    <div className="space-y-4 animate-fade-in">
      <Card className="bg-card border-border p-6">
        <div className="flex items-center gap-3 mb-6">
          <div className="bg-gradient-to-br from-primary to-accent p-2.5 rounded-lg">
            <DollarSign className="w-5 h-5 text-primary-foreground" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-foreground">Budget Calculator</h3>
            <p className="text-sm text-muted-foreground">Break down total budget into daily allocations</p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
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
        </div>

        {result && (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <div className="bg-secondary/50 border border-border rounded-lg p-3 text-center">
              <div className="text-xs text-muted-foreground mb-1">Campaign Days</div>
              <div className="text-xl font-bold text-foreground">{result.totalDays}</div>
            </div>
            <div className="bg-secondary/50 border border-border rounded-lg p-3 text-center">
              <div className="text-xs text-muted-foreground mb-1">Daily Budget</div>
              <div className="text-xl font-bold gradient-text">${result.dailyBudget.toLocaleString(undefined, { maximumFractionDigits: 2 })}</div>
            </div>
            <div className="bg-secondary/50 border border-border rounded-lg p-3 text-center">
              <div className="text-xs text-muted-foreground mb-1">Weekly Budget</div>
              <div className="text-xl font-bold text-foreground">${result.weeklyBudget.toLocaleString(undefined, { maximumFractionDigits: 2 })}</div>
            </div>
            <div className="bg-secondary/50 border border-border rounded-lg p-3 text-center">
              <div className="text-xs text-muted-foreground mb-1">Weekday Only</div>
              <div className="text-xl font-bold text-foreground">${result.weekdayBudget.toLocaleString(undefined, { maximumFractionDigits: 2 })}</div>
            </div>
          </div>
        )}
      </Card>
    </div>
  );
};
