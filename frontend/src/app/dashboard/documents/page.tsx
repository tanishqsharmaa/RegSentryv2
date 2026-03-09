'use client';

import { useEffect, useState, useRef } from 'react';
import { Upload, FileText, Archive, Eye, MoreVertical, Plus, Search } from 'lucide-react';
import { api } from '@/lib/api';

export default function DocumentsPage() {
    const [documents, setDocuments] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);
    const [uploading, setUploading] = useState(false);
    const [showUpload, setShowUpload] = useState(false);
    const [uploadName, setUploadName] = useState('');
    const [uploadDesc, setUploadDesc] = useState('');
    const fileRef = useRef<HTMLInputElement>(null);

    const loadDocs = async () => {
        try {
            const data = await api.getDocuments();
            setDocuments(data);
        } catch (e) { console.error(e); }
        setLoading(false);
    };

    useEffect(() => { loadDocs(); }, []);

    const handleUpload = async () => {
        const file = fileRef.current?.files?.[0];
        if (!file) return;
        setUploading(true);
        try {
            await api.uploadDocument(file, uploadName || undefined, uploadDesc || undefined);
            setShowUpload(false);
            setUploadName('');
            setUploadDesc('');
            await loadDocs();
        } catch (e: any) {
            alert(e.message);
        }
        setUploading(false);
    };

    return (
        <div className="animate-fade-in">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 32 }}>
                <div>
                    <h1 style={{ fontSize: 28, fontWeight: 700, marginBottom: 8 }}>Documents</h1>
                    <p style={{ color: 'var(--text-secondary)', fontSize: 15 }}>Manage your regulatory documents</p>
                </div>
                <button onClick={() => setShowUpload(true)} className="btn-primary">
                    <Plus size={18} /> Upload Document
                </button>
            </div>

            {/* Upload Modal */}
            {showUpload && (
                <div style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.6)', backdropFilter: 'blur(8px)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 100 }} onClick={() => setShowUpload(false)}>
                    <div className="card" style={{ width: 480, padding: 32 }} onClick={e => e.stopPropagation()}>
                        <h2 style={{ fontSize: 20, fontWeight: 600, marginBottom: 24 }}>Upload Document</h2>
                        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                            <div>
                                <label style={{ fontSize: 13, fontWeight: 500, color: 'var(--text-secondary)', marginBottom: 8, display: 'block' }}>File (PDF or DOCX)</label>
                                <input type="file" ref={fileRef} accept=".pdf,.docx" className="input-field" style={{ padding: 10 }} />
                            </div>
                            <div>
                                <label style={{ fontSize: 13, fontWeight: 500, color: 'var(--text-secondary)', marginBottom: 8, display: 'block' }}>Document Name (optional)</label>
                                <input type="text" value={uploadName} onChange={e => setUploadName(e.target.value)} className="input-field" placeholder="e.g., Basel III Framework" />
                            </div>
                            <div>
                                <label style={{ fontSize: 13, fontWeight: 500, color: 'var(--text-secondary)', marginBottom: 8, display: 'block' }}>Description (optional)</label>
                                <textarea value={uploadDesc} onChange={e => setUploadDesc(e.target.value)} className="input-field" placeholder="Brief description of the document" rows={3} />
                            </div>
                            <div style={{ display: 'flex', gap: 12, marginTop: 8 }}>
                                <button onClick={() => setShowUpload(false)} className="btn-secondary" style={{ flex: 1, justifyContent: 'center' }}>Cancel</button>
                                <button onClick={handleUpload} className="btn-primary" style={{ flex: 1, justifyContent: 'center', opacity: uploading ? 0.7 : 1 }} disabled={uploading}>
                                    {uploading ? 'Processing...' : 'Upload & Analyze'}
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* Documents List */}
            {loading ? (
                <div style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>Loading...</div>
            ) : documents.length === 0 ? (
                <div className="card" style={{ textAlign: 'center', padding: 60 }}>
                    <Upload size={48} style={{ color: 'var(--text-muted)', marginBottom: 16 }} />
                    <p style={{ fontSize: 16, fontWeight: 500, marginBottom: 8 }}>No documents yet</p>
                    <p style={{ color: 'var(--text-muted)', fontSize: 14, marginBottom: 24 }}>Upload your first regulatory document to start tracking changes</p>
                    <button onClick={() => setShowUpload(true)} className="btn-primary">
                        <Plus size={16} /> Upload Document
                    </button>
                </div>
            ) : (
                <div className="card" style={{ padding: 0 }}>
                    <table className="data-table">
                        <thead>
                            <tr>
                                <th>Name</th>
                                <th>Type</th>
                                <th>Versions</th>
                                <th>Latest</th>
                                <th>Updated</th>
                                <th style={{ width: 80 }}>Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                            {documents.map(doc => (
                                <tr key={doc.id}>
                                    <td>
                                        <a href={`/dashboard/documents/${doc.id}`} style={{ color: 'var(--accent-blue)', textDecoration: 'none', fontWeight: 500 }}>
                                            {doc.name}
                                        </a>
                                        {doc.description && <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 2 }}>{doc.description}</div>}
                                    </td>
                                    <td><span className="badge" style={{ background: 'rgba(216, 207, 188, 0.15)', color: '#D8CFBC' }}>{doc.doc_type.toUpperCase()}</span></td>
                                    <td>{doc.version_count}</td>
                                    <td>v{doc.latest_version || 1}</td>
                                    <td style={{ color: 'var(--text-muted)', fontSize: 13 }}>{new Date(doc.updated_at).toLocaleDateString()}</td>
                                    <td>
                                        <button onClick={async () => { await api.archiveDocument(doc.id); loadDocs(); }} style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-muted)', padding: 4 }} title="Archive">
                                            <Archive size={16} />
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
