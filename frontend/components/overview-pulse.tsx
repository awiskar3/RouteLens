"use client";

import { useEffect, useState } from "react";

type Metrics = { monitored_prefixes: number; observed_asns: number; announcements_24h: number; potential_anomalies: number; source: string };

export function OverviewPulse() { const [metrics, setMetrics] = useState<Metrics | null>(null); useEffect(() => { fetch(`${process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}/api/v1/overview`).then((r) => r.json()).then((data) => setMetrics(data.metrics)).catch(() => setMetrics(null)); }, []); if (!metrics) return <div className="subtle" style={{marginBottom:14}}>Loading API snapshot…</div>; return <div className="subtle" style={{marginBottom:14}}>API snapshot: {metrics.monitored_prefixes.toLocaleString()} prefixes · {metrics.observed_asns.toLocaleString()} ASNs · {metrics.announcements_24h.toLocaleString()} announcements · source: <span className="mono">{metrics.source}</span></div>; }
