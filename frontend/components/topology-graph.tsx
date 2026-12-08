"use client";

import { useEffect, useRef } from "react";
import cytoscape from "cytoscape";

export function TopologyGraph() {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!ref.current) return;
    const graph = cytoscape({ container: ref.current, elements: { nodes: [{ data: { id: "6453", label: "AS6453\nTATA" } }, { data: { id: "174", label: "AS174\nCogent" } }, { data: { id: "13335", label: "AS13335\nCloudflare" } }, { data: { id: "15169", label: "AS15169\nGoogle" } }], edges: [{ data: { id: "174-6453", source: "174", target: "6453" } }, { data: { id: "6453-13335", source: "6453", target: "13335" } }, { data: { id: "174-15169", source: "174", target: "15169" } }] }, style: [{ selector: "node", style: { "background-color": "#1b5360", "border-width": 2, "border-color": "#6ee7f2", label: "data(label)", color: "#e7eef5", "font-family": "DM Mono", "font-size": 11, "text-wrap": "wrap", "text-valign": "center", "text-halign": "center", width: 72, height: 72 } }, { selector: "edge", style: { width: 2, "line-color": "#3b6570", "target-arrow-color": "#3b6570", "target-arrow-shape": "triangle", "curve-style": "bezier" } }], layout: { name: "circle", padding: 35 } });
    return () => graph.destroy();
  }, []);
  return <div ref={ref} style={{height:420,width:"100%",borderRadius:8,background:"#09131c"}} aria-label="Observed autonomous system topology" />;
}
