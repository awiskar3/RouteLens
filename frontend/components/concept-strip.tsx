import { ArrowRight, Cable, Globe2, Route, ShieldCheck } from "lucide-react";

const concepts = [
  { icon: Globe2, title: "Prefix", copy: "An IP network block, like 8.8.8.0/24." },
  { icon: Cable, title: "ASN", copy: "A network operator’s identity on the Internet." },
  { icon: Route, title: "AS path", copy: "The observed sequence a route travels through." },
  { icon: ShieldCheck, title: "RPKI", copy: "A cryptographic check on route origin authorization." },
];

export function ConceptStrip() { return <section className="concept-strip" aria-label="Routing concepts">{concepts.map(({ icon: Icon, title, copy }) => <div className="concept" key={title}><div className="concept-icon"><Icon size={15}/></div><div><div className="concept-title">{title}<ArrowRight size={12}/></div><div className="concept-copy">{copy}</div></div></div>)}</section>; }
