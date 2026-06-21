const API_URL = 'http://127.0.0.1:5000/api/v1/dataset';

export const apiService = async (action, model, payload = {}) => {
  const token = localStorage.getItem('integraone_session_token');

  const headers = {
    'Content-Type': 'application/json',
  };

  if (token) {
    headers['X-Session-Id'] = token;
  }

  try {
    const response = await fetch(`${API_URL}/${action}`, {
      method: 'POST',
      headers: headers,
      body: JSON.stringify({
        model: model,
        payload: payload
      })
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || 'Error desconocido en el servidor');
    }

    return data;
  } catch (error) {
    if (error.message.includes('Failed to fetch')) {
      throw new Error('No se pudo conectar con el servidor Python. ¿Está encendido?');
    }
    throw error;
  }
};