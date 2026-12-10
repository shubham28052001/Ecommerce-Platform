import {
    useContext,
    useEffect,
    useLayoutEffect,
    useRef,
    useState,
} from "react";
import { Link, NavLink, useLocation, useNavigate } from "react-router-dom";
import { AuthContext } from "../../context/AuthContext";
import { Heart, ShoppingBag, Search, LogOut, X } from "lucide-react";
import AnnounceMent from "./AnnounceMent";
import SearchBar from "./SearchBar";
import LOGO from "./LOGO";

const navLinks = [
    { name: "Home", path: "/" },
    { name: "Shop", path: "/shop" },
    { name: "Categories", path: "/categories" },
    { name: "About", path: "/about" },
    { name: "Contact", path: "/contact" },
];

const actions = [
    { to: "/wishlist", label: "Wishlist", Icon: Heart },
    { to: "/cart", label: "Cart", Icon: ShoppingBag },
];

const isActivePath = (pathname, path) =>
    path === "/" ? pathname === "/" : pathname.startsWith(path);

const iconBtn =
    "grid h-10 w-10 place-items-center rounded-full transition duration-200 hover:bg-velora-gold hover:text-velora-black focus-visible:bg-velora-gold focus-visible:text-velora-black focus-visible:outline-none";

function Navbar() {
    const { user, isAuthenticated, loading, logout } = useContext(AuthContext);
    const { pathname } = useLocation();
    const navigate = useNavigate();

    const [menuOpen, setMenuOpen] = useState(false);
    const [scrolled, setScrolled] = useState(false);
    const [search, setSearch] = useState("");
    const [logoutError, setLogoutError] = useState("");

    const itemRefs = useRef([]);
    const [hovered, setHovered] = useState(null);
    const [pill, setPill] = useState({ left: 0, width: 0, ready: false });

    const activeIndex = navLinks.findIndex((l) => isActivePath(pathname, l.path));
    const pillIndex = hovered ?? activeIndex;

    useLayoutEffect(() => {
        const place = () => {
            const el = itemRefs.current[pillIndex];
            if (!el) return setPill((p) => ({ ...p, ready: false }));
            setPill({ left: el.offsetLeft, width: el.offsetWidth, ready: true });
        };
        place();
        window.addEventListener("resize", place);
        return () => window.removeEventListener("resize", place);
    }, [pillIndex]);

    // Hide the announcement bar as soon as the page scrolls.
    useEffect(() => {
        const onScroll = () => setScrolled(window.scrollY > 0);
        onScroll();
        window.addEventListener("scroll", onScroll, { passive: true });
        return () => window.removeEventListener("scroll", onScroll);
    }, []);

    // Close drawer on navigation
    useEffect(() => setMenuOpen(false), [pathname]);

    // Lock page scroll + Escape to close while the drawer is open
    useEffect(() => {
        if (!menuOpen) return;
        const prev = document.body.style.overflow;
        document.body.style.overflow = "hidden";
        const onKey = (e) => e.key === "Escape" && setMenuOpen(false);
        window.addEventListener("keydown", onKey);
        return () => {
            document.body.style.overflow = prev;
            window.removeEventListener("keydown", onKey);
        };
    }, [menuOpen]);

    // Auto-hide the logout error
    useEffect(() => {
        if (!logoutError) return;
        const t = setTimeout(() => setLogoutError(""), 6000);
        return () => clearTimeout(t);
    }, [logoutError]);

    const handleSearch = (e) => {
        e.preventDefault();
        const q = search.trim();
        if (!q) return;
        navigate(`/shop?search=${encodeURIComponent(q)}`);
        setSearch("");
        setMenuOpen(false);
    };

    const handleLogout = async () => {
        setLogoutError("");
        try {
            await logout();
        } catch (error) {
            setLogoutError(
                error.response?.data?.message ||
                "You were signed out on this device, but server logout failed."
            );
        } finally {
            setMenuOpen(false);
        }
    };

    const isAdmin = !loading && user?.role === "admin";
    const showGuest = !loading && !isAuthenticated;
    const showUser = !loading && isAuthenticated;
    const initial = user?.name?.trim()?.[0]?.toUpperCase();

    return (
        <header className="sticky top-0 z-50 w-full font-sans">
            {!scrolled && <AnnounceMent />}

            <nav
                className={`border-b-2 border-velora-gold bg-velora-black transition-shadow duration-300 ${scrolled ? "shadow-[0_14px_30px_-14px_rgba(0,0,0,0.8)]" : ""
                    }`}
            >
                <div
                    className="mx-auto flex h-20 max-w-380 items-center gap-6 px-4 md:h-24 md:px-6"
                >
                    <LOGO />

                    {/* Desktop links: capsule track with a gliding gold pill */}
                    <div
                        onMouseLeave={() => setHovered(null)}
                        className="relative ml-2 hidden items-center rounded-full border border-velora-gold/30 p-1 xl:flex"
                    >
                        <span
                            aria-hidden="true"
                            className={`pointer-events-none absolute bottom-1 top-1 rounded-full bg-velora-gold transition-[left,width,opacity] duration-500 ease-[cubic-bezier(0.65,0,0.2,1)] motion-reduce:transition-none ${pill.ready ? "opacity-100" : "opacity-0"
                                }`}
                            style={{ left: pill.left, width: pill.width }}
                        />
                        {navLinks.map((link, i) => (
                            <NavLink
                                key={link.path}
                                to={link.path}
                                end={link.path === "/"}
                                ref={(el) => (itemRefs.current[i] = el)}
                                onMouseEnter={() => setHovered(i)}
                                onFocus={() => setHovered(i)}
                                onBlur={() => setHovered(null)}
                                className={`relative z-10 rounded-full px-4 py-2 font-display text-sm font-medium tracking-wide transition-colors duration-300 focus-visible:outline-none ${pillIndex === i
                                    ? "text-velora-black"
                                    : "text-velora-white"
                                    }`}
                            >
                                {link.name}
                            </NavLink>
                        ))}
                    </div>

                    <SearchBar />

                    <div className="ml-auto hidden items-center gap-4 xl:flex">
                        {isAdmin && (
                            <Link
                                to="/admin"
                                className="rounded-full border border-velora-gold px-4 py-2 text-sm font-semibold text-velora-gold transition hover:bg-velora-gold hover:text-velora-black"
                            >
                                Admin panel
                            </Link>
                        )}

                        {showGuest && (
                            <div className="flex items-center gap-3 text-sm font-medium">
                                <Link
                                    to="/login"
                                    className="px-1 text-velora-white transition hover:text-velora-gold"
                                >
                                    Login
                                </Link>
                                <Link
                                    to="/register"
                                    className="rounded-full bg-velora-gold px-4 py-2 text-velora-black transition hover:bg-velora-gold-hover"
                                >
                                    Register
                                </Link>
                            </div>
                        )}

                        <div className="flex items-center rounded-full border border-velora-gold/40 p-1 text-velora-white">
                            {actions.map(({ to, label, Icon }) => (
                                <Link key={to} to={to} aria-label={label} className={iconBtn}>
                                    <Icon size={20} strokeWidth={1.75} />
                                </Link>
                            ))}
                            {showUser && (
                                <>
                                    <span
                                        aria-hidden="true"
                                        className="mx-1 h-5 w-px bg-velora-gold/40"
                                    />
                                    {initial && (
                                        <span
                                            title={user?.name}
                                            className="grid h-8 w-8 place-items-center rounded-full border border-velora-gold text-sm font-semibold text-velora-gold"
                                        >
                                            {initial}
                                        </span>
                                    )}
                                    <button
                                        type="button"
                                        onClick={handleLogout}
                                        aria-label="Logout"
                                        title="Logout"
                                        className={iconBtn}
                                    >
                                        <LogOut size={20} strokeWidth={1.75} />
                                    </button>
                                </>
                            )}
                        </div>
                    </div>

                    {/* Mobile: cart stays reachable, burger opens the drawer */}
                    <div className="ml-auto flex items-center gap-2 text-velora-white xl:hidden">
                        <Link
                            to="/cart"
                            aria-label="Cart"
                            className="grid h-11 w-11 place-items-center rounded-full transition hover:text-velora-gold"
                        >
                            <ShoppingBag size={22} strokeWidth={1.75} />
                        </Link>

                        <button
                            type="button"
                            onClick={() => setMenuOpen((v) => !v)}
                            aria-label={menuOpen ? "Close menu" : "Open menu"}
                            aria-expanded={menuOpen}
                            className="relative grid h-11 w-11 place-items-center rounded-full border border-velora-gold/60 transition hover:border-velora-gold"
                        >
                            <span
                                className={`absolute h-px w-5 bg-velora-gold transition-transform duration-300 ${menuOpen ? "rotate-45" : "-translate-y-1"
                                    }`}
                            />
                            <span
                                className={`absolute h-px w-5 bg-velora-gold transition-transform duration-300 ${menuOpen ? "-rotate-45" : "translate-y-1"
                                    }`}
                            />
                        </button>
                    </div>
                </div>
            </nav>

            {/* Logout error, in brand colors */}
            {logoutError && (
                <div
                    role="alert"
                    className="flex items-center justify-center gap-3 border-b border-velora-gold bg-velora-black px-4 py-2 text-sm text-velora-gold"
                >
                    <span>{logoutError}</span>
                    <button
                        type="button"
                        onClick={() => setLogoutError("")}
                        aria-label="Dismiss message"
                        className="shrink-0 text-velora-white/70 transition hover:text-velora-gold"
                    >
                        <X size={16} />
                    </button>
                </div>
            )}

            {/* Mobile drawer */}
            <div
                className={`fixed inset-0 z-60 transition-[visibility] xl:hidden ${menuOpen ? "visible delay-0" : "invisible delay-300"
                    }`}
                aria-hidden={!menuOpen}
            >
                <button
                    type="button"
                    tabIndex={-1}
                    aria-label="Close menu"
                    onClick={() => setMenuOpen(false)}
                    className={`absolute inset-0 bg-black/70 backdrop-blur-sm transition-opacity duration-300 ${menuOpen ? "opacity-100" : "opacity-0"
                        }`}
                />

                <aside
                    className={`absolute right-0 top-0 flex h-full w-full max-w-sm flex-col overflow-y-auto border-l-2 border-velora-gold bg-velora-black px-6 pb-8 pt-5 transition-transform duration-300 ease-out motion-reduce:transition-none ${menuOpen ? "translate-x-0" : "translate-x-full"
                        }`}
                >
                    <div className="flex items-center justify-between">
                        <LOGO />
                        <button
                            type="button"
                            onClick={() => setMenuOpen(false)}
                            aria-label="Close menu"
                            className="relative grid h-11 w-11 place-items-center rounded-full border border-velora-gold/60"
                        >
                            <span className="absolute h-px w-5 rotate-45 bg-velora-gold" />
                            <span className="absolute h-px w-5 -rotate-45 bg-velora-gold" />
                        </button>
                    </div>

                    {showUser && user?.name && (
                        <p className="mt-6 flex items-center gap-3 text-sm text-velora-white/70">
                            <span className="grid h-8 w-8 place-items-center rounded-full border border-velora-gold text-sm font-semibold text-velora-gold">
                                {initial}
                            </span>
                            Signed in as {user.name}
                        </p>
                    )}

                    <form
                        onSubmit={handleSearch}
                        className="mt-6 flex items-center gap-3 border-b border-velora-gold/50 pb-3 focus-within:border-velora-gold"
                    >
                        <Search size={18} className="text-velora-gold" />
                        <input
                            type="search"
                            placeholder="Search products"
                            value={search}
                            onChange={(e) => setSearch(e.target.value)}
                            className="w-full bg-transparent text-base text-velora-white outline-none placeholder:text-velora-white/50"
                        />
                    </form>

                    <div className="mt-6 flex flex-col">
                        {navLinks.map((link) => {
                            const active = isActivePath(pathname, link.path);
                            return (
                                <NavLink
                                    key={link.path}
                                    to={link.path}
                                    end={link.path === "/"}
                                    className={`flex items-center gap-4 border-b border-velora-white/10 py-4 font-serif text-3xl transition-colors ${active
                                        ? "text-velora-gold"
                                        : "text-velora-white hover:text-velora-gold"
                                        }`}
                                >
                                    <span
                                        aria-hidden="true"
                                        className={`h-2 w-2 rotate-45 bg-velora-gold transition-all duration-300 ${active ? "scale-100 opacity-100" : "scale-0 opacity-0"
                                            }`}
                                    />
                                    {link.name}
                                </NavLink>
                            );
                        })}

                        {isAdmin && (
                            <Link
                                to="/admin"
                                className="mt-6 rounded-full bg-velora-gold px-5 py-3 text-center text-sm font-semibold text-velora-black transition hover:bg-velora-gold-hover"
                            >
                                Admin panel
                            </Link>
                        )}

                        {showGuest && (
                            <div className="mt-6 grid grid-cols-2 gap-3">
                                <Link
                                    to="/login"
                                    className="rounded-full border border-velora-gold px-5 py-3 text-center text-sm font-semibold text-velora-gold transition hover:bg-velora-gold hover:text-velora-black"
                                >
                                    Login
                                </Link>
                                <Link
                                    to="/register"
                                    className="rounded-full bg-velora-gold px-5 py-3 text-center text-sm font-semibold text-velora-black transition hover:bg-velora-gold-hover"
                                >
                                    Register
                                </Link>
                            </div>
                        )}
                    </div>

                    <div
                        className={`mt-auto grid gap-3 pt-10 ${showUser ? "grid-cols-3" : "grid-cols-2"
                            }`}
                    >
                        {actions.map(({ to, label, Icon }) => (
                            <Link
                                key={to}
                                to={to}
                                className="flex flex-col items-center gap-2 rounded-2xl border border-velora-gold/30 py-4 text-sm text-velora-white transition hover:border-velora-gold hover:text-velora-gold"
                            >
                                <Icon size={22} strokeWidth={1.75} />
                                {label}
                            </Link>
                        ))}
                        {showUser && (
                            <button
                                type="button"
                                onClick={handleLogout}
                                className="flex flex-col items-center gap-2 rounded-2xl border border-velora-gold/30 py-4 text-sm text-velora-white transition hover:border-velora-gold hover:text-velora-gold"
                            >
                                <LogOut size={22} strokeWidth={1.75} />
                                Logout
                            </button>
                        )}
                    </div>
                </aside>
            </div>
        </header>
    );
}

export default Navbar;