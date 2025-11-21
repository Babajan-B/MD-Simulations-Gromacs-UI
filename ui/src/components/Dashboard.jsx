import { useState, useEffect } from 'react';
import { listSimulations, getSystemInfo } from '../api';

function Dashboard({ onSelectSim, onNewSim }) {
    const [simulations, setSimulations] = useState([]);
    const [systemInfo, setSystemInfo] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        loadData();
        const interval = setInterval(loadData, 5000);

        // Timeout to show error if backend is unreachable
        const timeout = setTimeout(() => {
            if (loading) {
                setError("Backend not reachable. Is the server running?");
                setLoading(false);
            }
        }, 5000);

        return () => {
            clearInterval(interval);
            clearTimeout(timeout);
        };
    }, []);

    const loadData = async () => {
        try {
            const [simsRes, infoRes] = await Promise.all([
                listSimulations(),
                getSystemInfo()
            ]);
            setSimulations(simsRes.data);
            setSystemInfo(infoRes.data);
            setLoading(false);
            setError(null);
        } catch (error) {
            console.error("Failed to load data", error);
            // Don't set error here immediately to allow retries, 
            // but if it persists the timeout or user interaction will show it.
            // Actually, if we fail, we should probably show it if we are still in loading state.
            if (loading) {
                // Keep loading true until timeout hits or success
            }
        }
    };

    if (error) {
        return (
            <div className="dashboard">
                <div className="hero-empty" style={{ borderColor: 'var(--error)' }}>
                    <h2 style={{ color: 'var(--error)' }}>Connection Error</h2>
                    <p>{error}</p>
                    <button className="primary-btn" onClick={() => window.location.reload()}>Retry</button>
                </div>
            </div>
        );
    }

    if (loading && !systemInfo) {
        return (
            <div className="dashboard">
                <div className="hero-empty">
                    <h2>Loading System...</h2>
                </div>
            </div>
        );
    }

    return (
        <div className="dashboard">
            {/* System Status Cards */}
            <div className="status-grid">
                <div className={`status-card ${systemInfo?.gromacs?.available ? 'ok' : 'error'}`}>
                    <h3>GROMACS Engine</h3>
                    <p>{systemInfo?.gromacs?.available ? `Active (${systemInfo.gromacs.version})` : 'Not Found'}</p>
                </div>
                <div className={`status-card ${systemInfo?.gpu?.available ? 'ok' : 'warning'}`}>
                    <h3>GPU Acceleration</h3>
                    <p>{systemInfo?.gpu?.available ? `${systemInfo.gpu.devices.length} Device(s)` : 'CPU Only'}</p>
                </div>
                <div className="status-card ok">
                    <h3>Active Simulations</h3>
                    <p>{simulations.filter(s => s.status === 'running').length}</p>
                </div>
            </div>

            {/* Simulations List or Hero Empty State */}
            <div className="simulations-section">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                    <h2 style={{ marginBottom: 0 }}>Recent Simulations</h2>
                    {simulations.length > 0 && (
                        <button className="primary-btn" onClick={onNewSim} style={{ padding: '0.5rem 1rem', fontSize: '0.9rem' }}>
                            + New Simulation
                        </button>
                    )}
                </div>

                {simulations.length === 0 ? (
                    <div className="hero-empty">
                        <h2>Ready to Simulate</h2>
                        <p>
                            FastGROMACS is ready. Start your first molecular dynamics simulation with our
                            optimized local execution engine.
                        </p>
                        <button className="primary-btn" onClick={onNewSim}>
                            Start New Simulation
                        </button>
                    </div>
                ) : (
                    <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
                        <table>
                            <thead>
                                <tr>
                                    <th>Project</th>
                                    <th>Status</th>
                                    <th>Progress</th>
                                    <th>Created</th>
                                    <th>Action</th>
                                </tr>
                            </thead>
                            <tbody>
                                {simulations.map((sim) => (
                                    <tr key={sim.id}>
                                        <td style={{ fontWeight: 500 }}>{sim.project_name}</td>
                                        <td><span className={`status-badge ${sim.status}`}>{sim.status}</span></td>
                                        <td>
                                            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                                                <div className="progress-container" style={{ width: '100px', height: '4px' }}>
                                                    <div className="progress-fill" style={{ width: `${sim.progress}%` }}></div>
                                                </div>
                                                <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>{Math.round(sim.progress)}%</span>
                                            </div>
                                        </td>
                                        <td style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
                                            {new Date(sim.created_at).toLocaleDateString()} {new Date(sim.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                                        </td>
                                        <td>
                                            <button
                                                onClick={() => onSelectSim(sim.id)}
                                                style={{
                                                    background: 'rgba(255,255,255,0.05)',
                                                    border: '1px solid rgba(255,255,255,0.1)',
                                                    color: 'white'
                                                }}
                                            >
                                                View Details
                                            </button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                )}
            </div>
        </div>
    );
}

export default Dashboard;
