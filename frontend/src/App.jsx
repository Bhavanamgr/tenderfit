import { BrowserRouter, Link, Route, Routes } from "react-router";

import ProtectedRoute from "./components/ProtectedRoute.jsx";
import { AuthProvider, useAuth } from "./context/AuthContext.jsx";
import HomePage from "./pages/HomePage.jsx";
import LoginPage from "./pages/LoginPage.jsx";
import ProfilePage from "./pages/ProfilePage.jsx";
import RegisterPage from "./pages/RegisterPage.jsx";
import TenderDetailPage from "./pages/TenderDetailPage.jsx";
import TendersPage from "./pages/TendersPage.jsx";

function Header() {
  const { user, logout } = useAuth();
  const linkStyle = "text-blue-700 hover:underline";
  return (
    <header className="border-b border-gray-300">
      <nav className="mx-auto flex max-w-4xl items-center gap-4 p-4">
        <Link to="/" className="mr-auto text-xl font-bold">TenderFit</Link>
        {user ? (
          <>
            <Link to="/tenders" className={linkStyle}>Tenders</Link>
            <Link to="/profile" className={linkStyle}>Profile</Link>
            <button onClick={logout} className={linkStyle}>Log out</button>
          </>
        ) : (
          <>
            <Link to="/login" className={linkStyle}>Log in</Link>
            <Link to="/register" className={linkStyle}>Register</Link>
          </>
        )}
      </nav>
    </header>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Header />
        <main className="mx-auto max-w-4xl p-4 pt-8">
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route element={<ProtectedRoute />}>
              <Route path="/profile" element={<ProfilePage />} />
              <Route path="/tenders" element={<TendersPage />} />
              <Route path="/tenders/:tenderId" element={<TenderDetailPage />} />
            </Route>
            <Route path="*" element={<p>Page not found.</p>} />
          </Routes>
        </main>
      </BrowserRouter>
    </AuthProvider>
  );
}
