"use client";

export default function Error({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) { void error; return <main className="content" style={{minHeight:"100vh"}}><div className="card"><div className="eyebrow">RouteLens</div><h1>Routing workspace unavailable</h1><p className="subtle">The page could not load. Check the API connection and try again.</p><button className="pill" onClick={() => reset()}>Try again</button></div></main>; }
