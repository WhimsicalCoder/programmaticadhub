import React, { useState } from 'react';
import { Calculator } from 'lucide-react';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card } from '@/components/ui/card';

interface CalculatorField {
  name: string;
  label: string;
  placeholder?: string;
}

interface CalculatorCardProps {
  title: string;
  description: string;
  formula: string;
  fields: CalculatorField[];
  calculate: (values: Record<string, number>) => number;
  resultLabel: string;
  resultExtras?: (values: Record<string, number>) => { label: string; value: string }[];
}

export const CalculatorCard = ({
  title,
  description,
  formula,
  fields,
  calculate,
  resultLabel,
  resultExtras
}: CalculatorCardProps) => {
  const [values, setValues] = useState<Record<string, string>>({});
  const [result, setResult] = useState<number | null>(null);
  const [numericVals, setNumericVals] = useState<Record<string, number>>({});

  const handleInputChange = (name: string, value: string) => {
    const newValues = { ...values, [name]: value };
    setValues(newValues);

    const nv: Record<string, number> = {};
    let allFilled = true;

    fields.forEach(field => {
      const val = parseFloat(newValues[field.name] || '0');
      if (isNaN(val) || newValues[field.name] === '') {
        allFilled = false;
      }
      nv[field.name] = val;
    });

    if (allFilled) {
      setResult(calculate(nv));
      setNumericVals(nv);
    } else {
      setResult(null);
    }
  };

  return (
    <Card className="bg-slate-800/50 border-slate-700 p-6 hover:border-primary/50 transition-all">
      <div className="flex items-start gap-3 mb-4">
        <div className="bg-gradient-to-br from-primary to-purple-600 p-2 rounded-lg">
          <Calculator className="w-5 h-5 text-white" />
        </div>
        <div className="flex-1">
          <h3 className="text-lg font-bold text-white mb-1">{title}</h3>
          <p className="text-sm text-slate-400 mb-2">{description}</p>
          <code className="text-xs text-cyan-400 bg-slate-900/50 px-2 py-1 rounded">
            {formula}
          </code>
        </div>
      </div>

      <div className="space-y-3 mb-4">
        {fields.map(field => (
          <div key={field.name}>
            <Label htmlFor={field.name} className="text-slate-300 text-sm mb-1">
              {field.label}
            </Label>
            <Input
              id={field.name}
              type="number"
              placeholder={field.placeholder || '0'}
              value={values[field.name] || ''}
              onChange={(e) => handleInputChange(field.name, e.target.value)}
              className="bg-slate-900/50 border-slate-600 text-white"
            />
          </div>
        ))}
      </div>

      {result !== null && (
        <div className="bg-gradient-to-r from-primary/20 to-purple-600/20 border border-primary/30 rounded-lg p-4">
          <div className="text-sm text-slate-400 mb-1">{resultLabel}</div>
          <div className="text-2xl font-bold gradient-text">
            {result.toLocaleString(undefined, { maximumFractionDigits: 2 })}
          </div>
          {resultExtras && resultExtras(numericVals).map((extra, i) => (
            <div key={i} className="mt-2 flex justify-between text-sm">
              <span className="text-slate-400">{extra.label}</span>
              <span className="text-foreground font-semibold">{extra.value}</span>
            </div>
          ))}
        </div>
      )}
    </Card>
  );
};
