import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api/axiosConfig';
import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from 'recharts';

export default function Dashboard() {
    const [alertas, setAlertas] = useState([]);
    const navigate = useNavigate();

    const cargarAlertas = async () => {
        try {
            const respuesta = await api.get('/alertas');
            setAlertas(respuesta.data);
        } catch (error) {
            if (error.response?.status === 401 || error.response?.status === 403) {
                cerrarSesion();
            }
        }
    };

    const ejecutarMitigacion = async (idAlerta) => {
        try {
            await api.put(`/alertas/mitigar/${idAlerta}`);
            alert("🛡️ ¡Amenaza Mitigada! El proceso ha sido aniquilado internamente.");
            cargarAlertas(); // Recargamos instantáneamente para ver el color verde
        } catch (error) {
            console.error("Error al mitigar", error);
            alert("Hubo un error al intentar eliminar el proceso.");
        }
    };

    useEffect(() => {
        cargarAlertas();
        const intervalo = setInterval(cargarAlertas, 5000);
        return () => clearInterval(intervalo);
    }, []);

    const cerrarSesion = () => {
        localStorage.removeItem('jwt_token');
        navigate('/');
    };

    const alertasPendientes = alertas.filter(a => a.estado === 'PENDIENTE').length;
    const alertasResueltas = alertas.filter(a => a.estado === 'RESUELTA').length;

    const datosGrafico = [
        { name: 'Amenazas Pendientes', value: alertasPendientes, color: '#ef4444' },
        { name: 'Mitigadas', value: alertasResueltas, color: '#10b981' }
    ];

    return (
        <div style={styles.container}>
            <nav style={styles.navbar}>
                <h2 style={styles.navTitle}>🛡️ Sistema de Control Proactivo</h2>
                <button onClick={cerrarSesion} style={styles.logoutButton}>Cerrar Sesión</button>
            </nav>

            <div style={styles.content}>
                <div style={styles.topSection}>
                    <div style={styles.card}>
                        <h3 style={styles.cardTitle}>Estado de la Red</h3>
                        <div style={{ height: 250, width: '100%' }}>
                            <ResponsiveContainer>
                                <PieChart>
                                    <Pie data={datosGrafico} innerRadius={60} outerRadius={80} paddingAngle={5} dataKey="value">
                                        {datosGrafico.map((entry, index) => (
                                            <Cell key={`cell-${index}`} fill={entry.color} />
                                        ))}
                                    </Pie>
                                    <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: 'none', color: 'white' }} />
                                    <Legend />
                                </PieChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </div>

                <div style={styles.tableCard}>
                    <h3 style={styles.cardTitle}>Registro de Actividad Anómala (HIDS)</h3>
                    <table style={styles.table}>
                        <thead>
                            <tr style={styles.tableHeader}>
                                <th>ID</th>
                                <th>Fecha de Detección</th>
                                <th>Análisis del Proceso</th>
                                <th>Estado</th>
                                <th>Acción Experta</th>
                            </tr>
                        </thead>
                        <tbody>
                            {alertas.length === 0 ? (
                                <tr><td colSpan="5" style={styles.noData}>Sistema base seguro. No hay procesos anómalos detectados.</td></tr>
                            ) : (
                                alertas.map((alerta) => (
                                    <tr key={alerta.id} style={styles.tableRow}>
                                        <td>#{alerta.id}</td>
                                        <td>{new Date(alerta.fechaGeneracion).toLocaleString()}</td>

                                        {/* NUEVA COLUMNA FORENSE */}
                                        <td style={{ color: alerta.estado === 'PENDIENTE' ? '#fca5a5' : '#86efac' }}>
                                            <div style={{ marginBottom: '5px' }}>
                                                <span style={styles.badgePid}>PID: {alerta.logRed?.threadId || 'N/A'}</span>
                                            </div>
                                            <code style={styles.codeBlock}>
                                                &gt; {alerta.logRed?.args || 'Comando oculto'}
                                            </code>
                                        </td>

                                        <td>
                                            <span style={alerta.estado === 'PENDIENTE' ? styles.badgeRed : styles.badgeGreen}>
                                                {alerta.estado}
                                            </span>
                                        </td>
                                        <td>
                                            {alerta.estado === 'PENDIENTE' ? (
                                                <button
                                                    style={styles.mitigateButton}
                                                    onClick={() => ejecutarMitigacion(alerta.id)}>
                                                    Aniquilar (Kill -9)
                                                </button>
                                            ) : (
                                                <span style={styles.resolvedText}>✓ Proceso Eliminado</span>
                                            )}
                                        </td>
                                    </tr>
                                ))
                            )}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
}

const styles = {
    container: { minHeight: '100vh', backgroundColor: '#0f172a', color: '#f8fafc', fontFamily: 'system-ui, sans-serif' },
    navbar: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '15px 30px', backgroundColor: '#1e293b', borderBottom: '1px solid #334155' },
    navTitle: { margin: 0, fontSize: '1.2rem', color: '#38bdf8' },
    logoutButton: { backgroundColor: 'transparent', color: '#cbd5e1', border: '1px solid #cbd5e1', padding: '8px 15px', borderRadius: '5px', cursor: 'pointer' },
    content: { padding: '30px', maxWidth: '1200px', margin: '0 auto' },
    topSection: { display: 'grid', gridTemplateColumns: '1fr', gap: '20px', marginBottom: '20px' },
    card: { backgroundColor: '#1e293b', padding: '20px', borderRadius: '10px', boxShadow: '0 4px 6px -1px rgba(0,0,0,0.3)' },
    tableCard: { backgroundColor: '#1e293b', padding: '20px', borderRadius: '10px', overflowX: 'auto' },
    cardTitle: { marginTop: 0, color: '#e2e8f0', borderBottom: '1px solid #334155', paddingBottom: '10px' },
    table: { width: '100%', borderCollapse: 'collapse', textAlign: 'left' },
    tableHeader: { borderBottom: '2px solid #334155', color: '#94a3b8' },
    tableRow: { borderBottom: '1px solid #334155' },
    badgeRed: { backgroundColor: '#7f1d1d', color: '#fca5a5', padding: '4px 8px', borderRadius: '12px', fontSize: '0.8rem', fontWeight: 'bold' },
    badgeGreen: { backgroundColor: '#14532d', color: '#86efac', padding: '4px 8px', borderRadius: '12px', fontSize: '0.8rem', fontWeight: 'bold' },
    noData: { textAlign: 'center', padding: '20px', color: '#94a3b8' },
    mitigateButton: { backgroundColor: '#ef4444', color: 'white', border: 'none', padding: '8px 14px', borderRadius: '6px', cursor: 'pointer', fontWeight: 'bold', transition: 'background 0.2s', boxShadow: '0 2px 4px rgba(0,0,0,0.2)' },
    resolvedText: { color: '#86efac', fontWeight: 'bold', fontSize: '0.9rem' },
    // NUEVOS ESTILOS FORENSES
    badgePid: { backgroundColor: '#334155', color: '#38bdf8', padding: '3px 8px', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 'bold', border: '1px solid #0284c7' },
    codeBlock: { backgroundColor: '#000000', color: '#a7f3d0', padding: '4px 8px', borderRadius: '4px', fontSize: '0.85rem', display: 'inline-block', marginTop: '6px', border: '1px solid #064e3b' }
};