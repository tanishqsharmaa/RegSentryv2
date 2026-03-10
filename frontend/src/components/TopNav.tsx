"use client";

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { Shield, Menu, X } from 'lucide-react';
import { useState } from 'react';

export default function TopNav() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);

  const navLinks = [
    { href: '/about', label: 'About' },
    { href: '/pricing', label: 'Pricing' },
    { href: '/login', label: 'Login' },
  ];

  return (
    <>
      <nav style={{ position: 'fixed', top: 0, width: '100%', zIndex: 50,
        background: 'rgba(17, 18, 13, 0.8)', backdropFilter: 'blur(20px)',
        borderBottom: '1px solid var(--border-color)',
      }}>
        <div style={{ maxWidth: 1200, margin: '0 auto', padding: '0 24px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', height: 72 }}>
          <Link href="/" style={{ display: 'flex', alignItems: 'center', gap: 10, textDecoration: 'none' }}>
            <Shield size={28} color="#D8CFBC" />
            <span style={{ fontSize: 22, fontWeight: 700, color: 'var(--text-primary)' }}>Reg<span className="gradient-text">Sentry</span></span>
          </Link>

          <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 32 }} className="desktop-nav">
              {navLinks.map(link => (
                <Link key={link.href} href={link.href}
                  style={{ color: pathname === link.href ? 'var(--text-primary)' : 'var(--text-secondary)', textDecoration: 'none', fontSize: 14, fontWeight: 500 }}>
                  {link.label}
                </Link>
              ))}
              <Link href="/signup" className="btn-primary" style={{ padding: '10px 24px', fontSize: 14 }}>Start Free Trial</Link>
            </div>

            <button aria-label="Toggle menu" className="mobile-toggle" onClick={() => setOpen(prev => !prev)}>
              {open ? <X size={20} /> : <Menu size={20} />}
            </button>
          </div>
        </div>
      </nav>

      {open && (
        <div className="mobile-menu" role="menu" aria-label="Main menu">
          {navLinks.map(link => (
            <Link key={link.href} href={link.href} className={pathname === link.href ? 'active' : ''} onClick={() => setOpen(false)}>
              {link.label}
            </Link>
          ))}
          <Link href="/signup" onClick={() => setOpen(false)} className="btn-primary" style={{ alignSelf: 'flex-start', padding: '10px 20px' }}>Start Free Trial</Link>
        </div>
      )}
    </>
  );
}
