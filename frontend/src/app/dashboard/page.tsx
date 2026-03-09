'use client';

import { useEffect, useState } from 'react';
import { FileText, GitCompare, Globe, AlertTriangle, TrendingUp, Shield } from 'lucide-react';
import { api } from '@/lib/api';

export default function DashboardOverview() {
    const [stats, setStats] = useState({ documents: 0, changes: 0, sources: 0, materialChanges: 0 });
    const [recentChanges, setRecentChanges] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        async function loadData() {
            try {
                const [docs, changes, sources] = await Promise.all([
                    api.getDocuments(),
                    api.getChanges(),
                    api.getSources(),
                ]);
                setStats({
                    documents: docs.length,
                    changes: changes.length,
                    sources: sources.length,
                    materialChanges: changes.filter((c: any) => c.classification === 'material').length,
                });
                setRecentChanges(changes.slice(0, 5));
            } catch (e) {
                console.error('Failed to load dashboard data', e);
            } finally {
                setLoading(false);
            }
        }
        loadData();
    }, []);

    const statCards = [
        { icon: <FileText size={22} />, label: 'Documents', value: stats.documents, color: '#D8CFBC' },
        { icon: <GitCompare size={22} />, label: 'Total Changes', value: stats.changes, color: '#565449' },
        { icon: <AlertTriangle size={22} />, label: 'Material Changes', value: stats.materialChanges, color: '#ef4444' },
        { icon: <Globe size={22} />, label: 'Active Sources', value: stats.sources, color: '#10b981' },
    ];

    if (loading) return (
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '60vh' }}>
            <div className="animate-pulse-glow" style={{ width: 48, height: 48, borderRadius: 12, background: 'var(--gradient-primary)' }} />
        </div>
    );

    return (
        <div className="animate-fade-in">
            <div style={{ marginBottom: 32 }}>
                <h1 style={{ fontSize: 28, fontWeight: 700, marginBottom: 8 }}>Dashboard</h1>
                <p style={{ color: 'var(--text-secondary)', fontSize: 15 }}>Your regulatory intelligence overview</p>
            </div>

            {/* Stat Cards */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 20, marginBottom: 40 }}>
                {statCards.map((stat, i) => (
                    <div key={i} className="card" style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                        <div style={{ width: 48, height: 48, borderRadius: 12, background: `${stat.color}15`, display: 'flex', alignItems: 'center', justifyContent: 'center', color: stat.color }}>
                            {stat.icon}
                        </div>
                        <div>
                            <div style={{ fontSize: 28, fontWeight: 700 }}>{stat.value}</div>
                            <div style={{ fontSize: 13, color: 'var(--text-muted)' }}>{stat.label}</div>
                        </div>
                    </div>
                ))}
            </div>

            {/* Recent Changes */}
            <div className="card">
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 20 }}>
                    <h2 style={{ fontSize: 18, fontWeight: 600 }}>Recent Changes</h2>
                    <a href="/dashboard/changes" style={{ color: 'var(--accent-blue)', fontSize: 13, fontWeight: 500, textDecoration: 'none' }}>View all →</a>
                </div>

                {recentChanges.length === 0 ? (
                    <div style={{ textAlign: 'center', padding: '48px 0', color: 'var(--text-muted)' }}>
                        <Shield size={40} style={{ marginBottom: 12, opacity: 0.3 }} />
                        <p style={{ fontSize: 15 }}>No changes detected yet</p>
                        <p style={{ fontSize: 13, marginTop: 4 }}>Upload a document to get started</p>
                    </div>
                ) : (
                    <table className="data-table">
                        <thead>
                            <tr>
                                <th>Document</th>
                                <th>Classification</th>
                                <th>Severity</th>
                                <th>Changes</th>
                                <th>Detected</th>
                            </tr>
                        </thead>
                        <tbody>
                            {recentChanges.map((change) => (
                                <tr key={change.id} style={{ cursor: 'pointer' }} onClick={() => window.location.href = `/dashboard/changes/${change.id}`}>
                                    <td style={{ fontWeight: 500 }}>{change.document_name}</td>
                                    <td><span className={`badge badge-${change.classification}`}>{change.classification}</span></td>
                                    <td><span className={`badge badge-${change.severity}`}>{change.severity}</span></td>
                                    <td>{change.total_clauses_changed}</td>
                                    <td style={{ color: 'var(--text-muted)' }}>{new Date(change.detected_at).toLocaleDateString()}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </div>
        </div>
    );
}
