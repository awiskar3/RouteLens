"use client";

import { Moon, Sun } from "lucide-react";
import { useEffect, useState } from "react";

export function ThemeToggle() { const [light, setLight] = useState(false); useEffect(() => { const saved = window.localStorage.getItem("routelens-theme"); const isLight = saved === "light"; setLight(isLight); document.documentElement.dataset.theme = isLight ? "light" : "dark"; }, []); function toggle() { const next = !light; setLight(next); document.documentElement.dataset.theme = next ? "light" : "dark"; window.localStorage.setItem("routelens-theme", next ? "light" : "dark"); } return <button className="nav-item theme-toggle" onClick={toggle} aria-label={light ? "Use dark theme" : "Use light theme"}>{light ? <Moon size={16}/> : <Sun size={16}/>}</button>; }
