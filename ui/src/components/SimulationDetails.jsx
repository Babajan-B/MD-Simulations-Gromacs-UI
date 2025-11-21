import { useState, useEffect } from 'react';
import { getSimulationStatus, API_URL } from '../api';
import Terminal from './Terminal';
import Pipeline from './Pipeline';
import MoleculeViewer from './MoleculeViewer';
import SimulationPlots from './SimulationPlots';

function SimulationDetails({ simId }) {
    const [status, setStatus] = useState(null);
    const [error, setError] = useState(null);
    const [activeTab, setActiveTab] = useState('terminal'); // terminal, structure, plots

    useEffect(() => {
        if (!simId) return;

        loadStatus();
        const interval = setInterval(loadStatus, 2000);
        return () => clearInterval(interval);
    }, [simId]);

    const loadStatus = async () => {
        try {
            const response = await getSimulationStatus(simId);
            setStatus(response.data);
        } catch (err) {
            console.error("Status load error:", err);
            // Don't set global error immediately to avoid flashing error state on single failure
            // setError("Failed to load status"); 
        }
    };

    if (!simId) return <div className="card">Select a simulation</div>;
    if (error) return <div className="card error">{error}</div>;
    if (!status) return <div className="card">Loading...</div>;

    // Determine completed stages for Pipeline
    // This assumes status.stage tells us the CURRENT stage
    const STAGES_ORDER = ['minimize', 'nvt', 'npt', 'production'];
    const currentStageIndex = STAGES_ORDER.indexOf(status.stage);
    const completedStages = STAGES_ORDER.filter((s, i) => i < currentStageIndex);
    if (status.status === 'completed') completedStages.push('production');

    // Construct full PDB URL
    // API_URL is like 'http://localhost:8000/api'
    // Endpoint is /simulation/{id}/structure
    const pdbUrl = `${API_URL}/simulation/${simId}/structure`;

    return (
        <div className="simulation-details">
            <div className="card">
                <div className="header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                    <h2 style={{ margin: 0 }}>{status.project_name}</h2>
                    <span className={`status-badge ${status.status}`}>{status.status}</span>
                </div>

                <Pipeline
                    currentStage={status.stage}
                    completedStages={completedStages}
                    onStageSelect={() => { }} // Read-only in details view
                />

                <div className="info-grid" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginTop: '1.5rem' }}>
                    <div>
                        <h4 style={{ margin: '0 0 0.5rem 0', color: 'var(--text-secondary)' }}>ID</h4>
                        <p style={{ margin: 0, fontFamily: 'monospace' }}>{status.id}</p>
                    </div>
                    <div>
                        <h4 style={{ margin: '0 0 0.5rem 0', color: 'var(--text-secondary)' }}>Created</h4>
                        <p style={{ margin: 0 }}>{new Date(status.created_at).toLocaleString()}</p>
                    </div>
                </div>
            </div>

            <div className="tabs-container" style={{ marginTop: '1.5rem', marginBottom: '1rem' }}>
                <button
                    className={`tab-btn ${activeTab === 'terminal' ? 'active' : ''}`}
                    onClick={() => setActiveTab('terminal')}
                >
                    🖥️ Terminal
                </button>
                <button
                    className={`tab-btn ${activeTab === 'structure' ? 'active' : ''}`}
                    onClick={() => setActiveTab('structure')}
                >
                    🧬 Structure
                </button>
                <button
                    className={`tab-btn ${activeTab === 'plots' ? 'active' : ''}`}
                    onClick={() => setActiveTab('plots')}
                >
                    📈 Analysis
                </button>
            </div>

            {activeTab === 'terminal' && (
                <div className="card">
                    <h3 style={{ margin: '0 0 1rem 0' }}>Live Terminal</h3>
                    <Terminal logs={status.log} />
                </div>
            )}

            {activeTab === 'structure' && (
                <div className="card">
                    <h3 style={{ margin: '0 0 1rem 0' }}>3D Structure</h3>
                    <MoleculeViewer pdbUrl={pdbUrl} />
                </div>
            )}

            {activeTab === 'plots' && (
                <div className="card">
                    <h3 style={{ margin: '0 0 1rem 0' }}>Real-time Analysis</h3>
                    {/* TODO: Pass actual plot data from backend */}
                    <SimulationPlots data={status.plot_data} />
                </div>
            )}
        </div>
    );
}

export default SimulationDetails;
