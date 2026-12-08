"use client";

import { FormEvent, useState } from "react";
import { Search } from "lucide-react";

type Result = { asn: number; name?: string | null; country?: string | null; announced_prefixes?: number | null; observed_neighbours?: number | null; source: string };

export function AsnSearch() {
  const [query, setQuery] = useState("AS13335"); const [live, setLive] = useState(false); const [result, setResult] = useState<Result | null>(null); const [message, setMessage] = useState("");
  async function submit(event: FormEvent) { event.preventDefault(); setMessage("Loading…"); setResult(null); try { const api = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"; const response = await fetch(`${api}/api/v1/asns/search?query=${encodeURIComponent(query)}&live=${live}`); if (!response.ok) throw new Error((await response.json()).detail ?? "Search failed"); const data = await response.json(); setResult(data.results[0] ?? null); setMessage(data.results.length ? "" : "No ASN observation found."); } catch (error) { setMessage(error instanceof Error ? error.message : "Search failed"); } }
  return <div className="card"><div className="card-title">Find an autonomous system <span>Use AS13335 or 13335</span></div><form onSubmit={submit} style={{display:"flex",gap:10,flexWrap:"wrap"}}><div className="search" style={{flex:1,minWidth:240}}><Search size={15}/><input value={query} onChange={(event) => setQuery(event.target.value)} aria-label="ASN"/></div><button className="pill" type="submit">Search</button><label className="pill"><input type="checkbox" checked={live} onChange={(event) => setLive(event.target.checked)}/> Live RIPEstat</label></form>{message && <p className="subtle">{message}</p>}{result && <div style={{borderTop:"1px solid #1a2b38",marginTop:16,paddingTop:15}}><div style={{display:"flex",justifyContent:"space-between"}}><span className="mono" style={{fontSize:18}}>AS{result.asn}</span><span className="pill">{result.source}</span></div><h2 style={{fontSize:18,margin:"14px 0 5px"}}>{result.name ?? "Unknown organization"}</h2><div className="subtle">{result.country ?? "Country unavailable"} · {result.announced_prefixes ?? "—"} announced prefixes · {result.observed_neighbours ?? "—"} observed neighbours</div></div>}</div>;
}
