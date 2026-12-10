import { Search } from "lucide-react";

function SearchBar() {
    return (
        <div
            role="search"
            className="group flex w-full max-w-md items-center gap-3 rounded-full border border-velora-gold/40 bg-velora-white/5 px-4 py-2.5 transition-colors duration-300 focus-within:border-velora-gold focus-within:bg-velora-white/10 hover:border-velora-gold/70 motion-reduce:transition-none"
        >
            <span aria-hidden="true" className="shrink-0 text-velora-gold">
                <Search size={18} strokeWidth={1.75} />
            </span>

            <input
                type="search"
                placeholder="Search products"
                aria-label="Search products"
                className="w-full bg-transparent text-sm text-velora-white outline-none placeholder:text-velora-white/50 [&::-webkit-search-cancel-button]:hidden"
            />
        </div>
    );
}

export default SearchBar;