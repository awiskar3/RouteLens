"use client";

import { useEffect, useRef } from "react";
import cytoscape from "cytoscape";

type GraphData = { nodes: { id: string; label: string }[]; edges: { id: string; source: string; target: string; observations: number }[] };

export function TopologyGraph() {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => { let graph: cytoscape.Core | undefined; const api = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"; fetch(`${api}/api/v1/topology`).then((response) => response.json()).then((data: GraphData) => { if (!ref.current) return; graph = cytoscape({ container: ref.current, elements: { nodes: data.nodes.map((node) => ({ data: node })), edges: data.edges.map((edge) => ({ data: edge })) }, style: [{ selector: "node", style: { "background-color": "#1b5360", "border-width": 2, "border-color": "#6ee7f2", label: "data(label)", color: "#e7eef5", "font-family": "DM Mono", "font-size": 11, "text-valign": "center", "text-halign": "center", width: 72, height: 72 } }, { selector: "edge", style: { width: 2, "line-color": "#3b6570", "target-arrow-color": "#3b6570", "target-arrow-shape": "triangle", "curve-style": "bezier", label: "data(observations)", color: "#8499aa", "font-size": 9 } }], layout: { name: "circle", padding: 35 } }); }).catch(() => undefined); return () => graph?.destroy(); }, []);
  return <div ref={ref} style={{height:420,width:"100%",borderRadius:8,background:"#09131c"}} aria-label="Observed autonomous system topology" />;
}
