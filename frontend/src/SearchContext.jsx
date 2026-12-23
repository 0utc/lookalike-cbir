import { createContext, useContext, useMemo, useState } from "react";

// Keeps the last search (uploaded file, text, API response) while the user moves between pages.
const SearchContext = createContext(null);

export function SearchProvider({ children }) {
  const [search, setSearch] = useState(null); // { image: File|null, q: string, response }
  const value = useMemo(() => ({ search, setSearch }), [search]);
  return <SearchContext.Provider value={value}>{children}</SearchContext.Provider>;
}

export const useSearch = () => useContext(SearchContext);
