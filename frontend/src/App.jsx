import { BrowserRouter, Link, Route, Routes } from "react-router";

import HomePage from "./pages/HomePage.jsx";
import RegisterPage from "./pages/RegisterPage.jsx";

export default function App() {
  return (
    <BrowserRouter>
      <header className="border-b border-gray-300">
        <nav className="mx-auto flex max-w-4xl items-center justify-between p-4">
          <Link to="/" className="text-xl font-bold">TenderFit</Link>
          <Link to="/register" className="text-blue-700 hover:underline">Register</Link>
        </nav>
      </header>
      <main className="mx-auto max-w-4xl p-4 pt-8">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="*" element={<p>Page not found.</p>} />
        </Routes>
      </main>
    </BrowserRouter>
  );
}
