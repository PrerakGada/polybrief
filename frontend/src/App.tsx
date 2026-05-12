import { Link, NavLink, Outlet } from "react-router-dom";
import ThemeToggle from "@/components/ThemeToggle";

export default function App() {
  return (
    <div className="min-h-screen bg-background text-foreground">
      <header className="border-b border-border">
        <div className="mx-auto max-w-6xl px-4 h-14 flex items-center justify-between">
          <Link to="/" className="font-semibold text-lg tracking-tight">PolyBrief</Link>
          <nav className="flex items-center gap-1">
            <NavLink to="/" end className={({isActive}) => `px-3 py-1.5 rounded-md text-sm ${isActive ? "bg-muted" : "hover:bg-muted"}`}>Upload</NavLink>
            <NavLink to="/history" className={({isActive}) => `px-3 py-1.5 rounded-md text-sm ${isActive ? "bg-muted" : "hover:bg-muted"}`}>History</NavLink>
            <NavLink to="/evaluation" className={({isActive}) => `px-3 py-1.5 rounded-md text-sm ${isActive ? "bg-muted" : "hover:bg-muted"}`}>Evaluation</NavLink>
            <ThemeToggle />
          </nav>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-8">
        <Outlet />
      </main>
    </div>
  );
}
