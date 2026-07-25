import axios from 'axios';

// Creamos una instancia centralizada de Axios
const api = axios.create({
    baseURL: 'http://localhost:8080/api',
});

// Interceptor: Antes de que cualquier petición salga de React hacia Spring Boot,
// revisamos si tenemos un Token guardado y se lo pegamos en la cabecera (Header).
api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('jwt_token');
        if (token) {
            config.headers['Authorization'] = `Bearer ${token}`;
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

export default api;