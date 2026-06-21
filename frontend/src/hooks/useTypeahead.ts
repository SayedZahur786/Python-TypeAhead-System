import { useCallback, useEffect, useRef, useState } from 'react';
import { fetchSuggestions, submitSearch, Suggestion } from '../api';

interface UseTypeaheadOptions {
  debounceMs?: number;
}

export function useTypeahead({ debounceMs = 300 }: UseTypeaheadOptions = {}) {
  const [query, setQuery] = useState('');
  const [suggestions, setSuggestions] = useState<Suggestion[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [activeIndex, setActiveIndex] = useState(-1);
  const debounceRef = useRef<ReturnType<typeof setTimeout>>();

  useEffect(() => {
    if (debounceRef.current) clearTimeout(debounceRef.current);

    if (!query.trim()) {
      setSuggestions([]);
      setLoading(false);
      setError(null);
      setActiveIndex(-1);
      return;
    }

    setLoading(true);
    setError(null);

    debounceRef.current = setTimeout(async () => {
      try {
        const results = await fetchSuggestions(query);
        setSuggestions(results);
        setActiveIndex(-1);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error');
        setSuggestions([]);
      } finally {
        setLoading(false);
      }
    }, debounceMs);

    return () => {
      if (debounceRef.current) clearTimeout(debounceRef.current);
    };
  }, [query, debounceMs]);

  const handleSearch = useCallback(async (searchQuery?: string) => {
    const q = (searchQuery ?? query).trim();
    if (!q) return;
    try {
      await submitSearch(q);
      setQuery(q);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Search failed');
    }
  }, [query]);

  const handleKeyDown = useCallback((e: React.KeyboardEvent) => {
    if (suggestions.length === 0) return;

    switch (e.key) {
      case 'ArrowDown':
        e.preventDefault();
        setActiveIndex((prev) => (prev + 1) % suggestions.length);
        break;
      case 'ArrowUp':
        e.preventDefault();
        setActiveIndex((prev) => (prev <= 0 ? suggestions.length - 1 : prev - 1));
        break;
      case 'Enter':
        e.preventDefault();
        if (activeIndex >= 0) {
          handleSearch(suggestions[activeIndex].query);
        } else {
          handleSearch();
        }
        break;
      case 'Escape':
        setSuggestions([]);
        setActiveIndex(-1);
        break;
    }
  }, [suggestions, activeIndex, handleSearch]);

  return {
    query,
    setQuery,
    suggestions,
    loading,
    error,
    activeIndex,
    handleSearch,
    handleKeyDown,
  };
}
