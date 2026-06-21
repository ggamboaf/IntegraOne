import React, { useState } from 'react';
import { LogIn, User, Lock, Database, AlertCircle } from 'lucide-react';
import { apiService } from '../services/api';
import { useAuthStore } from '../store/authStore';

const Login = () => {
  const setLoginGlobal = useAuthStore((state) => state.login);

  const [login, setLoginInput] = useState('admin');
  const [password, setPasswordInput] = useState('admin123');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      const result = await apiService('login', 'base.user', {
        login: login,
        password: password
      });
      setLoginGlobal(result.session_token, result.user_data);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="container-fluid vh-100 d-flex align-items-center justify-content-center bg-light">
      <div className="card shadow-lg border-0" style={{ maxWidth: '420px', width: '100%' }}>
        <div className="card-body p-5">
          <div className="text-center mb-4">
            <div className="d-inline-flex align-items-center justify-content-center rounded-circle bg-primary text-white shadow mb-3" style={{ width: '64px', height: '64px' }}>
              <Database size={32} />
            </div>
            <h2 className="fw-bold text-dark mb-0">IntegraOne</h2>
            <p className="text-muted small">Enterprise Resource Planning</p>
          </div>

          {error && (
            <div className="alert alert-danger d-flex align-items-center p-3 mb-4" role="alert">
              <AlertCircle size={20} className="me-2 flex-shrink-0" />
              <div className="small fw-medium">{error}</div>
            </div>
          )}

          <form onSubmit={handleSubmit}>
            <div className="mb-3">
              <label className="form-label fw-semibold small text-secondary">Usuario / Correo</label>
              <div className="input-group input-group-lg">
                <span className="input-group-text bg-white text-muted border-end-0">
                  <User size={20} />
                </span>
                <input
                  type="text"
                  className="form-control border-start-0 ps-0 focus-ring-none"
                  value={login}
                  onChange={(e) => setLoginInput(e.target.value)}
                  placeholder="admin"
                  required
                />
              </div>
            </div>

            <div className="mb-4">
              <label className="form-label fw-semibold small text-secondary">Contraseña</label>
              <div className="input-group input-group-lg">
                <span className="input-group-text bg-white text-muted border-end-0">
                  <Lock size={20} />
                </span>
                <input
                  type="password"
                  className="form-control border-start-0 ps-0"
                  value={password}
                  onChange={(e) => setPasswordInput(e.target.value)}
                  placeholder="••••••••"
                  required
                />
              </div>
            </div>

            <button type="submit" className="btn btn-primary btn-lg w-100 fw-bold d-flex align-items-center justify-content-center shadow-sm" disabled={isLoading}>
              {isLoading ? (
                <><span className="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Conectando...</>
              ) : (
                <><LogIn size={20} className="me-2" />Iniciar Sesión</>
              )}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

export default Login;
