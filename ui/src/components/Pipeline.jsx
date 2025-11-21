import React from 'react';
import './Pipeline.css';

const STAGES = [
    { id: 'minimize', label: 'Minimization', icon: '📉' },
    { id: 'nvt', label: 'NVT Equilibration', icon: '🌡️' },
    { id: 'npt', label: 'NPT Equilibration', icon: '⚖️' },
    { id: 'production', label: 'Production MD', icon: '🏃' }
];

const Pipeline = ({ currentStage, onStageSelect, completedStages = [] }) => {
    return (
        <div className="pipeline-container">
            <div className="pipeline-track">
                {STAGES.map((stage, index) => {
                    const isActive = currentStage === stage.id;
                    const isCompleted = completedStages.includes(stage.id);
                    const isPast = index < STAGES.findIndex(s => s.id === currentStage);

                    let className = 'pipeline-node';
                    if (isActive) className += ' active';
                    if (isCompleted || isPast) className += ' completed';

                    return (
                        <div key={stage.id} className="pipeline-step">
                            <div
                                className={className}
                                onClick={() => onStageSelect(stage.id)}
                                role="button"
                                tabIndex={0}
                            >
                                <span className="node-icon">{stage.icon}</span>
                            </div>
                            <span className={`node-label ${isActive ? 'active' : ''}`}>{stage.label}</span>
                            {index < STAGES.length - 1 && (
                                <div className={`pipeline-connector ${isCompleted || isPast ? 'completed' : ''}`} />
                            )}
                        </div>
                    );
                })}
            </div>
        </div>
    );
};

export default Pipeline;
