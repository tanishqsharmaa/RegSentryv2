import Link from 'next/link';
import { Shield, Target, Layers, Globe, Lock, ArrowRight, CheckCircle } from 'lucide-react';

export default function AboutPage() {
    return (
        <div style={{ minHeight: '100vh' }}>
            {/* Nav */}
            <nav style={{ position: 'fixed', top: 0, width: '100%', zIndex: 50, background: 'rgba(17,18,13,0.8)', backdropFilter: 'blur(20px)', borderBottom: '1px solid var(--border-color)' }}>
                <div style={{ maxWidth: 1200, margin: '0 auto', padding: '0 24px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', height: 72 }}>
                    <Link href="/" style={{ display: 'flex', alignItems: 'center', gap: 10, textDecoration: 'none' }}>
                        <Shield size={28} color="#D8CFBC" />
                        <span style={{ fontSize: 22, fontWeight: 700, color: 'var(--text-primary)' }}>Reg<span style={{ background: 'linear-gradient(135deg, #565449, #11120D)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>Sentry</span></span>
                    </Link>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 32 }}>
                        <Link href="/pricing" style={{ color: 'var(--text-secondary)', textDecoration: 'none', fontSize: 14, fontWeight: 500 }}>Pricing</Link>
                        <Link href="/login" style={{ color: 'var(--text-secondary)', textDecoration: 'none', fontSize: 14, fontWeight: 500 }}>Login</Link>
                        <Link href="/signup" style={{ background: 'linear-gradient(135deg, #565449, #11120D)', color: 'white', padding: '10px 24px', borderRadius: 10, textDecoration: 'none', fontWeight: 600, fontSize: 14 }}>Start Free Trial</Link>
                    </div>
                </div>
            </nav>

            {/* Hero */}
            <section style={{ paddingTop: 140, paddingBottom: 80, textAlign: 'center', padding: '140px 24px 80px' }}>
                <h1 style={{ fontSize: 48, fontWeight: 800, marginBottom: 20 }}>
                    About <span style={{ background: 'linear-gradient(135deg, #565449, #11120D)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>RegSentry</span>
                </h1>
                <p style={{ fontSize: 20, color: 'var(--text-secondary)', maxWidth: 700, margin: '0 auto', lineHeight: 1.7 }}>
                    We built RegSentry because organizations shouldn&apos;t have to manually track regulatory changes.
                    Compliance teams deserve better tools.
                </p>
            </section>

            {/* Problem/Solution */}
            <section style={{ padding: '60px 24px', maxWidth: 1000, margin: '0 auto' }}>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 40 }}>
                    <div style={{ background: 'var(--bg-card)', border: '1px solid var(--border-color)', borderRadius: 16, padding: 40 }}>
                        <h2 style={{ fontSize: 24, fontWeight: 700, marginBottom: 20, color: '#ef4444' }}>The Problem</h2>
                        {['Manual tracking of regulatory updates', 'Reading entire documents to find changes', 'No way to distinguish real impact from editorial tweaks', 'Delayed notifications to stakeholders', 'Poor audit trails for compliance reviews'].map((item, i) => (
                            <div key={i} style={{ display: 'flex', gap: 12, marginBottom: 14, color: 'var(--text-secondary)', fontSize: 15 }}>
                                <span style={{ color: '#ef4444', flexShrink: 0 }}>✕</span> {item}
                            </div>
                        ))}
                    </div>

                    <div style={{ background: 'var(--bg-card)', border: '1px solid rgba(16,185,129,0.2)', borderRadius: 16, padding: 40 }}>
                        <h2 style={{ fontSize: 24, fontWeight: 700, marginBottom: 20, color: '#10b981' }}>Our Solution</h2>
                        {['Automated change detection at the clause level', 'AI-powered material vs cosmetic classification', 'Instant, structured email alerts', 'Full audit trail for every action', 'Scheduled polling of regulatory sources'].map((item, i) => (
                            <div key={i} style={{ display: 'flex', gap: 12, marginBottom: 14, color: 'var(--text-secondary)', fontSize: 15 }}>
                                <CheckCircle size={18} color="#10b981" style={{ flexShrink: 0, marginTop: 2 }} /> {item}
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Values */}
            <section style={{ padding: '80px 24px', background: 'var(--bg-secondary)' }}>
                <div style={{ maxWidth: 1000, margin: '0 auto' }}>
                    <h2 style={{ fontSize: 32, fontWeight: 700, textAlign: 'center', marginBottom: 48 }}>Built for Compliance Teams</h2>
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 24 }}>
                        {[
                            { icon: <Target size={24} />, title: 'Precision', desc: 'Clause-level change detection with hybrid syntactic + semantic analysis.' },
                            { icon: <Lock size={24} />, title: 'Security', desc: 'Multi-tenant isolation. Your data stays yours. Full audit logging.' },
                            { icon: <Globe size={24} />, title: 'Universal', desc: 'Works with any regulatory framework — finance, healthcare, energy, and more.' },
                        ].map((item, i) => (
                            <div key={i} style={{ textAlign: 'center', padding: 32 }}>
                                <div style={{ color: 'var(--accent-blue)', marginBottom: 16, display: 'flex', justifyContent: 'center' }}>{item.icon}</div>
                                <h3 style={{ fontSize: 18, fontWeight: 600, marginBottom: 8 }}>{item.title}</h3>
                                <p style={{ color: 'var(--text-secondary)', fontSize: 14, lineHeight: 1.7 }}>{item.desc}</p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Footer */}
            <footer style={{ borderTop: '1px solid var(--border-color)', padding: '40px 24px' }}>
                <div style={{ maxWidth: 1200, margin: '0 auto', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                        <Shield size={20} color="#D8CFBC" />
                        <span style={{ fontWeight: 600 }}>RegSentry</span>
                    </div>
                    <p style={{ color: 'var(--text-muted)', fontSize: 13 }}>© 2026 RegSentry. All rights reserved.</p>
                </div>
            </footer>
        </div>
    );
}
