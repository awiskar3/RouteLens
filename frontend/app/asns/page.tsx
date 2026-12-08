import Link from "next/link";
import { ArrowLeft, Users } from "lucide-react";

import { AsnSearch } from "../../components/asn-search";

export default function AsnExplorerPage() { return <main className="content" style={{minHeight:"100vh"}}><div className="topbar"><div><Link href="/" className="nav-item" style={{padding:0,marginBottom:18}}><ArrowLeft size={15}/> Overview</Link><div className="eyebrow">Routing intelligence</div><h1><Users size={28} style={{verticalAlign:"-4px",marginRight:10}}/>ASN explorer</h1><div className="subtle">Understand what an AS announces and which neighbours RIS observes.</div></div></div><AsnSearch/><div className="grid" style={{marginTop:14}}><div className="card"><div className="card-title">Observed, not definitive</div><p className="subtle" style={{lineHeight:1.7}}>Neighbour counts describe AS-path observations from RIPE RIS, not a complete commercial or physical relationship map.</p></div><div className="card"><div className="card-title">Next investigation step</div><p className="subtle" style={{lineHeight:1.7}}>Open a prefix from an ASN’s announced set to compare origin, visibility, and path evidence.</p></div></div></main>; }
