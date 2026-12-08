"use client";

import Link from "next/link";
import { AlertTriangle, ArrowLeft } from "lucide-react";
import { useEffect, useState } from "react";

type Incident = { id: string; prefix: string; detection_type: string; severity: string; summary: string; evidence: Record<string, unknown>; observed_at: string };

export default function IncidentsPage() { const [incidents, setIncidents] = useState<Incident[]>([]); useEffect(() => { fetch(`${process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}/api/v1/incidents`).then((r) => r.json()).then(setIncidents).catch(() => setIncidents([])); }, []); return <main className="content" style={{minHeight:"100vh"}}><div className="topbar"><div><Link href="/" className="nav-item" style={{padding:0,marginBottom:18}}><ArrowLeft size={15}/> Overview</Link><div className="eyebrow">Evidence queue</div><h1><AlertTriangle size={28} style={{verticalAlign:"-4px",marginRight:10}}/>Incidents</h1><div className="subtle">Potentially suspicious changes that require investigation.</div></div><div className="pill">{incidents.length} open</div></div><div className="card">{incidents.map((incident) => <div className="event" key={incident.id}><span className={`event-type ${incident.severity === "high" ? "withdrawal" : ""}`}>{incident.severity}</span><div><b>{incident.detection_type.replace("_", " ")}</b><br/><span className="mono">{incident.prefix}</span><div className="subtle" style={{marginTop:5}}>{incident.summary}</div></div><span className="pill">demo</span></div>)}<p className="subtle" style={{lineHeight:1.7}}>An unusual BGP event is not automatically a hijack. RouteLens preserves the evidence and uses investigation language until corroboration exists.</p></div></main>; }
