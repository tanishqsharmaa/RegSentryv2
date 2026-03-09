'use client';

import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';
import {
    Shield, LayoutDashboard, FileText, Globe, Mail, GitCompare,
    ScrollText, Settings, LogOut, AlertTriangle, ChevronRight, Bell
} from 'lucide-react';
import { api } from '@/lib/api';

const navItems = [
    { href: '/dashboard', icon: LayoutDashboard, label: 'Overview' },
    { href: '/dashboard/documents', icon: FileText, label: 'Documents' },
    { href: '/dashboard/sources', icon: Globe, label: 'Sources' },
    { href: '/dashboard/recipients', icon: Mail, label: 'Recipients' },
    { href: '/dashboard/changes', icon: GitCompare, label: 'Changes' },
    { href: '/dashboard/audit', icon: ScrollText, label: 'Audit Log' },
    { href: '/dashboard/settings', icon: Settings, label: 'Settings' },
];

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
    const pathname = usePathname();
    const router = useRouter();
    const [user, setUser] = useState<any>(null);
    const [subscription, setSubscription] = useState<any>(null);

    useEffect(() => {
        const token = localStorage.getItem('regsentry_token');
        if (!token) {
            router.push('/login');
            return;
        }
        const stored = localStorage.getItem('regsentry_user');
        if (stored) setUser(JSON.parse(stored));

        api.getSubscriptionStatus().then(setSubscription).catch(() => { });
    }, [router]);

    if (!user) return (
        <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <div className="animate-pulse-glow" style={{ width: 48, height: 48, borderRadius: 12, background: 'var(--gradient-primary)' }} />
        </div>
    );

    return (
        <div style={{ display: 'flex', minHeight: '100vh' }}>
            {/* ─── Sidebar ─── */}
            <aside style={{
                width: 260, background: 'var(--bg-secondary)', borderRight: '1px solid var(--border-color)',
                display: 'flex', flexDirection: 'column', position: 'fixed', top: 0, left: 0, bottom: 0, zIndex: 40,
            }}>
                {/* Logo */}
                <div style={{ padding: '24px 20px', borderBottom: '1px solid var(--border-color)' }}>
                    <Link href="/dashboard" style={{ display: 'flex', alignItems: 'center', gap: 10, textDecoration: 'none' }}>
                        <Shield size={24} color="#D8CFBC" />
                        <span style={{ fontSize: 18, fontWeight: 700, color: 'var(--text-primary)' }}>Reg<span className="gradient-text">Sentry</span></span>
                    </Link>
                </div>

                {/* Trial Warning */}
                {subscription?.is_trial && (
                    <div style={{ margin: '16px 12px', padding: '12px 14px', background: 'rgba(245,158,11,0.1)', border: '1px solid rgba(245,158,11,0.2)', borderRadius: 10, fontSize: 12 }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 6, color: '#f59e0b', fontWeight: 600, marginBottom: 4 }}>
                            <AlertTriangle size={14} /> Trial
                        </div>
                        <div style={{ color: 'var(--text-secondary)' }}>
                            {subscription.days_remaining} days remaining
                        </div>
                    </div>
                )}

                {/* Nav Links */}
                <nav style={{ flex: 1, padding: '16px 12px', display: 'flex', flexDirection: 'column', gap: 4 }}>
                    {navItems.map(item => {
                        const isActive = pathname === item.href || (item.href !== '/dashboard' && pathname.startsWith(item.href));
                        return (
                            <Link key={item.href} href={item.href} className={`sidebar-link ${isActive ? 'active' : ''}`}>
                                <item.icon size={18} />
                                {item.label}
                            </Link>
                        );
                    })}
                </nav>

                {/* User Section */}
                <div style={{ padding: '16px 12px', borderTop: '1px solid var(--border-color)' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '8px 12px' }}>
                        <div style={{ width: 36, height: 36, borderRadius: 10, background: 'var(--gradient-primary)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: 14 }}>
                            {user.full_name?.[0] || user.email[0].toUpperCase()}
                        </div>
                        <div style={{ flex: 1, minWidth: 0 }}>
                            <div style={{ fontSize: 13, fontWeight: 600, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{user.full_name || user.email}</div>
                            <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>{user.tenant_name}</div>
                        </div>
                    </div>
                    <button onClick={() => api.logout()} className="sidebar-link" style={{ width: '100%', marginTop: 8, color: 'var(--text-muted)', cursor: 'pointer', background: 'none', border: 'none', font: 'inherit' }}>
                        <LogOut size={16} /> Logout
                    </button>
                </div>
            </aside>

            {/* ─── Main Content ─── */}
            <main style={{ marginLeft: 260, flex: 1, padding: 32, minHeight: '100vh' }}>
                {children}
            </main>
        </div>
    );
}
