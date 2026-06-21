import React, { useState, useEffect } from 'react';
import { Database, LogOut, LayoutDashboard, RefreshCw } from 'lucide-react';
import { apiService } from '../services/api';
import { useAuthStore } from '../store/authStore';
import GenericTable from '../components/GenericTable';

const Dashboard = () => {
  const user = useAuthStore((state) => state.user);
  const logout = useAuthStore((state) => state.logout);

  const [usersList, setUsersList] = useState([]);
  const [loadingData, setLoadingData] = useState(false);

  const fetchUsersFromDB = async () => {
    setLoadingData(true);
    try {
      const response = await apiService('search', 'base.user', {
        fields: ['id', 'name', 'login', 'active']
      });
      setUsersList(response.data);
    } catch (error) {
      console.error("Error ORM:", error);
      if(error.message.includes('Sesión inválida')) {
        logout();
      }
    } finally {
      setLoadingData(false);
    }
  };

  useEffect(() => {
    fetchUsersFromDB();
  }, []);

  const tableColumns = [
    { name: 'id', label: 'ID' },
    { name: 'name', label: 'Nombre Completo' },
    { name: 'login', label: 'Login' },
    { name: 'active', label: 'Estado del Sistema' }
  ];

  return (
    <div className="min-vh-100 bg-light d-flex flex-column">
      <nav className="navbar navbar-expand-lg navbar-dark bg-primary shadow-sm px-4">
        <div className="container-fluid">
          <a className="navbar-brand d-flex align-items-center fw-bold" href="#">
            <Database size={24} className="me-2" /> IntegraOne
          </a>
          <div className="d-flex align-items-center text-white">
            <span className="me-3 small fw-medium bg-white bg-opacity-25 px-3 py-1 rounded-pill">
              Hola, {user?.name}
            </span>
            <button onClick={logout} className="btn btn-outline-light btn-sm d-flex align-items-center">
              <LogOut size={16} className="me-1" /> Salir
            </button>
          </div>
        </div>
      </nav>

      <main className="container-fluid py-4 px-4 flex-grow-1">
        <div className="d-flex align-items-center mb-4">
          <LayoutDashboard size={28} className="text-secondary me-2" />
          <h2 className="h4 mb-0 text-dark fw-bold">Panel de Control General</h2>
        </div>

        <div className="card shadow-sm border-0">
          <div className="card-header bg-white py-3 d-flex justify-content-between align-items-center border-bottom border-light">
            <h5 className="card-title mb-0 fw-semibold text-dark">Catálogo de Usuarios (base.user)</h5>
            <button onClick={fetchUsersFromDB} className="btn btn-light btn-sm d-flex align-items-center text-secondary border" disabled={loadingData}>
              <RefreshCw size={16} className={`me-2 ${loadingData ? 'spin' : ''}`} /> Refrescar Datos
            </button>
          </div>
          <div className="card-body p-0">
            <GenericTable columns={tableColumns} data={usersList} isLoading={loadingData} />
          </div>
        </div>
      </main>
    </div>
  );
};

export default Dashboard;
