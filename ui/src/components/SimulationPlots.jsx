import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const SimulationPlots = ({ data }) => {
    // data should be an array of objects like { time: 0, potential: -1000, temperature: 300 }

    if (!data || data.length === 0) {
        return <div className="no-data">No plot data available yet.</div>;
    }

    return (
        <div className="plots-container">
            <div className="plot-card">
                <h4>Potential Energy</h4>
                <div style={{ width: '100%', height: 300 }}>
                    <ResponsiveContainer>
                        <LineChart data={data}>
                            <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                            <XAxis dataKey="time" label={{ value: 'Time (ps)', position: 'insideBottom', offset: -5 }} />
                            <YAxis label={{ value: 'Energy (kJ/mol)', angle: -90, position: 'insideLeft' }} />
                            <Tooltip
                                contentStyle={{ backgroundColor: 'var(--surface-2)', borderColor: 'var(--border)' }}
                                itemStyle={{ color: 'var(--text-primary)' }}
                            />
                            <Legend />
                            <Line type="monotone" dataKey="potential" stroke="#8884d8" dot={false} />
                        </LineChart>
                    </ResponsiveContainer>
                </div>
            </div>

            <div className="plot-card">
                <h4>Temperature</h4>
                <div style={{ width: '100%', height: 300 }}>
                    <ResponsiveContainer>
                        <LineChart data={data}>
                            <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                            <XAxis dataKey="time" label={{ value: 'Time (ps)', position: 'insideBottom', offset: -5 }} />
                            <YAxis domain={['auto', 'auto']} label={{ value: 'Temperature (K)', angle: -90, position: 'insideLeft' }} />
                            <Tooltip
                                contentStyle={{ backgroundColor: 'var(--surface-2)', borderColor: 'var(--border)' }}
                                itemStyle={{ color: 'var(--text-primary)' }}
                            />
                            <Legend />
                            <Line type="monotone" dataKey="temperature" stroke="#82ca9d" dot={false} />
                        </LineChart>
                    </ResponsiveContainer>
                </div>
            </div>
        </div>
    );
};

export default SimulationPlots;
