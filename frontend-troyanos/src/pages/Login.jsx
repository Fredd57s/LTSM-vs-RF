import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api/axiosConfig';

export default function Login() {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [cargando, setCargando] = useState(false);

    // Herramienta de React Router para cambiar de página
    const navigate = useNavigate();

    const manejarLogin = async (e) => {
        e.preventDefault();
        setError('');
        setCargando(true);

        try {
            // Hacemos la petición POST a tu Spring Boot
            const respuesta = await api.post('/auth/login', {
                email: email,
                password: password
            });

            // Si es exitoso, guardamos el token en la memoria del navegador
            localStorage.setItem('jwt_token', respuesta.data.token);

            // Y redirigimos a la experta al dashboard
            navigate('/dashboard');

        } catch (err) {
            // Si el backend responde con error (ej. 401 Unauthorized)
            setError('Credenciales inválidas. Acceso denegado.');
        } finally {
            setCargando(false);
        }
    };

    return (
        <div style={styles.container}>
            <div style={styles.card}>
                <h2 style={styles.title}>Defensa Proactiva</h2>
                <p style={styles.subtitle}>Panel de Supervisión Experta</p>

                <form onSubmit={manejarLogin} style={styles.form}>
                    <div style={styles.inputGroup}>
                        <label style={styles.label}>Correo Corporativo</label>
                        <input
                            type="email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            style={styles.input}
                            placeholder="experta@red.com"
                            required
                        />
                    </div>

                    <div style={styles.inputGroup}>
                        <label style={styles.label}>Contraseña</label>
                        <input
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            style={styles.input}
                            placeholder="••••••••"
                            required
                        />
                    </div>

                    {error && <div style={styles.error}>{error}</div>}

                    <button type="submit" style={styles.button} disabled={cargando}>
                        {cargando ? 'Autenticando...' : 'Ingresar al Sistema'}
                    </button>
                </form>
            </div>
        </div>
    );
}

const styles = {
    container: {
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        backgroundColor: '#0f172a', // Azul muy oscuro
        fontFamily: 'system-ui, sans-serif'
    },
    card: {
        backgroundColor: '#1e293b',
        padding: '2.5rem',
        borderRadius: '12px',
        boxShadow: '0 10px 25px rgba(0,0,0,0.5)',
        width: '100%',
        maxWidth: '400px',
        color: 'white'
    },
    title: {
        margin: '0 0 5px 0',
        fontSize: '1.5rem',
        textAlign: 'center',
        color: '#38bdf8' // Azul claro
    },
    subtitle: {
        margin: '0 0 25px 0',
        fontSize: '0.9rem',
        textAlign: 'center',
        color: '#94a3b8'
    },
    form: { display: 'flex', flexDirection: 'column', gap: '15px' },
    inputGroup: { display: 'flex', flexDirection: 'column', gap: '5px' },
    label: { fontSize: '0.85rem', color: '#cbd5e1' },
    input: {
        padding: '10px',
        borderRadius: '6px',
        border: '1px solid #334155',
        backgroundColor: '#0f172a',
        color: 'white',
        outline: 'none'
    },
    button: {
        padding: '12px',
        borderRadius: '6px',
        border: 'none',
        backgroundColor: '#0ea5e9',
        color: 'white',
        fontWeight: 'bold',
        cursor: 'pointer',
        marginTop: '10px'
    },
    error: {
        backgroundColor: '#7f1d1d',
        color: '#fca5a5',
        padding: '10px',
        borderRadius: '6px',
        fontSize: '0.85rem',
        textAlign: 'center'
    }
};