import Link from 'next/link';
import { Shield, Check, ArrowRight } from 'lucide-react';

export default function PricingPage() {
    return (
        <div style={{ minHeight: '100vh' }}>
            {/* Navigation is provided globally by TopNav in RootLayout */}

            <section style={{ paddingTop: 140, paddingBottom: 100, padding: '140px 24px 100px' }}>
                <div style={{ textAlign: 'center', marginBottom: 48 }}>
                    <h1 style={{ fontSize: 44, fontWeight: 800, marginBottom: 12 }}>Simple, Transparent Pricing</h1>
                    <p style={{ fontSize: 18, color: 'var(--text-secondary)', maxWidth: 800, margin: '0 auto' }}>Start free. Upgrade when you&apos;re ready — clear plans, no surprises.</p>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: 24, maxWidth: 960, margin: '0 auto' }}>
                    <div style={{ background: 'var(--bg-card)', border: '1px solid var(--border-color)', borderRadius: 16, padding: 32, display: 'flex', flexDirection: 'column', gap: 16 }}>
                        <div style={{ fontSize: 12, fontWeight: 700, color: 'var(--primary)', textTransform: 'uppercase', letterSpacing: 1 }}>Free Trial</div>
                        <div style={{ fontSize: 40, fontWeight: 800 }}>$0 <span style={{ fontSize: 14, fontWeight: 400, color: 'var(--text-muted)' }}>/month</span></div>
                        <p style={{ color: 'var(--text-secondary)', fontSize: 14 }}>30 days to explore everything.</p>

                        <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: 10 }}>
                            {['Up to 5 documents', 'Manual upload (PDF & DOCX)', 'Change detection & classification', 'Email notifications', 'Dashboard access', 'Audit log'].map((item, i) => (
                                <li key={i} style={{ display: 'flex', gap: 12, alignItems: 'center', color: 'var(--text-secondary)' }}>
                                    <Check size={16} color={'var(--accent-green)'} />
                                    <span>{item}</span>
                                </li>
                            ))}
                        </ul>

                        <div style={{ marginTop: 'auto' }}>
                            <Link href="/signup" className="btn-secondary" style={{ display: 'inline-block', padding: '12px 20px', borderRadius: 10, fontWeight: 700 }}>Start Free Trial</Link>
                        </div>
                    </div>

                    <div style={{ background: 'var(--bg-card)', borderRadius: 18, padding: 36, position: 'relative', border: '2px solid var(--primary)', boxShadow: 'var(--shadow-glow)', display: 'flex', flexDirection: 'column', gap: 16 }}>
                        <div style={{ position: 'absolute', top: -14, left: '50%', transform: 'translateX(-50%)', background: 'var(--gradient-primary)', padding: '6px 18px', borderRadius: 18, fontSize: 12, fontWeight: 700, textTransform: 'uppercase', letterSpacing: 1, color: 'white' }}>
                            Most Popular
                        </div>

                        <div style={{ fontSize: 12, fontWeight: 700, color: 'var(--primary)', textTransform: 'uppercase', letterSpacing: 1 }}>Pro</div>
                        <div style={{ fontSize: 40, fontWeight: 800 }}>$49 <span style={{ fontSize: 14, fontWeight: 400, color: 'var(--text-muted)' }}>/month</span></div>
                        <p style={{ color: 'var(--text-secondary)', fontSize: 14 }}>For growing compliance teams — includes automated monitoring and priority support.</p>

                        <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: 10 }}>
                            {['Unlimited documents', 'Automated source monitoring', 'Scheduled polling', 'Priority email support', 'Team management', 'Advanced classification', 'API access', 'Custom email templates'].map((item, i) => (
                                <li key={i} style={{ display: 'flex', gap: 12, alignItems: 'center', color: 'var(--text-secondary)' }}>
                                    <Check size={16} color={'var(--accent-green)'} />
                                    <span>{item}</span>
                                </li>
                            ))}
                        </ul>

                        <div style={{ marginTop: 'auto' }}>
                            <Link href="/signup" className="btn-primary" style={{ display: 'inline-block', padding: '12px 20px', borderRadius: 10, fontWeight: 700 }}>Get Started <ArrowRight size={14} style={{ marginLeft: 8 }} /></Link>
                        </div>
                    </div>
                </div>
            </section>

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
