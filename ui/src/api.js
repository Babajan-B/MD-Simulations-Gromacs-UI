import axios from 'axios';

export const API_URL = 'http://localhost:8000/api';

const api = axios.create({
    baseURL: API_URL,
});

export const getSystemInfo = () => api.get('/system/info');
export const startSimulation = (config) => api.post('/simulation/start', config);
export const getSimulationStatus = (id) => api.get(`/simulation/${id}/status`);
export const listSimulations = () => api.get('/simulation/list');

export default api;
