import React, { useState } from 'react';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Copy, Check, Link } from 'lucide-react';

const utmFields = [
  { name: 'url', label: 'Website URL', placeholder: 'https://example.com/landing-page', required: true },
  { name: 'source', label: 'Campaign Source', placeholder: 'google, facebook, newsletter' },
  { name: 'medium', label: 'Campaign Medium', placeholder: 'cpc, email, social' },
  { name: 'campaign', label: 'Campaign Name', placeholder: 'spring_sale' },
  { name: 'term', label: 'Campaign Term (optional)', placeholder: 'running+shoes' },
  { name: 'content', label: 'Campaign Content (optional)', placeholder: 'banner_ad_1' },
];

export const UTMBuilder = () => {
  const [values, setValues] = useState<Record<string, string>>({});
  const [copied, setCopied] = useState(false);

  const handleChange = (name: string, value: string) => {
    setValues(prev => ({ ...prev, [name]: value }));
  };

  const buildUrl = () => {
    const base = values.url?.trim();
    if (!base) return '';
    const params = new URLSearchParams();
    if (values.source) params.set('utm_source', values.source);
    if (values.medium) params.set('utm_medium', values.medium);
    if (values.campaign) params.set('utm_campaign', values.campaign);
    if (values.term) params.set('utm_term', values.term);
    if (values.content) params.set('utm_content', values.content);
    const qs = params.toString();
    if (!qs) return base;
    return `${base}${base.includes('?') ? '&' : '?'}${qs}`;
  };

  const generatedUrl = buildUrl();

  const handleCopy = async () => {
    if (generatedUrl) {
      await navigator.clipboard.writeText(generatedUrl);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="space-y-4 animate-fade-in">
      <Card className="bg-card border-border p-6">
        <div className="flex items-center gap-3 mb-6">
          <div className="bg-gradient-to-br from-primary to-accent p-2.5 rounded-lg">
            <Link className="w-5 h-5 text-primary-foreground" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-foreground">UTM Builder</h3>
            <p className="text-sm text-muted-foreground">Build campaign tracking URLs with UTM parameters</p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
          {utmFields.map(field => (
            <div key={field.name} className={field.name === 'url' ? 'md:col-span-2' : ''}>
              <Label className="text-muted-foreground text-sm mb-1.5 block">
                {field.label}
              </Label>
              <Input
                placeholder={field.placeholder}
                value={values[field.name] || ''}
                onChange={(e) => handleChange(field.name, e.target.value)}
                className="bg-secondary/50 border-border text-foreground"
              />
            </div>
          ))}
        </div>

        {generatedUrl && values.url && (
          <div className="bg-secondary/50 border border-border rounded-lg p-4">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-muted-foreground">Generated URL</span>
              <Button
                size="sm"
                variant="ghost"
                onClick={handleCopy}
                className="text-primary hover:text-primary/80"
              >
                {copied ? <Check className="w-4 h-4 mr-1" /> : <Copy className="w-4 h-4 mr-1" />}
                {copied ? 'Copied!' : 'Copy'}
              </Button>
            </div>
            <p className="text-sm text-foreground break-all font-mono bg-background/50 p-3 rounded">
              {generatedUrl}
            </p>
          </div>
        )}
      </Card>
    </div>
  );
};
