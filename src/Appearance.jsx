import { useEffect, useState } from "react";
import { Moon, Sun } from "lucide-react";
import "./appearance.css";

export default function Appearance() {
  const [dark, setDark] = useState(false);
  useEffect(() => {
    setDark(document.documentElement.dataset.mode === "dark");
  }, []);

  const next = dark ? "light" : "dark";
  const label = "Switch to " + next + " mode";
  function toggle() {
    document.documentElement.dataset.mode = next;
    setDark(!dark);
    try {
      localStorage.setItem("gate.mode", next);
    } catch {
      // The switch still works when the browser blocks storage.
    }
  }
  return (
    <button className="modeToggle" aria-label={label} title={label} onClick={toggle}>
      {dark ? <Sun /> : <Moon />}
    </button>
  );
}
