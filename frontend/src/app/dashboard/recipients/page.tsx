'use client';

import { useEffect, useState } from 'react';
import { Mail, Plus, Trash2, Check, X as XIcon, UserPlus } from 'lucide-react';
import { api } from '@/lib/api';

export default function RecipientsPage() {
    const [recipients, setRecipients] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);
    const [showAdd, setShowAdd] = useState(false);
    const [email, setEmail] = useState('');
    const [name, setName] = useState('');

    const load = async () => {
        try { setRecipients(await api.getRecipients()); } catch { }
        setLoading(false);
    };
    useEffect(() => { load(); }, []);

    const handleAdd = async () => {
        if (!email) return;
        try {
            await api.createRecipient({ email, name: name || undefined });
            setShowAdd(false); setEmail(''); setName('');
            load();
        } catch (e: any) { alert(e.message); }
    };

    return (
        <div className="animate-fade-in">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 32 }}>
                <div>
                    <h1 style={{ fontSize: 28, fontWeight: 700, marginBottom: 8 }}>Recipients</h1>
                    <p style={{ color: 'var(--text-secondary)', fontSize: 15 }}>Manage who gets notified about regulatory changes</p>
                </div>
                <button onClick={() => setShowAdd(true)} className="btn-primary"><UserPlus size={18} /> Add Recipient</button>
            </div>

            {showAdd && (
                <div className="card" style={{ marginBottom: 24 }}>
                    <h3 style={{ fontSize: 16, fontWeight: 600, marginBottom: 16 }}>Add New Recipient</h3>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, alignItems: 'end' }}>
                        <div>
                            <label style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 6, display: 'block' }}>Email</label>
                            <input type="email" className="input-field" value={email} onChange={e => setEmail(e.target.value)} placeholder="compliance@company.com" />
                        </div>
                        <div>
                            <label style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 6, display: 'block' }}>Name (optional)</label>
                            <input className="input-field" value={name} onChange={e => setName(e.target.value)} placeholder="Jane Smith" />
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
            ) : recipients.length === 0 ? (
                <div className="card" style={{ textAlign: 'center', padding: 60 }}>
                    <Mail size={48} style={{ color: 'var(--text-muted)', marginBottom: 16 }} />
                    <p style={{ fontSize: 16, fontWeight: 500, marginBottom: 8 }}>No recipients configured</p>
                    <p style={{ color: 'var(--text-muted)', fontSize: 14 }}>Add email recipients who should be notified about regulatory changes</p>
                </div>
            ) : (
                <div className="card" style={{ padding: 0 }}>
                    <table className="data-table">
                        <thead>
                            <tr>
                                <th>Recipient</th>
                                <th>Email</th>
                                <th>Status</th>
                                <th>Documents</th>
                                <th>Added</th>
                                <th style={{ width: 60 }}></th>
                            </tr>
                        </thead>
                        <tbody>
                            {recipients.map(r => (
                                <tr key={r.id}>
                                    <td style={{ fontWeight: 500 }}>{r.name || '—'}</td>
                                    <td style={{ color: 'var(--accent-blue)' }}>{r.email}</td>
                                    <td>
                                        <span className="badge" style={{ background: r.is_active ? 'rgba(16,185,129,0.15)' : 'rgba(148,163,184,0.15)', color: r.is_active ? '#10b981' : '#94a3b8' }}>
                                            {r.is_active ? 'Active' : 'Inactive'}
                                        </span>
                                    </td>
                                    <td>{r.document_ids?.length || 'All'}</td>
                                    <td style={{ color: 'var(--text-muted)', fontSize: 13 }}>{new Date(r.created_at).toLocaleDateString()}</td>
                                    <td>
                                        <button onClick={async () => { await api.deleteRecipient(r.id); load(); }} style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-muted)', padding: 4 }}>
                                            <Trash2 size={16} />
                                        </button>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}
        </div>
    );
}
