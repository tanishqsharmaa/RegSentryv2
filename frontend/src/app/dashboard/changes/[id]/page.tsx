'use client';

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import { ArrowLeft, CheckCircle, GitCompare } from 'lucide-react';
import { api } from '@/lib/api';

export default function ChangeDetailPage() {
    const params = useParams();
    const changeId = Number(params.id);
    const [change, setChange] = useState<any>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        async function load() {
            try {
                const data = await api.getChange(changeId);
                setChange(data);
            } catch (e) { console.error(e); }
            setLoading(false);
        }
        load();
    }, [changeId]);

    const handleMarkReviewed = async () => {
        try {
            await api.markReviewed(changeId);
            setChange({ ...change, reviewed: true });
        } catch { }
    };

    if (loading) return <div style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>Loading...</div>;
    if (!change) return <div style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>Change not found</div>;

    const severityEmoji: Record<string, string> = { low: '🟢', medium: '🟡', high: '🟠', critical: '🔴' };

    return (
        <div className="animate-fade-in">
            <a href="/dashboard/changes" style={{ display: 'inline-flex', alignItems: 'center', gap: 6, color: 'var(--text-secondary)', textDecoration: 'none', fontSize: 14, marginBottom: 24 }}>
                <ArrowLeft size={16} /> Back to Changes
            </a>

            {/* Header */}
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 32 }}>
                <div>
                    <h1 style={{ fontSize: 28, fontWeight: 700, marginBottom: 8 }}>{change.document_name}</h1>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                        <span className={`badge badge-${change.classification}`}>{change.classification}</span>
                        <span className={`badge badge-${change.severity}`}>{severityEmoji[change.severity]} {change.severity}</span>
                        <span style={{ fontSize: 13, color: 'var(--text-muted)' }}>{new Date(change.detected_at).toLocaleString()}</span>
                    </div>
                </div>
                {!change.reviewed && (
                    <button onClick={handleMarkReviewed} className="btn-primary">
                        <CheckCircle size={16} /> Mark as Reviewed
                    </button>
                )}
                {change.reviewed && (
                    <span className="badge" style={{ background: 'rgba(16,185,129,0.15)', color: '#10b981', padding: '8px 16px' }}>✓ Reviewed</span>
                )}
            </div>

            {/* Summary */}
            {change.summary && (
                <div className="card" style={{ marginBottom: 24, borderLeft: '4px solid var(--accent-blue)' }}>
                    <h3 style={{ fontSize: 14, fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: 0.5, marginBottom: 12 }}>Summary</h3>
                    <p style={{ fontSize: 15, lineHeight: 1.7, color: 'var(--text-secondary)' }}>{change.summary}</p>
                </div>
            )}

            {/* Stats */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 16, marginBottom: 32 }}>
                <div className="card" style={{ textAlign: 'center' }}>
                    <div style={{ fontSize: 32, fontWeight: 700 }}>{change.total_clauses_changed}</div>
                    <div style={{ fontSize: 13, color: 'var(--text-muted)' }}>Total Changes</div>
                </div>
                <div className="card" style={{ textAlign: 'center' }}>
                    <div style={{ fontSize: 32, fontWeight: 700, color: '#ef4444' }}>{change.material_changes_count}</div>
                    <div style={{ fontSize: 13, color: 'var(--text-muted)' }}>Material</div>
                </div>
                <div className="card" style={{ textAlign: 'center' }}>
                    <div style={{ fontSize: 32, fontWeight: 700, color: '#10b981' }}>{change.cosmetic_changes_count}</div>
                    <div style={{ fontSize: 13, color: 'var(--text-muted)' }}>Cosmetic</div>
                </div>
            </div>

            {/* Clause-level details */}
            <h2 style={{ fontSize: 20, fontWeight: 600, marginBottom: 16 }}>Clause-Level Breakdown</h2>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                {change.details?.map((detail: any) => (
                    <div key={detail.id} className="card">
                        <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 12 }}>
                            <span style={{ fontWeight: 600, color: 'var(--accent-blue)' }}>{detail.clause_ref || 'N/A'}</span>
                            <span className={`badge badge-${detail.classification}`}>{detail.classification}</span>
                            <span className={`badge badge-${detail.severity}`}>{detail.severity}</span>
                            <span className="badge" style={{
                                background: detail.change_type === 'added' ? 'rgba(16,185,129,0.15)' :
                                    detail.change_type === 'removed' ? 'rgba(239,68,68,0.15)' :
                                        detail.change_type === 'moved' ? 'rgba(86,84,73,0.15)' : 'rgba(216,207,188,0.15)',
                                color: detail.change_type === 'added' ? '#10b981' :
                                    detail.change_type === 'removed' ? '#ef4444' :
                                        detail.change_type === 'moved' ? '#565449' : '#D8CFBC',
                            }}>{detail.change_type}</span>
                        </div>

                        {detail.explanation && (
                            <p style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 12, fontStyle: 'italic' }}>{detail.explanation}</p>
                        )}

                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                            {detail.old_text && (
                                <div style={{ background: 'rgba(239,68,68,0.05)', border: '1px solid rgba(239,68,68,0.15)', borderRadius: 8, padding: 12 }}>
                                    <div style={{ fontSize: 11, fontWeight: 600, color: '#ef4444', textTransform: 'uppercase', marginBottom: 8 }}>Old Text</div>
                                    <p style={{ fontSize: 13, lineHeight: 1.6, color: 'var(--text-secondary)' }}>{detail.old_text}</p>
                                </div>
                            )}
                            {detail.new_text && (
                                <div style={{ background: 'rgba(16,185,129,0.05)', border: '1px solid rgba(16,185,129,0.15)', borderRadius: 8, padding: 12 }}>
                                    <div style={{ fontSize: 11, fontWeight: 600, color: '#10b981', textTransform: 'uppercase', marginBottom: 8 }}>New Text</div>
                                    <p style={{ fontSize: 13, lineHeight: 1.6, color: 'var(--text-secondary)' }}>{detail.new_text}</p>
                                </div>
                            )}
                        </div>

                        {detail.similarity_score != null && (
                            <div style={{ marginTop: 8, fontSize: 12, color: 'var(--text-muted)' }}>
                                Similarity: {(detail.similarity_score * 100).toFixed(1)}%
                            </div>
                        )}
                    </div>
                ))}
            </div>
        </div>
    );
}
