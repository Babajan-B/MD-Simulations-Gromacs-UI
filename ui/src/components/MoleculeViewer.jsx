import React, { useEffect, useRef } from 'react';
import * as NGL from 'ngl';

const MoleculeViewer = ({ pdbUrl, height = "400px" }) => {
    const containerRef = useRef(null);
    const stageRef = useRef(null);

    useEffect(() => {
        if (!containerRef.current || !pdbUrl) return;

        // Initialize NGL Stage
        const stage = new NGL.Stage(containerRef.current, {
            backgroundColor: "white"
        });
        stageRef.current = stage;

        // Load PDB
        stage.loadFile(pdbUrl, { defaultRepresentation: true })
            .then((component) => {
                component.addRepresentation("cartoon", { color: "spectrum" });
                component.autoView();
            })
            .catch(err => console.error("Failed to load molecule:", err));

        // Handle resize
        const handleResize = () => stage.handleResize();
        window.addEventListener('resize', handleResize);

        return () => {
            window.removeEventListener('resize', handleResize);
            // Cleanup logic if needed, NGL doesn't have a strict destroy method but we can clear
            stage.removeAllComponents();
        };
    }, [pdbUrl]);

    return (
        <div
            ref={containerRef}
            style={{
                width: '100%',
                height: height,
                border: '1px solid var(--border)',
                borderRadius: '8px',
                overflow: 'hidden'
            }}
        />
    );
};

export default MoleculeViewer;
