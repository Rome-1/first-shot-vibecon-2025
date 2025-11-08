import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Toaster } from './components/ui/sonner';
import HomePage from './pages/HomePage';
import ScanDetailsPage from './pages/ScanDetailsPage';
import './App.css';

const queryClient = new QueryClient();

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <div className="min-h-screen bg-[hsl(var(--bg-soft))] text-[hsl(var(--ink))]">
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/scan/:scanId" element={<ScanDetailsPage />} />
          </Routes>
        </div>
        <Toaster />
      </Router>
    </QueryClientProvider>
  );
}

export default App;
