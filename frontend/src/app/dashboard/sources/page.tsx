'use client';

import { useEffect, useState } from 'react';
import { Globe, Plus, Trash2, Edit2, Check, X as XIcon } from 'lucide-react';
import { api } from '@/lib/api';

export default function SourcesPage() {
    const [sources, setSources] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);
    const [showAdd, setShowAdd] = useState(false);
    const [name, setName] = useState('');
    const [url, setUrl] = useState('');
    const [interval, setInterval] = useState(24);

    const load = async () => {
        try { setSources(await api.getSources()); } catch { }
        setLoading(false);
    };
    useEffect(() => { load(); }, []);

    const handleAdd = async () => {
        if (!name || !url) return;
        try {
            await api.createSource({ name, url, poll_interval_hours: interval });
            setShowAdd(false); setName(''); setUrl(''); setInterval(24);
            load();
        } catch (e: any) { alert(e.message); }
    };

    return (
        <div className="animate-fade-in">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 32 }}>
                <div>
                    <h1 style={{ fontSize: 28, fontWeight: 700, marginBottom: 8 }}>Sources</h1>
                    <p style={{ color: 'var(--text-secondary)', fontSize: 15 }}>Configure regulatory URLs to monitor automatically</p>
                </div>
                <button onClick={() => setShowAdd(true)} className="btn-primary"><Plus size={18} /> Add Source</button>
            </div>

            {showAdd && (
                <div className="card" style={{ marginBottom: 24 }}>
                    <h3 style={{ fontSize: 16, fontWeight: 600, marginBottom: 16 }}>Add New Source</h3>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr 120px', gap: 12, alignItems: 'end' }}>
                        <div>
                            <label style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 6, display: 'block' }}>Name</label>
                            <input className="input-field" value={name} onChange={e => setName(e.target.value)} placeholder="e.g., FDA CFR" />
                        </div>
                        <div>
                            <label style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 6, display: 'block' }}>URL</label>
                            <input className="input-field" value={url} onChange={e => setUrl(e.target.value)} placeholder="https://example.com/regulation.pdf" />
                        </div>
                        <div>
                            <label style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 6, display: 'block' }}>Interval (hrs)</label>
                            <input type="number" className="input-field" value={interval} onChange={e => setInterval(Number(e.target.value))} min={1} />
                        </div>
                    </div>
                    <div style={{ display: 'flex', gap: 10, marginTop: 16 }}>
                        <button onClick={handleAdd} className="btn-primary" style={{ padding: '10px 24px' }}><Check size={16} /> Save</button>
                        <button onClick={() => setShowAdd(false)} className="btn-secondary" style={{ padding: '10px 24px' }}><XIcon size={16} /> Cancel</button>
                    </div>
                </div>
            )}

            {loading ? (
                <div style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>Loading...</div>
            ) : sources.length === 0 ? (
                <div className="card" style={{ textAlign: 'center', padding: 60 }}>
                    <Globe size={48} style={{ color: 'var(--text-muted)', marginBottom: 16 }} />
                    <p style={{ fontSize: 16, fontWeight: 500, marginBottom: 8 }}>No sources configured</p>
                    <p style={{ color: 'var(--text-muted)', fontSize: 14 }}>Add regulatory URLs to monitor for automatic change detection</p>
                </div>
            ) : (
                <div style={{ display: 'grid', gap: 16 }}>
                    {sources.map(s => (
                        <div key={s.id} className="card" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                            <div style={{ flex: 1, minWidth: 0 }}>
                                <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 4 }}>
                                    <Globe size={16} color="#10b981" />
                                    <span style={{ fontWeight: 600 }}>{s.name}</span>
                                    <span className="badge" style={{ background: s.is_active ? 'rgba(16,185,129,0.15)' : 'rgba(148,163,184,0.15)', color: s.is_active ? '#10b981' : '#94a3b8' }}>
                                        {s.is_active ? 'Active' : 'Paused'}
                                    </span>
                                </div>
                                <div style={{ fontSize: 13, color: 'var(--text-muted)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{s.url}</div>
                                <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 4 }}>
                                    Polls every {s.poll_interval_hours}h · Last checked: {s.last_checked_at ? new Date(s.last_checked_at).toLocaleString() : 'Never'}
                                </div>
                            </div>
                            <button onClick={async () => { await api.deleteSource(s.id); load(); }} style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-muted)', padding: 8 }}>
                                <Trash2 size={16} />
                            </button>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}
