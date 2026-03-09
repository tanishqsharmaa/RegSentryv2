'use client';

import { useEffect, useState } from 'react';
import { Settings, Crown, AlertTriangle, User, Clock } from 'lucide-react';
import { api } from '@/lib/api';

export default function SettingsPage() {
    const [user, setUser] = useState<any>(null);
    const [subscription, setSubscription] = useState<any>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const stored = localStorage.getItem('regsentry_user');
        if (stored) setUser(JSON.parse(stored));

        api.getSubscriptionStatus().then(setSubscription).catch(() => { });
        setLoading(false);
    }, []);

    const handleUpgrade = async () => {
        try {
            await api.upgradeSubscription();
            const status = await api.getSubscriptionStatus();
            setSubscription(status);
            alert('Upgraded to Pro! 🎉');
        } catch (e: any) {
            alert(e.message);
        }
    };

    if (loading || !user) return <div style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>Loading...</div>;

    return (
        <div className="animate-fade-in">
            <div style={{ marginBottom: 32 }}>
                <h1 style={{ fontSize: 28, fontWeight: 700, marginBottom: 8 }}>Settings</h1>
                <p style={{ color: 'var(--text-secondary)', fontSize: 15 }}>Manage your account and subscription</p>
            </div>

            {/* Profile */}
            <div className="card" style={{ marginBottom: 24 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 16, marginBottom: 24 }}>
                    <div style={{ width: 56, height: 56, borderRadius: 14, background: 'var(--gradient-primary)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 22, fontWeight: 700 }}>
                        {user.full_name?.[0] || user.email[0].toUpperCase()}
                    </div>
                    <div>
                        <h2 style={{ fontSize: 20, fontWeight: 600 }}>{user.full_name || 'User'}</h2>
                        <p style={{ color: 'var(--text-muted)', fontSize: 14 }}>{user.email}</p>
                    </div>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
                    <div style={{ padding: 16, background: 'var(--bg-secondary)', borderRadius: 10 }}>
                        <div style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 4 }}>Organization</div>
                        <div style={{ fontWeight: 600 }}>{user.tenant_name}</div>
                    </div>
                    <div style={{ padding: 16, background: 'var(--bg-secondary)', borderRadius: 10 }}>
                        <div style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 4 }}>Role</div>
                        <div style={{ fontWeight: 600, textTransform: 'capitalize' }}>{user.role}</div>
                    </div>
                </div>
            </div>

            {/* Subscription */}
            <div className="card">
                <h2 style={{ fontSize: 18, fontWeight: 600, marginBottom: 20, display: 'flex', alignItems: 'center', gap: 8 }}>
                    <Crown size={20} color="#f59e0b" /> Subscription
                </h2>

                {subscription && (
                    <>
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 16, marginBottom: 24 }}>
                            <div style={{ padding: 16, background: 'var(--bg-secondary)', borderRadius: 10 }}>
                                <div style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 4 }}>Plan</div>
                                <div style={{ fontWeight: 600, textTransform: 'capitalize', display: 'flex', alignItems: 'center', gap: 6 }}>
                                    {subscription.plan}
                                    {subscription.plan === 'pro' && <Crown size={14} color="#f59e0b" />}
                                </div>
                            </div>
                            <div style={{ padding: 16, background: 'var(--bg-secondary)', borderRadius: 10 }}>
                                <div style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 4 }}>Status</div>
                                <div>
                                    <span className="badge" style={{
                                        background: subscription.is_active ? 'rgba(16,185,129,0.15)' : 'rgba(239,68,68,0.15)',
                                        color: subscription.is_active ? '#10b981' : '#ef4444',
                                    }}>
                                        {subscription.is_active ? 'Active' : 'Expired'}
                                    </span>
                                </div>
                            </div>
                            {subscription.is_trial && (
                                <div style={{ padding: 16, background: 'var(--bg-secondary)', borderRadius: 10 }}>
                                    <div style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 4 }}>Days Remaining</div>
                                    <div style={{ fontWeight: 600, color: subscription.days_remaining <= 7 ? '#ef4444' : 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: 6 }}>
                                        <Clock size={14} /> {subscription.days_remaining} days
                                    </div>
                                </div>
                            )}
                        </div>

                        {subscription.is_trial && (
                            <div style={{
                                background: 'rgba(245,158,11,0.05)', border: '1px solid rgba(245,158,11,0.2)',
                                borderRadius: 12, padding: 24, display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                            }}>
                                <div>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontWeight: 600, marginBottom: 4 }}>
                                        <AlertTriangle size={18} color="#f59e0b" /> Upgrade to Pro
                                    </div>
                                    <p style={{ fontSize: 14, color: 'var(--text-secondary)' }}>
                                        Unlock unlimited documents, automated source monitoring, and team management.
                                    </p>
                                </div>
                                <button onClick={handleUpgrade} className="btn-primary" style={{ whiteSpace: 'nowrap' }}>
                                    Upgrade — $49/mo
                                </button>
                            </div>
                        )}
                    </>
                )}
            </div>
        </div>
    );
}
