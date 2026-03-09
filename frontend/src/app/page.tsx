'use client';

import Link from 'next/link';
import { Shield, Zap, BarChart3, Mail, FileSearch, Clock, ChevronRight, ArrowRight, Menu, X } from 'lucide-react';
import { useState } from 'react';

export default function LandingPage() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <div style={{ minHeight: '100vh' }}>
      {/* ─── Navigation ─── */}
      <nav style={{
        position: 'fixed', top: 0, width: '100%', zIndex: 50,
        background: 'rgba(17, 18, 13, 0.8)', backdropFilter: 'blur(20px)',
        borderBottom: '1px solid var(--border-color)',
      }}>
        <div style={{ maxWidth: 1200, margin: '0 auto', padding: '0 24px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', height: 72 }}>
          <Link href="/" style={{ display: 'flex', alignItems: 'center', gap: 10, textDecoration: 'none' }}>
            <Shield size={28} color="#D8CFBC" />
            <span style={{ fontSize: 22, fontWeight: 700, color: 'var(--text-primary)' }}>Reg<span className="gradient-text">Sentry</span></span>
          </Link>

          <div style={{ display: 'flex', alignItems: 'center', gap: 32 }} className="desktop-nav">
            <Link href="/about" style={{ color: 'var(--text-secondary)', textDecoration: 'none', fontSize: 14, fontWeight: 500, transition: 'color 0.2s' }}>About</Link>
            <Link href="/pricing" style={{ color: 'var(--text-secondary)', textDecoration: 'none', fontSize: 14, fontWeight: 500 }}>Pricing</Link>
            <Link href="/login" style={{ color: 'var(--text-secondary)', textDecoration: 'none', fontSize: 14, fontWeight: 500 }}>Login</Link>
            <Link href="/signup" className="btn-primary" style={{ padding: '10px 24px', fontSize: 14 }}>Start Free Trial</Link>
          </div>
        </div>
      </nav>

      {/* ─── Hero ─── */}
      <section style={{ paddingTop: 160, paddingBottom: 100, textAlign: 'center', position: 'relative', overflow: 'hidden' }}>
        {/* Glow effect */}
        <div style={{ position: 'absolute', top: '50%', left: '50%', transform: 'translate(-50%, -50%)', width: 600, height: 600, background: 'radial-gradient(circle, rgba(216,207,188,0.12) 0%, transparent 70%)', pointerEvents: 'none' }} />

        <div style={{ maxWidth: 800, margin: '0 auto', padding: '0 24px', position: 'relative' }} className="animate-fade-in">
          <div style={{ display: 'inline-flex', alignItems: 'center', gap: 8, padding: '8px 20px', background: 'rgba(216,207,188,0.1)', borderRadius: 30, border: '1px solid rgba(216,207,188,0.2)', marginBottom: 32, fontSize: 13, color: 'var(--accent-blue-light)', fontWeight: 500 }}>
            <Zap size={14} /> Now in Public Beta — 30 Days Free
          </div>

          <h1 style={{ fontSize: 56, fontWeight: 800, lineHeight: 1.1, marginBottom: 24, letterSpacing: '-0.02em' }}>
            Never Miss a{' '}
            <span className="gradient-text">Regulatory Change</span>
            {' '}Again
          </h1>

          <p style={{ fontSize: 20, color: 'var(--text-secondary)', lineHeight: 1.6, marginBottom: 48, maxWidth: 600, margin: '0 auto 48px' }}>
            RegSentry automatically detects, classifies, and alerts you when regulatory documents change.
            Know what&apos;s material vs cosmetic — before it matters.
          </p>

          <div style={{ display: 'flex', gap: 16, justifyContent: 'center', flexWrap: 'wrap' }}>
            <Link href="/signup" className="btn-primary" style={{ padding: '16px 36px', fontSize: 16 }}>
              Start Free Trial <ArrowRight size={18} />
            </Link>
            <Link href="/about" className="btn-secondary" style={{ padding: '16px 36px', fontSize: 16 }}>
              See How It Works
            </Link>
          </div>
        </div>
      </section>

      {/* ─── Feature Grid ─── */}
      <section style={{ padding: '80px 24px', maxWidth: 1200, margin: '0 auto' }}>
        <div style={{ textAlign: 'center', marginBottom: 64 }} className="animate-slide-up">
          <h2 style={{ fontSize: 36, fontWeight: 700, marginBottom: 16 }}>
            Everything You Need for <span className="gradient-text">Compliance Intelligence</span>
          </h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: 18, maxWidth: 600, margin: '0 auto' }}>
            One platform to track, analyze, and act on regulatory changes across your organization.
          </p>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: 24 }}>
          {[
            { icon: <FileSearch size={24} />, title: 'Smart Document Parsing', desc: 'Upload PDF or DOCX files. Our engine extracts and segments every clause, section, and sub-paragraph automatically.', color: '#D8CFBC' },
            { icon: <BarChart3 size={24} />, title: 'Material vs Cosmetic', desc: 'AI-powered classification distinguishes real regulatory impact from formatting tweaks. Focus on what actually matters.', color: '#565449' },
            { icon: <Mail size={24} />, title: 'Instant Email Alerts', desc: 'Get structured, clear notifications when material changes are detected. Summary + direct link to the full report.', color: '#D8CFBC' },
            { icon: <Clock size={24} />, title: 'Automated Monitoring', desc: 'Set up source URLs and we\'ll poll them on schedule. Changes detected automatically — no manual re-uploads needed.', color: '#10b981' },
            { icon: <Shield size={24} />, title: 'Full Audit Trail', desc: 'Every action is logged. Know who uploaded what, when changes were detected, and who reviewed them.', color: '#f59e0b' },
            { icon: <Zap size={24} />, title: 'Clause-Level Diffs', desc: 'See exactly which clause changed, what the old text said, and what it says now. No more reading entire documents.', color: '#ef4444' },
          ].map((feature, i) => (
            <div key={i} className="card" style={{ position: 'relative', overflow: 'hidden' }}>
              <div style={{
                width: 48, height: 48, borderRadius: 12,
                background: `${feature.color}15`, display: 'flex',
                alignItems: 'center', justifyContent: 'center', marginBottom: 20,
                color: feature.color,
              }}>
                {feature.icon}
              </div>
              <h3 style={{ fontSize: 18, fontWeight: 600, marginBottom: 12 }}>{feature.title}</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: 14, lineHeight: 1.7 }}>{feature.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ─── How It Works ─── */}
      <section style={{ padding: '80px 24px', background: 'var(--bg-secondary)' }}>
        <div style={{ maxWidth: 900, margin: '0 auto' }}>
          <h2 style={{ fontSize: 36, fontWeight: 700, textAlign: 'center', marginBottom: 64 }}>
            How <span className="gradient-text">RegSentry</span> Works
          </h2>

          <div style={{ display: 'flex', flexDirection: 'column', gap: 40 }}>
            {[
              { step: '01', title: 'Upload or Connect', desc: 'Upload your regulatory documents (PDF/DOCX) or add source URLs. RegSentry starts tracking immediately.' },
              { step: '02', title: 'Detect Changes', desc: 'When a new version appears — either via re-upload or scheduled polling — our hybrid diff engine compares every clause.' },
              { step: '03', title: 'Classify Impact', desc: 'Each change is classified as Material or Cosmetic with severity scoring. No more guessing what matters.' },
              { step: '04', title: 'Get Alerted', desc: 'Material changes trigger structured email alerts with a clear summary and direct link to the full clause-level report.' },
            ].map((item, i) => (
              <div key={i} style={{ display: 'flex', gap: 32, alignItems: 'flex-start' }}>
                <div style={{
                  minWidth: 64, height: 64, borderRadius: 16,
                  background: 'var(--gradient-primary)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  fontSize: 20, fontWeight: 800, color: 'white', flexShrink: 0,
                }}>
                  {item.step}
                </div>
                <div>
                  <h3 style={{ fontSize: 20, fontWeight: 600, marginBottom: 8 }}>{item.title}</h3>
                  <p style={{ color: 'var(--text-secondary)', fontSize: 16, lineHeight: 1.7 }}>{item.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ─── CTA ─── */}
      <section style={{ padding: '100px 24px', textAlign: 'center' }}>
        <div style={{ maxWidth: 600, margin: '0 auto' }}>
          <h2 style={{ fontSize: 40, fontWeight: 700, marginBottom: 20 }}>
            Ready to <span className="gradient-text">Guard Your Compliance</span>?
          </h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: 18, marginBottom: 40 }}>
            Start your 30-day free trial. No credit card required.
          </p>
          <Link href="/signup" className="btn-primary" style={{ padding: '16px 48px', fontSize: 17 }}>
            Get Started Free <ArrowRight size={20} />
          </Link>
        </div>
      </section>

      {/* ─── Footer ─── */}
      <footer style={{ borderTop: '1px solid var(--border-color)', padding: '40px 24px' }}>
        <div style={{ maxWidth: 1200, margin: '0 auto', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 20 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <Shield size={20} color="#D8CFBC" />
            <span style={{ fontWeight: 600 }}>RegSentry</span>
          </div>
          <div style={{ display: 'flex', gap: 24, fontSize: 14, color: 'var(--text-muted)' }}>
            <Link href="/about" style={{ color: 'inherit', textDecoration: 'none' }}>About</Link>
            <Link href="/pricing" style={{ color: 'inherit', textDecoration: 'none' }}>Pricing</Link>
            <Link href="/login" style={{ color: 'inherit', textDecoration: 'none' }}>Login</Link>
          </div>
          <p style={{ color: 'var(--text-muted)', fontSize: 13 }}>© 2026 RegSentry. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
}
