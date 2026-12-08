"use client";

import { FormEvent, useState } from "react";
import { Search, Wifi, WifiOff } from "lucide-react";

type SearchResult = { prefix: string; address_family: number; origin_asns: number[]; visibility: string; first_seen?: string | null; last_seen?: string | null; related_prefixes: string[]; source: "live" | "cached" | "demo"; retrieved_at: string };
type SearchResponse = { normalized_query: string; results: SearchResult[] };

export function PrefixSearch() {
  const [query, setQuery] = useState("103.1.0.0/16");
  const [live, setLive] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [response, setResponse] = useState<SearchResponse | null>(null);
  const [rpki, setRpki] = useState<{status: string; source: string} | null>(null);

  async function submit(event: FormEvent) {
    event.preventDefault(); setLoading(true); setError(null);
    try {
      const api = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      const result = await fetch(`${api}/api/v1/prefixes/search?query=${encodeURIComponent(query)}&live=${live}`);
      if (!result.ok) throw new Error((await result.json()).detail ?? "Search failed");
      const nextResponse: SearchResponse = await result.json();
      setResponse(nextResponse);
      setRpki(null);
      const origin = nextResponse.results[0]?.origin_asns[0];
      if (origin) {
        const rpkiResponse = await fetch(`${api}/api/v1/rpki?prefix=${encodeURIComponent(nextResponse.normalized_query)}&asn=${origin}&live=${live}`);
        if (rpkiResponse.ok) setRpki(await rpkiResponse.json());
      }
    } catch (cause) { setError(cause instanceof Error ? cause.message : "Search failed"); }
    finally { setLoading(false); }
  }

  return <div className="card"><div className="card-title">Explore a prefix <span>Normalize IPv4, IPv6, or host IPs</span></div><form onSubmit={submit} style={{display:"flex",gap:10,flexWrap:"wrap"}}><div className="search" style={{flex:1,minWidth:260}}><Search size={15}/><input value={query} onChange={(event) => setQuery(event.target.value)} aria-label="Prefix or IP"/></div><button className="pill" type="submit" disabled={loading}>{loading ? "Looking up…" : "Search"}</button><label className="pill" style={{cursor:"pointer"}}><input type="checkbox" checked={live} onChange={(event) => setLive(event.target.checked)} style={{accentColor:"#6ee7f2"}}/>{live ? <Wifi size={13}/> : <WifiOff size={13}/>} Live RIPEstat</label></form>{error && <p className="withdrawal" style={{fontSize:12}}>{error}</p>}{response && <div style={{marginTop:18}}>{response.results.length === 0 ? <div className="subtle">No matching observation in the selected source.</div> : response.results.map((item) => <div key={item.prefix} style={{borderTop:"1px solid #1a2b38",paddingTop:14}}><div style={{display:"flex",justifyContent:"space-between",gap:10}}><span className="mono">{item.prefix}</span><span className="pill">{item.source} · {item.visibility}</span></div><div className="subtle" style={{marginTop:10}}>Origin ASNs: <span className="mono">{item.origin_asns.length ? item.origin_asns.map((asn) => `AS${asn}`).join(", ") : "none observed"}</span></div>{rpki && <div className="subtle" style={{marginTop:6}}>RPKI: <span className="mono">{rpki.status}</span> · {rpki.source}</div>}{item.first_seen && <div className="subtle" style={{marginTop:4}}>Last seen: {item.last_seen ?? item.first_seen}</div>}</div>)}</div>}</div>;
}
