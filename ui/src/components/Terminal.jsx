import { useEffect, useRef } from 'react';

function Terminal({ logs }) {
    const bottomRef = useRef(null);

    useEffect(() => {
        // Auto-scroll to bottom when logs update
        bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [logs]);

    return (
        <div className="terminal">
            {logs && logs.length > 0 ? (
                logs.map((log, index) => (
                    <div key={index} className={`terminal-line ${log.level}`}>
                        <span className="timestamp">
                            {new Date(log.timestamp).toLocaleTimeString()}
                        </span>
                        <span className="message">{log.message}</span>
                    </div>
                ))
            ) : (
                <div className="terminal-line">
                    <span className="timestamp">--:--:--</span>
                    <span className="message">Waiting for logs...</span>
                </div>
            )}
            <div ref={bottomRef} />
        </div>
    );
}

export default Terminal;
