import { useState } from 'react';
import { startSimulation } from '../api';
import Pipeline from './Pipeline';
import './NewSimulation.css';

const DEFAULT_CONFIG = {
    project_name: "MySimulation",
    forcefield: "amber99sb-ildn",
    water: "tip3p",
    box_type: "cubic",
    box_distance: 1.0,
    ionic_strength: 0.15,
    stages: {
        minimize: { steps: 5000, emtol: 1000 },
        nvt: { steps: 50000, temperature: 300 },
        npt: { steps: 50000, pressure: 1.0 },
        production: { steps: 500000 } // 1ns
    }
};

const NewSimulation = ({ onCreated }) => {
    const [activeStage, setActiveStage] = useState('setup'); // setup, minimize, nvt, npt, production
    const [config, setConfig] = useState(DEFAULT_CONFIG);
    const [pdbFile, setPdbFile] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const handleConfigChange = (section, key, value) => {
        if (section === 'root') {
            setConfig(prev => ({ ...prev, [key]: value }));
        } else {
            setConfig(prev => ({
                ...prev,
                stages: {
                    ...prev.stages,
                    [section]: {
                        ...prev.stages[section],
                        [key]: value
                    }
                }
            }));
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError(null);

        if (!pdbFile) {
            setError("Please upload a PDB file.");
            setLoading(false);
            return;
        }

        try {
            const formData = new FormData();
            formData.append('pdb_file', pdbFile);
            formData.append('config', JSON.stringify(config));

            const response = await startSimulation(formData);
            onCreated(response.data.id);
        } catch (err) {
            setError(err.response?.data?.detail || "Failed to start simulation");
        } finally {
            setLoading(false);
        }
    };

    const renderStageConfig = () => {
        switch (activeStage) {
            case 'setup':
                return (
                    <div className="config-panel fade-in">
                        <h3>System Setup</h3>
                        <div className="form-group">
                            <label>Project Name</label>
                            <input
                                type="text"
                                value={config.project_name}
                                onChange={(e) => handleConfigChange('root', 'project_name', e.target.value)}
                            />
                        </div>
                        <div className="form-group">
                            <label>PDB File</label>
                            <div className="file-upload">
                                <input
                                    type="file"
                                    accept=".pdb"
                                    onChange={(e) => setPdbFile(e.target.files[0])}
                                    id="pdb-input"
                                />
                                <label htmlFor="pdb-input" className="file-label">
                                    {pdbFile ? pdbFile.name : "Choose PDB File..."}
                                </label>
                            </div>
                        </div>
                        <div className="row">
                            <div className="form-group">
                                <label>Forcefield</label>
                                <select
                                    value={config.forcefield}
                                    onChange={(e) => handleConfigChange('root', 'forcefield', e.target.value)}
                                >
                                    <option value="amber99sb-ildn">AMBER99SB-ILDN</option>
                                    <option value="charmm36">CHARMM36</option>
                                    <option value="gromos54a7">GROMOS54a7</option>
                                    <option value="oplsaa">OPLS-AA</option>
                                </select>
                            </div>
                            <div className="form-group">
                                <label>Water Model</label>
                                <select
                                    value={config.water}
                                    onChange={(e) => handleConfigChange('root', 'water', e.target.value)}
                                >
                                    <option value="tip3p">TIP3P</option>
                                    <option value="spc">SPC</option>
                                    <option value="spce">SPC/E</option>
                                </select>
                            </div>
                        </div>
                        <div className="row">
                            <div className="form-group">
                                <label>Box Type</label>
                                <select
                                    value={config.box_type}
                                    onChange={(e) => handleConfigChange('root', 'box_type', e.target.value)}
                                >
                                    <option value="cubic">Cubic</option>
                                    <option value="dodecahedron">Dodecahedron</option>
                                    <option value="octahedron">Octahedron</option>
                                </select>
                            </div>
                            <div className="form-group">
                                <label>Box Distance (nm)</label>
                                <input
                                    type="number"
                                    step="0.1"
                                    value={config.box_distance}
                                    onChange={(e) => handleConfigChange('root', 'box_distance', parseFloat(e.target.value))}
                                />
                            </div>
                        </div>
                    </div>
                );
            case 'minimize':
                return (
                    <div className="config-panel fade-in">
                        <h3>Energy Minimization</h3>
                        <div className="form-group">
                            <label>Max Steps</label>
                            <input
                                type="number"
                                value={config.stages.minimize.steps}
                                onChange={(e) => handleConfigChange('minimize', 'steps', parseInt(e.target.value))}
                            />
                        </div>
                        <div className="form-group">
                            <label>Tolerance (kJ/mol/nm)</label>
                            <input
                                type="number"
                                value={config.stages.minimize.emtol}
                                onChange={(e) => handleConfigChange('minimize', 'emtol', parseFloat(e.target.value))}
                            />
                        </div>
                    </div>
                );
            case 'nvt':
                return (
                    <div className="config-panel fade-in">
                        <h3>NVT Equilibration</h3>
                        <div className="form-group">
                            <label>Steps</label>
                            <input
                                type="number"
                                value={config.stages.nvt.steps}
                                onChange={(e) => handleConfigChange('nvt', 'steps', parseInt(e.target.value))}
                            />
                        </div>
                        <div className="form-group">
                            <label>Temperature (K)</label>
                            <input
                                type="number"
                                value={config.stages.nvt.temperature}
                                onChange={(e) => handleConfigChange('nvt', 'temperature', parseFloat(e.target.value))}
                            />
                        </div>
                    </div>
                );
            case 'npt':
                return (
                    <div className="config-panel fade-in">
                        <h3>NPT Equilibration</h3>
                        <div className="form-group">
                            <label>Steps</label>
                            <input
                                type="number"
                                value={config.stages.npt.steps}
                                onChange={(e) => handleConfigChange('npt', 'steps', parseInt(e.target.value))}
                            />
                        </div>
                        <div className="form-group">
                            <label>Pressure (bar)</label>
                            <input
                                type="number"
                                value={config.stages.npt.pressure}
                                onChange={(e) => handleConfigChange('npt', 'pressure', parseFloat(e.target.value))}
                            />
                        </div>
                    </div>
                );
            case 'production':
                return (
                    <div className="config-panel fade-in">
                        <h3>Production MD</h3>
                        <div className="form-group">
                            <label>Steps</label>
                            <input
                                type="number"
                                value={config.stages.production.steps}
                                onChange={(e) => handleConfigChange('production', 'steps', parseInt(e.target.value))}
                            />
                        </div>
                        <p className="hint">
                            Duration: {(config.stages.production.steps * 0.002 / 1000).toFixed(2)} ns (assuming 2fs step)
                        </p>
                    </div>
                );
            default:
                return null;
        }
    };

    return (
        <div className="new-simulation">
            <header className="section-header">
                <h2>New Simulation</h2>
                <p>Configure your molecular dynamics pipeline.</p>
            </header>

            <div className="pipeline-wrapper">
                <div className="pipeline-tabs">
                    <button
                        className={`tab-btn ${activeStage === 'setup' ? 'active' : ''}`}
                        onClick={() => setActiveStage('setup')}
                    >
                        🛠️ Setup
                    </button>
                    <div className="divider"></div>
                    <Pipeline
                        currentStage={activeStage === 'setup' ? null : activeStage}
                        onStageSelect={setActiveStage}
                    />
                </div>
            </div>

            <form onSubmit={handleSubmit} className="simulation-form">
                {renderStageConfig()}

                {error && <div className="error-banner">{error}</div>}

                <div className="form-actions">
                    <button type="submit" className="primary-btn" disabled={loading}>
                        {loading ? 'Starting...' : 'Start Simulation 🚀'}
                    </button>
                </div>
            </form>
        </div>
    );
};

export default NewSimulation;
