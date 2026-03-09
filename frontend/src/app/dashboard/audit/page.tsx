'use client';

import { useEffect, useState } from 'react';
import { ScrollText, Search } from 'lucide-react';
import { api } from '@/lib/api';

export default function AuditPage() {
    const [logs, setLogs] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);
    const [actionFilter, setActionFilter] = useState('');

    useEffect(() => {
        async function load() {
            setLoading(true);
            try {
                const data = await api.getAuditLogs(100, 0, actionFilter || undefined);
                setLogs(data);
            } catch { }
            setLoading(false);
        }
        load();
    }, [actionFilter]);

    const actionColors: Record<string, string> = {
        'document': '#D8CFBC',
        'source': '#10b981',
        'recipient': '#565449',
        'change': '#f59e0b',
    };

    const getActionColor = (action: string) => {
        for (const [key, color] of Object.entries(actionColors)) {
            if (action.includes(key)) return color;
        }
        return '#94a3b8';
    };

    return (
        <div className="animate-fade-in">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 32 }}>
                <div>
                    <h1 style={{ fontSize: 28, fontWeight: 700, marginBottom: 8 }}>Audit Log</h1>
                    <p style={{ color: 'var(--text-secondary)', fontSize: 15 }}>Complete activity trail for compliance</p>
                </div>
                <div style={{ position: 'relative' }}>
                    <Search size={16} style={{ position: 'absolute', left: 12, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
                    <input className="input-field" style={{ paddingLeft: 36, width: 240 }} placeholder="Filter by action..." value={actionFilter} onChange={e => setActionFilter(e.target.value)} />
                </div>
            </div>

            {loading ? (
                <div style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>Loading...</div>
            ) : logs.length === 0 ? (
                <div className="card" style={{ textAlign: 'center', padding: 60 }}>
                    <ScrollText size={48} style={{ color: 'var(--text-muted)', marginBottom: 16 }} />
                    <p style={{ fontSize: 16, fontWeight: 500 }}>No audit events yet</p>
                </div>
            ) : (
                <div className="card" style={{ padding: 0 }}>
                    <table className="data-table">
                        <thead>
                            <tr>
                                <th>Action</th>
                                <th>User</th>
                                <th>Entity</th>
                                <th>Details</th>
                                <th>Timestamp</th>
                            </tr>
                        </thead>
                        <tbody>
                            {logs.map(log => (
                                <tr key={log.id}>
                                    <td>
                                        <span className="badge" style={{ background: `${getActionColor(log.action)}15`, color: getActionColor(log.action) }}>
                                            {log.action}
                                        </span>
                                    </td>
                                    <td style={{ color: 'var(--text-secondary)', fontSize: 13 }}>{log.user_email || 'System'}</td>
                                    <td style={{ fontSize: 13 }}>
                                        {log.entity_type && <span style={{ color: 'var(--text-muted)' }}>{log.entity_type} #{log.entity_id}</span>}
                                    </td>
                                    <td style={{ fontSize: 12, color: 'var(--text-muted)', maxWidth: 300, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                                        {log.details ? JSON.stringify(log.details) : '—'}
                                    </td>
                                    <td style={{ color: 'var(--text-muted)', fontSize: 13 }}>{new Date(log.timestamp).toLocaleString()}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}
        </div>
    );
}
