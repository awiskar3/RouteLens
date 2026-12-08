import Link from "next/link";

export default function NotFound() { return <main className="content" style={{minHeight:"100vh"}}><div className="card"><div className="eyebrow">404 · Route not found</div><h1>That routing view does not exist.</h1><p className="subtle">Return to the RouteLens overview to continue exploring.</p><Link className="pill" href="/">Back to overview</Link></div></main>; }
