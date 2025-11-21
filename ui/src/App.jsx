import { useState } from 'react';
import Dashboard from './components/Dashboard';
import NewSimulation from './components/NewSimulation';
import SimulationDetails from './components/SimulationDetails';
import './App.css';

function App() {
  const [view, setView] = useState('dashboard');
  const [selectedSim, setSelectedSim] = useState(null);

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>FastGROMACS</h1>
        <nav>
          <button onClick={() => setView('dashboard')}>Dashboard</button>
          <button onClick={() => setView('new')}>New Simulation</button>
        </nav>
      </header>

      <main className="app-content">
        {view === 'dashboard' && (
          <Dashboard
            onSelectSim={(id) => {
              setSelectedSim(id);
              setView('details');
            }}
            onNewSim={() => setView('new')}
          />
        )}
        {view === 'new' && (
          <NewSimulation onCreated={(id) => {
            setSelectedSim(id);
            setView('details');
          }} />
        )}
        {view === 'details' && (
          <SimulationDetails simId={selectedSim} />
        )}
      </main>
    </div>
  );
}

export default App;
