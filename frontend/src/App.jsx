import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { LanguageProvider } from './context/LanguageContext';
import DisclaimerBanner from './components/DisclaimerBanner';
import Navbar from './components/Navbar';
import Footer from './components/Footer';

import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import ProfileFormPage from './pages/ProfileFormPage';
import DashboardPage from './pages/DashboardPage';
import FamilyWelfarePage from './pages/FamilyWelfarePage';
import SchemeSearchPage from './pages/SchemeSearchPage';
import SchemeDetailsPage from './pages/SchemeDetailsPage';
import ChatbotPage from './pages/ChatbotPage';
import DocumentChecklistPage from './pages/DocumentChecklistPage';
import SavedSchemesPage from './pages/SavedSchemesPage';
import AdminLoginPage from './pages/AdminLoginPage';
import AdminDashboardPage from './pages/AdminDashboardPage';
import AdminSchemesPage from './pages/AdminSchemesPage';
import AdminVerificationPage from './pages/AdminVerificationPage';

function ProtectedRoute({ children, adminOnly = false }) {
  const { user, loading, isAdmin } = useAuth();
  if (loading) {
    return <div className="p-12 text-center text-slate-500 font-semibold">Checking session...</div>;
  }
  if (!user) {
    return <Navigate to={adminOnly ? '/admin/login' : '/login'} replace />;
  }
  if (adminOnly && !isAdmin) {
    return <Navigate to="/dashboard" replace />;
  }
  return children;
}

export default function App() {
  return (
    <LanguageProvider>
      <AuthProvider>
        <BrowserRouter>
          <div className="min-h-screen flex flex-col bg-slate-50">
            <DisclaimerBanner />
            <Navbar />
            <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-6">
              <Routes>
                <Route path="/" element={<LandingPage />} />
                <Route path="/login" element={<LoginPage />} />
                <Route path="/register" element={<RegisterPage />} />
                <Route path="/schemes" element={<SchemeSearchPage />} />
                <Route path="/schemes/:id" element={<SchemeDetailsPage />} />
                <Route path="/chatbot" element={<ChatbotPage />} />

                <Route
                  path="/profile"
                  element={
                    <ProtectedRoute>
                      <ProfileFormPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/dashboard"
                  element={
                    <ProtectedRoute>
                      <DashboardPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/family"
                  element={
                    <ProtectedRoute>
                      <FamilyWelfarePage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/checklist"
                  element={
                    <ProtectedRoute>
                      <DocumentChecklistPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/saved"
                  element={
                    <ProtectedRoute>
                      <SavedSchemesPage />
                    </ProtectedRoute>
                  }
                />

                <Route path="/admin/login" element={<AdminLoginPage />} />
                <Route
                  path="/admin/dashboard"
                  element={
                    <ProtectedRoute adminOnly>
                      <AdminDashboardPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/admin/schemes"
                  element={
                    <ProtectedRoute adminOnly>
                      <AdminSchemesPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/admin/verification"
                  element={
                    <ProtectedRoute adminOnly>
                      <AdminVerificationPage />
                    </ProtectedRoute>
                  }
                />
                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
            </main>
            <Footer />
          </div>
        </BrowserRouter>
      </AuthProvider>
    </LanguageProvider>
  );
}
