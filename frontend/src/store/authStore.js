import { create } from 'zustand';

export const useAuthStore = create((set) => ({
  sessionToken: localStorage.getItem('integraone_session_token') || null,
  user: JSON.parse(localStorage.getItem('integraone_user')) || null,

  login: (token, userData) => {
    localStorage.setItem('integraone_session_token', token);
    localStorage.setItem('integraone_user', JSON.stringify(userData));
    set({ sessionToken: token, user: userData });
  },

  logout: () => {
    localStorage.removeItem('integraone_session_token');
    localStorage.removeItem('integraone_user');
    set({ sessionToken: null, user: null });
  }
}));