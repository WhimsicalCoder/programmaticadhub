import { ExternalLink } from 'lucide-react';

interface Source {
  name: string;
  url: string;
  category: string;
  description: string;
  color: string;
}

interface SourceCardProps {
  source: Source;
  index: number;
}

const colorMap: Record<string, string> = {
  'bg-blue-600': 'from-blue-500 to-blue-700',
  'bg-purple-600': 'from-purple-500 to-purple-700',
  'bg-green-600': 'from-green-500 to-green-700',
  'bg-orange-600': 'from-orange-500 to-orange-700',
  'bg-pink-600': 'from-pink-500 to-pink-700',
  'bg-indigo-600': 'from-indigo-500 to-indigo-700',
  'bg-teal-600': 'from-teal-500 to-teal-700',
};

export const SourceCard = ({ source, index }: SourceCardProps) => {
  const gradientClass = colorMap[source.color] || 'from-purple-500 to-pink-500';
  
  return (
    <a
      href={source.url}
      target="_blank"
      rel="noopener noreferrer"
      className="group relative bg-card rounded-2xl p-6 border border-border hover:border-primary/50 transition-all duration-500 hover:scale-105 hover:-translate-y-2 hover:shadow-2xl hover:shadow-primary/20"
      style={{
        animationDelay: `${index * 50}ms`
      }}
    >
      {/* Gradient background glow on hover */}
      <div className="absolute inset-0 rounded-2xl bg-gradient-to-br from-purple-500/0 via-pink-500/0 to-cyan-500/0 group-hover:from-purple-500/5 group-hover:via-pink-500/5 group-hover:to-cyan-500/5 transition-all duration-500" />
      
      <div className="relative">
        {/* Header */}
        <div className="flex items-start justify-between mb-4">
          <div className={`bg-gradient-to-br ${gradientClass} w-14 h-14 rounded-xl flex items-center justify-center text-white font-bold text-lg shadow-lg group-hover:scale-110 transition-transform duration-300`}>
            {source.name.substring(0, 2).toUpperCase()}
          </div>
          <ExternalLink className="w-5 h-5 text-muted-foreground group-hover:text-primary transition-all duration-300 group-hover:rotate-12 group-hover:scale-110" />
        </div>
        
        {/* Title */}
        <h3 className="text-foreground font-bold text-xl mb-3 group-hover:gradient-text transition-all duration-300">
          {source.name}
        </h3>
        
        {/* Description */}
        <p className="text-muted-foreground text-sm mb-4 line-clamp-2 leading-relaxed">
          {source.description}
        </p>
        
        {/* Footer */}
        <div className="flex items-center justify-between pt-3 border-t border-border/50">
          <span className="text-xs px-3 py-1.5 bg-secondary/50 text-muted-foreground rounded-full font-medium group-hover:bg-primary/10 group-hover:text-primary transition-colors">
            {source.category}
          </span>
          <span className="text-xs text-muted-foreground group-hover:text-primary transition-colors font-medium">
            Visit →
          </span>
        </div>
      </div>
    </a>
  );
};
