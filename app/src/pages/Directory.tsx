import { useState } from 'react';
import { SearchBar } from '@/components/SearchBar';
import { CategoryPills } from '@/components/CategoryPills';
import { SourceCard } from '@/components/SourceCard';
import { sources, categories } from '@/data/sources';

const Directory = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');

  const term = searchTerm.toLowerCase();
  const filteredSources = sources.filter(source =>
    (source.name.toLowerCase().includes(term) || source.description.toLowerCase().includes(term)) &&
    (selectedCategory === 'all' || source.category === selectedCategory));

  return (
    <main className="max-w-7xl mx-auto px-5 py-10">
      <header className="mb-10">
        <h1 className="text-3xl sm:text-5xl font-semibold tracking-tight mb-3">Ad tech resource directory</h1>
        <p className="text-muted-foreground text-lg mb-8">
          {sources.length} publications, newsletters and job boards for people who work in ad tech.
        </p>
        <SearchBar searchTerm={searchTerm} onSearchChange={setSearchTerm} />
      </header>
      <CategoryPills
        categories={categories}
        selectedCategory={selectedCategory}
        onCategoryChange={setSelectedCategory}
        sources={sources}
      />
      {filteredSources.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredSources.map((source, idx) => <SourceCard key={source.url} source={source} index={idx} />)}
        </div>
      ) : (
        <p className="text-muted-foreground py-16 text-center">No source matches that. Try another word or category.</p>
      )}
    </main>
  );
};

export default Directory;
