import React from 'react';
import { useAuthStore } from './store/authStore';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';

export default function App() {
  const sessionToken = useAuthStore((state) => state.sessionToken);

  // Si hay un token válido, mostramos el ERP, si no, el Login
  return sessionToken ? <Dashboard /> : <Login />;
}