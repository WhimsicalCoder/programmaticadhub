import { LucideIcon } from 'lucide-react';

interface Category {
  id: string;
  name: string;
  icon: LucideIcon;
}

interface Source {
  category: string;
}

interface CategoryPillsProps {
  categories: Category[];
  selectedCategory: string;
  onCategoryChange: (categoryId: string) => void;
  sources: Source[];
}

export const CategoryPills = ({ 
  categories, 
  selectedCategory, 
  onCategoryChange,
  sources 
}: CategoryPillsProps) => {
  const getCount = (categoryId: string) => {
    if (categoryId === 'all') return sources.length;
    return sources.filter(s => s.category === categoryId).length;
  };

  return (
    <div className="flex flex-wrap gap-3 mb-12 justify-center">
      {categories.map((cat) => {
        const Icon = cat.icon;
        const isSelected = selectedCategory === cat.id;
        
        return (
          <button
            key={cat.id}
            onClick={() => onCategoryChange(cat.id)}
            className={`group flex items-center gap-2 px-5 py-2.5 rounded-full font-medium transition-all duration-300 ${
              isSelected
                ? 'bg-gradient-to-r from-purple-600 via-pink-600 to-cyan-600 text-white shadow-lg shadow-primary/30 scale-105'
                : 'bg-card text-muted-foreground hover:text-foreground border border-border hover:border-primary/50 hover:scale-105'
            }`}
          >
            <Icon className={`w-4 h-4 transition-transform duration-300 ${isSelected ? 'rotate-12' : 'group-hover:rotate-12'}`} />
            <span>{cat.name}</span>
            <span className={`text-xs px-2 py-0.5 rounded-full transition-colors ${
              isSelected 
                ? 'bg-white/20' 
                : 'bg-secondary text-muted-foreground group-hover:bg-primary/10 group-hover:text-primary'
            }`}>
              {getCount(cat.id)}
            </span>
          </button>
        );
      })}
    </div>
  );
};
