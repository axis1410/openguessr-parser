import { useState, useCallback, useEffect } from "react";
import { BrowserRouter, Routes, Route, Link } from "react-router-dom";
import Parser from "./pages/Parser";
import Health from "./pages/Health";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Parser />} />
        <Route path="/health" element={<Health />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
