
import { Routes, Route, Navigate } from "react-router-dom";

import Sidebar from "./components/Sidebar";
import Home from "./pages/Home";
import About from "./pages/About";
import History from "./pages/History";

import "./App.css";

function App() {
  return (
    <div className="app-layout">

      <Sidebar />

      <main className="main-content">

        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/history" element={<History />} />
            <Route path="/about" element={<About />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>

      </main>

    </div>
  );
}

export default App;
