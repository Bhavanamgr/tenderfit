import { BrowserRouter, Link, NavLink, Route, Routes } from "react-router";

import ProtectedRoute from "./components/ProtectedRoute.jsx";
import SessionWarning from "./components/SessionWarning.jsx";
import { AuthProvider, useAuth } from "./context/AuthContext.jsx";
import DashboardPage from "./pages/DashboardPage.jsx";
import HomePage from "./pages/HomePage.jsx";
import LoginPage from "./pages/LoginPage.jsx";
import ProfilePage from "./pages/ProfilePage.jsx";
import RegisterPage from "./pages/RegisterPage.jsx";
import TenderDetailPage from "./pages/TenderDetailPage.jsx";
import TendersPage from "./pages/TendersPage.jsx";

function navStyle({ isActive }) {
  return `rounded-md px-3 py-2 text-sm font-medium ${
    isActive ? "bg-white/15 text-white" : "text-navy-100 hover:bg-white/10 hover:text-white"
  }`;
}

function Logo() {
  return (
    <Link to="/" className="mr-auto flex items-center gap-2.5 text-white">
      <span className="flex h-8 w-8 items-center justify-center rounded-md bg-white text-sm font-bold text-navy-800">
        TF
      </span>
      <span className="text-lg font-semibold tracking-tight">TenderFit</span>
    </Link>
  );
}

function Header() {
  const { user, logout } = useAuth();
  return (
    <header className="bg-navy-800">
      <nav className="mx-auto flex max-w-6xl flex-wrap items-center gap-1 px-4 py-3 sm:px-6">
        <Logo />
        {user ? (
          <>
            <NavLink to="/dashboard" className={navStyle}>Dashboard</NavLink>
            <NavLink to="/tenders" className={navStyle}>Tenders</NavLink>
            <NavLink to="/profile" className={navStyle}>Business profile</NavLink>
            <button
              onClick={logout}
              className="ml-1 rounded-md px-3 py-2 text-sm font-medium text-navy-100 hover:bg-white/10 hover:text-white"
            >
              Log out
            </button>
          </>
        ) : (
          <>
            <NavLink to="/login" className={navStyle}>Log in</NavLink>
            <Link
              to="/register"
              className="ml-1 rounded-md bg-white px-3 py-2 text-sm font-semibold text-navy-800 hover:bg-navy-50"
            >
              Create account
            </Link>
          </>
        )}
      </nav>
    </header>
  );
}

function Footer() {
  return (
    <footer className="border-t border-slate-200 bg-white">
      <div className="mx-auto flex max-w-6xl flex-wrap justify-between gap-2 px-4 py-6 text-sm text-slate-500 sm:px-6">
        <p>TenderFit: tender eligibility checker (portfolio project)</p>
        <p>Always verify results against the original tender document.</p>
      </div>
    </footer>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <div className="flex min-h-screen flex-col">
          <Header />
          <SessionWarning />
          <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-6 sm:py-10">
            <Routes>
              <Route path="/" element={<HomePage />} />
              <Route path="/register" element={<RegisterPage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route element={<ProtectedRoute />}>
                <Route path="/dashboard" element={<DashboardPage />} />
                <Route path="/profile" element={<ProfilePage />} />
                <Route path="/tenders" element={<TendersPage />} />
                <Route path="/tenders/:tenderId" element={<TenderDetailPage />} />
              </Route>
              <Route path="*" element={<p className="text-slate-700">Page not found.</p>} />
            </Routes>
          </main>
          <Footer />
        </div>
      </BrowserRouter>
    </AuthProvider>
  );
}
