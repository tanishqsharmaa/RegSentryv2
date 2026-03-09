import Link from 'next/link';
import { Shield, Check, ArrowRight } from 'lucide-react';

export default function PricingPage() {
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
                        <Link href="/about" style={{ color: 'var(--text-secondary)', textDecoration: 'none', fontSize: 14, fontWeight: 500 }}>About</Link>
                        <Link href="/login" style={{ color: 'var(--text-secondary)', textDecoration: 'none', fontSize: 14, fontWeight: 500 }}>Login</Link>
                    </div>
                </div>
            </nav>

            <section style={{ paddingTop: 140, paddingBottom: 100, padding: '140px 24px 100px' }}>
                <div style={{ textAlign: 'center', marginBottom: 64 }}>
                    <h1 style={{ fontSize: 48, fontWeight: 800, marginBottom: 16 }}>Simple, Transparent Pricing</h1>
                    <p style={{ fontSize: 18, color: 'var(--text-secondary)' }}>Start free. Upgrade when you&apos;re ready.</p>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: 24, maxWidth: 900, margin: '0 auto' }}>
                    {/* Free Trial */}
                    <div style={{ background: 'var(--bg-card)', border: '1px solid var(--border-color)', borderRadius: 20, padding: 40 }}>
                        <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--accent-blue)', textTransform: 'uppercase', letterSpacing: 1, marginBottom: 16 }}>Free Trial</div>
                        <div style={{ fontSize: 48, fontWeight: 800, marginBottom: 8 }}>$0<span style={{ fontSize: 16, fontWeight: 400, color: 'var(--text-muted)' }}>/month</span></div>
                        <p style={{ color: 'var(--text-secondary)', fontSize: 14, marginBottom: 32 }}>30 days to explore everything</p>

                        <div style={{ display: 'flex', flexDirection: 'column', gap: 14, marginBottom: 40 }}>
                            {['Up to 5 documents', 'Manual upload (PDF & DOCX)', 'Change detection & classification', 'Email notifications', 'Dashboard access', 'Audit log'].map((item, i) => (
                                <div key={i} style={{ display: 'flex', gap: 12, fontSize: 14, color: 'var(--text-secondary)' }}>
                                    <Check size={16} color="#10b981" style={{ flexShrink: 0, marginTop: 2 }} /> {item}
                                </div>
                            ))}
                        </div>

                        <Link href="/signup" style={{ display: 'block', textAlign: 'center', padding: '14px 28px', border: '1px solid var(--border-hover)', borderRadius: 10, color: 'var(--text-primary)', textDecoration: 'none', fontWeight: 600, fontSize: 15, transition: 'all 0.3s ease' }}>
                            Start Free Trial
                        </Link>
                    </div>

                    {/* Pro */}
                    <div style={{
                        background: 'var(--bg-card)', borderRadius: 20, padding: 40, position: 'relative',
                        border: '2px solid var(--accent-blue)', boxShadow: '0 0 40px rgba(216,207,188,0.15)',
                    }}>
                        <div style={{ position: 'absolute', top: -14, left: '50%', transform: 'translateX(-50%)', background: 'linear-gradient(135deg, #565449, #11120D)', padding: '6px 20px', borderRadius: 20, fontSize: 12, fontWeight: 700, textTransform: 'uppercase', letterSpacing: 1 }}>
                            Most Popular
                        </div>

                        <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--accent-blue)', textTransform: 'uppercase', letterSpacing: 1, marginBottom: 16 }}>Pro</div>
                        <div style={{ fontSize: 48, fontWeight: 800, marginBottom: 8 }}>$49<span style={{ fontSize: 16, fontWeight: 400, color: 'var(--text-muted)' }}>/month</span></div>
                        <p style={{ color: 'var(--text-secondary)', fontSize: 14, marginBottom: 32 }}>For growing compliance teams</p>

                        <div style={{ display: 'flex', flexDirection: 'column', gap: 14, marginBottom: 40 }}>
                            {['Unlimited documents', 'Automated source monitoring', 'Scheduled polling', 'Priority email support', 'Team management', 'Advanced classification', 'API access', 'Custom email templates'].map((item, i) => (
                                <div key={i} style={{ display: 'flex', gap: 12, fontSize: 14, color: 'var(--text-secondary)' }}>
                                    <Check size={16} color="#10b981" style={{ flexShrink: 0, marginTop: 2 }} /> {item}
                                </div>
                            ))}
                        </div>

                        <Link href="/signup" style={{ display: 'block', textAlign: 'center', padding: '14px 28px', background: 'linear-gradient(135deg, #565449, #11120D)', borderRadius: 10, color: 'white', textDecoration: 'none', fontWeight: 600, fontSize: 15, transition: 'all 0.3s ease' }}>
                            Get Started <span style={{ marginLeft: 4 }}>→</span>
                        </Link>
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
