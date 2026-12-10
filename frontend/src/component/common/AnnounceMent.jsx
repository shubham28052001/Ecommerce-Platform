import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Truck, Headset, ShieldCheck } from "lucide-react";

const messages = [
    {
        Icon: Truck,
        text: (
            <>
                Free shipping on orders above{" "}
                <span className="font-semibold text-velora-gold">₹999</span>
            </>
        ),
    },
    {
        Icon: Headset,
        text: "Customer support available 24/7",
        to: "/contact",
    },
    {
        Icon: ShieldCheck,
        text: "100% secure payments",
    },
];

function Item({ Icon, text, to }) {
    const content = (
        <>
            <Icon size={16} strokeWidth={1.75} className="shrink-0 text-velora-gold" />
            <span>{text}</span>
        </>
    );
    const base = "flex items-center gap-2";
    return to ? (
        <Link
            to={to}
            className={`${base} transition-colors hover:text-velora-gold focus-visible:text-velora-gold focus-visible:outline-none`}
        >
            {content}
        </Link>
    ) : (
        <div className={base}>{content}</div>
    );
}

function Diamond() {
    return (
        <span
            aria-hidden="true"
            className="h-1.5 w-1.5 rotate-45 bg-velora-gold/70"
        />
    );
}

function AnnounceMent() {
    const [index, setIndex] = useState(0);

    // Mobile: rotate one message at a time
    useEffect(() => {
        const t = setInterval(
            () => setIndex((i) => (i + 1) % messages.length),
            3500
        );
        return () => clearInterval(t);
    }, []);

    return (
        <div className="relative bg-velora-black text-xs text-velora-white">
            {/* Desktop: all three messages */}
            <div className="mx-auto hidden max-w-380 items-center justify-between px-6 py-2.5 md:flex">
                <Item {...messages[0]} />
                <div className="flex items-center gap-5">
                    <Item {...messages[1]} />
                    <Diamond />
                    <Item {...messages[2]} />
                </div>
            </div>

            {/* Mobile: rotating single message */}
            <div
                className="relative h-9 overflow-hidden md:hidden"
                aria-live="polite"
            >
                {messages.map((m, i) => (
                    <div
                        key={i}
                        aria-hidden={i !== index}
                        className={`absolute inset-0 flex items-center justify-center px-4 transition-all duration-500 motion-reduce:transition-none ${i === index
                            ? "translate-y-0 opacity-100"
                            : "translate-y-2 opacity-0"
                            }`}
                    >
                        <Item {...m} />
                    </div>
                ))}
            </div>

            <div
                aria-hidden="true"
                className="h-px w-full bg-linear-to-r from-transparent via-velora-gold/50 to-transparent"
            />
        </div>
    );
}

export default AnnounceMent;