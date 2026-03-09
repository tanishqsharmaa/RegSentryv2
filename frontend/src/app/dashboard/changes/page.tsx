'use client';

import { useEffect, useState } from 'react';
import { GitCompare, Filter, Shield } from 'lucide-react';
import { api } from '@/lib/api';

export default function ChangesPage() {
    const [changes, setChanges] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);
    const [filter, setFilter] = useState<string>('');

    useEffect(() => {
        async function load() {
            try {
                const data = await api.getChanges(undefined, filter || undefined);
                setChanges(data);
            } catch { }
            setLoading(false);
        }
        load();
    }, [filter]);

    const severityEmoji: Record<string, string> = { low: '🟢', medium: '🟡', high: '🟠', critical: '🔴' };

    return (
        <div className="animate-fade-in">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 32 }}>
                <div>
                    <h1 style={{ fontSize: 28, fontWeight: 700, marginBottom: 8 }}>Change Timeline</h1>
                    <p style={{ color: 'var(--text-secondary)', fontSize: 15 }}>All detected regulatory changes</p>
                </div>
                <div style={{ display: 'flex', gap: 8 }}>
                    {['', 'material', 'cosmetic'].map(f => (
                        <button key={f} onClick={() => { setFilter(f); setLoading(true); }}
                            style={{
                                padding: '8px 16px', borderRadius: 8, fontSize: 13, fontWeight: 500, cursor: 'pointer',
                                background: filter === f ? 'rgba(216,207,188,0.15)' : 'transparent',
                                color: filter === f ? 'var(--accent-blue)' : 'var(--text-secondary)',
                                border: `1px solid ${filter === f ? 'rgba(216,207,188,0.3)' : 'var(--border-color)'}`,
                            }}>
                            {f === '' ? 'All' : f.charAt(0).toUpperCase() + f.slice(1)}
                        </button>
                    ))}
                </div>
            </div>

            {loading ? (
                <div style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>Loading...</div>
            ) : changes.length === 0 ? (
                <div className="card" style={{ textAlign: 'center', padding: 60 }}>
                    <Shield size={48} style={{ color: 'var(--text-muted)', marginBottom: 16 }} />
                    <p style={{ fontSize: 16, fontWeight: 500, marginBottom: 8 }}>No changes detected</p>
                    <p style={{ color: 'var(--text-muted)', fontSize: 14 }}>Upload document versions to see change analysis</p>
                </div>
            ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                    {changes.map(change => (
                        <a key={change.id} href={`/dashboard/changes/${change.id}`} style={{ textDecoration: 'none', color: 'inherit' }}>
                            <div className="card" style={{ display: 'flex', alignItems: 'center', gap: 20, cursor: 'pointer' }}>
                                <div style={{
                                    width: 48, height: 48, borderRadius: 12, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 24,
                                    background: change.classification === 'material' ? 'rgba(239,68,68,0.1)' : 'rgba(148,163,184,0.1)',
                                }}>
                                    {severityEmoji[change.severity] || '⚪'}
                                </div>
                                <div style={{ flex: 1, minWidth: 0 }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 4 }}>
                                        <span style={{ fontWeight: 600 }}>{change.document_name}</span>
                                        <span className={`badge badge-${change.classification}`}>{change.classification}</span>
                                        <span className={`badge badge-${change.severity}`}>{change.severity}</span>
                                        {!change.reviewed && <span className="badge" style={{ background: 'rgba(216,207,188,0.15)', color: '#D8CFBC' }}>Needs Review</span>}
                                    </div>
                                    <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.5, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                                        {change.summary || `${change.total_clauses_changed} clauses changed`}
                                    </p>
                                    <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 6 }}>
                                        {change.material_changes_count} material · {change.cosmetic_changes_count} cosmetic · {new Date(change.detected_at).toLocaleString()}
                                    </div>
                                </div>
                            </div>
                        </a>
                    ))}
                </div>
            )}
        </div>
    );
}
