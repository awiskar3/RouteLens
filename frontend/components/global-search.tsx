"use client";

import { FormEvent, useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { Search } from "lucide-react";

export function GlobalSearch() {
  const router = useRouter();
  const input = useRef<HTMLInputElement>(null);
  const [query, setQuery] = useState("");
  useEffect(() => { const onKey = (event: KeyboardEvent) => { if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") { event.preventDefault(); input.current?.focus(); } }; window.addEventListener("keydown", onKey); return () => window.removeEventListener("keydown", onKey); }, []);
  function submit(event: FormEvent) { event.preventDefault(); if (query.trim()) router.push(`/prefixes?query=${encodeURIComponent(query.trim())}`); }
  return <form className="search" onSubmit={submit}><Search size={15}/><input ref={input} value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search prefix or ASN" aria-label="Global search"/><span className="mono">⌘K</span></form>;
}
