import Link from "next/link";
import { ArrowLeft, Network } from "lucide-react";

import { TopologyGraph } from "../../components/topology-graph";

export default function TopologyPage() { return <main className="content" style={{minHeight:"100vh"}}><div className="topbar"><div><Link href="/" className="nav-item" style={{padding:0,marginBottom:18}}><ArrowLeft size={15}/> Overview</Link><div className="eyebrow">AS-path observability</div><h1><Network size={28} style={{verticalAlign:"-4px",marginRight:10}}/>Network topology</h1><div className="subtle">Observed adjacency from routing paths, not a physical network map.</div></div><div className="pill"><span className="dot"/> API-derived graph</div></div><div className="card"><div className="card-title">Observed AS relationships <span>Click and drag · scroll to zoom</span></div><TopologyGraph/><p className="subtle" style={{lineHeight:1.7,marginBottom:0}}>Demo mode includes reserved documentation prefixes and private demo ASNs to illustrate graph expansion. Edges represent AS-path adjacency observed in the selected evidence window; they do not establish a physical or commercial relationship.</p></div></main>; }
