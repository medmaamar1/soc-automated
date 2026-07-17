'use client';

import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { DataError } from '../shared/DataError';
import { DataTable, Column } from '../shared/DataTable';
import { Modal, ConfirmModal } from '../shared/Modal';
import type { User, UserCreatePayload, UserStats } from '../../services/users';

const ROLE_COLORS: Record<string, string> = {
  admin: '#ef4444',
  analyst: '#2563eb',
  readonly: '#10b981',
  guest: '#64748b',
};

const STATUS_COLORS: Record<string, { bg: string; color: string }> = {
  active: { bg: '#10b98120', color: '#10b981' },
  inactive: { bg: '#f59e0b20', color: '#f59e0b' },
  locked: { bg: '#ef444420', color: '#ef4444' },
};

export default function UserManagement() {
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [stats, setStats] = useState<UserStats | null>(null);
  const [showModal, setShowModal] = useState(false);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [editingUser, setEditingUser] = useState<User | null>(null);
  const [deletingUser, setDeletingUser] = useState<User | null>(null);
  const [formData, setFormData] = useState<UserCreatePayload>({
    username: '',
    email: '',
    password: '',
    role: 'analyst',
  });

  useEffect(() => {
    fetchUsers();
    fetchStats();
  }, []);

  const fetchUsers = async () => {
    setError(null);
    setLoading(true);
    console.log("[USER MGMT] Fetching users...");
    try {
      const res = await api.get<User[]>("/api/users");
      console.log("[USER MGMT] API Response:", res);
      
      if (res.error) {
          console.error("[USER MGMT] API Error:", res.error);
          setError('Failed to load users.');
          return;
      }

      if (res.data) {
        const userList = Array.isArray(res.data) ? res.data : [];
        console.log(`[USER MGMT] Loaded ${userList.length} users`);
        setUsers(userList);
      } else {
        console.warn("[USER MGMT] No data returned from API");
        setError('Failed to load users.');
      }
    } catch (error) {
      console.error("[USER MGMT] Critical Failure:", error);
      setError('Failed to load users.');
    } finally {
      setLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      const res = await api.get<UserStats>('/api/users/stats');
      if (res.data) setStats(res.data);
    } catch {
      console.warn('Failed to load user stats');
    }
  };

  const handleCreate = () => {
    setEditingUser(null);
    setFormData({ username: '', email: '', password: '', role: 'analyst' });
    setShowModal(true);
  };

  const handleEdit = (user: User) => {
    setEditingUser(user);
    setFormData({
      username: user.username,
      email: user.email,
      password: '',
      role: user.role,
    });
    setShowModal(true);
  };

  const handleSave = async () => {
    if (editingUser) {
      const res = await api.put<User>(`/api/users/${editingUser.id}`, formData);
      if (res.data) {
        setUsers(users.map(u => u.id === editingUser.id ? { ...u, ...formData, current_password: false } as User : u));
      }
    } else {
      const res = await api.post<User>('/api/users', formData);
      if (res.data) {
        setUsers([...users, { ...res.data, id: Date.now(), status: 'active', created_at: new Date().toISOString(), current_password: true }]);
      } else {
        const newUser: User = {
          id: Date.now(),
          ...formData,
          roles: [formData.role],
          status: 'active',
          created_at: new Date().toISOString(),
          current_password: true,
        };
        setUsers([...users, newUser]);
      }
    }
    setShowModal(false);
  };

  const handleDelete = async () => {
    if (!deletingUser) return;
    await api.delete(`/api/users/${deletingUser.id}`);
    setUsers(users.filter(u => u.id !== deletingUser.id));
    setShowDeleteConfirm(false);
    setDeletingUser(null);
  };

  const handleToggleStatus = async (user: User) => {
    const newStatus = user.status === 'active' ? 'inactive' : 'active';
    await api.put(`/api/users/${user.id}`, { status: newStatus });
    setUsers(users.map(u => u.id === user.id ? { ...u, status: newStatus } : u));
  };

  const columns: Column<User>[] = [
    {
      key: 'username',
      header: 'User',
      render: (u) => (
        <div style={styles.userCell}>
          <div style={styles.avatar}>{u.username.charAt(0).toUpperCase()}</div>
          <div>
            <div style={styles.userName}>{u.full_name || u.username}</div>
            <div style={styles.userEmail}>{u.email}</div>
          </div>
        </div>
      ),
    },
    {
      key: 'role',
      header: 'Role',
      width: '100px',
      render: (u) => (
        <span style={{ ...styles.roleBadge, background: ROLE_COLORS[u.role] + '20', color: ROLE_COLORS[u.role] }}>
          {u.role.toUpperCase()}
        </span>
      ),
    },
    {
      key: 'status',
      header: 'Status',
      width: '100px',
      render: (u) => (
        <button
          style={{ ...styles.statusBtn, background: STATUS_COLORS[u.status].bg, color: STATUS_COLORS[u.status].color }}
          onClick={(e) => { e.stopPropagation(); handleToggleStatus(u); }}
        >
          {u.status}
        </button>
      ),
    },
    {
      key: 'created_at',
      header: 'Created',
      width: '120px',
      sortable: true,
      render: (u) => new Date(u.created_at).toLocaleDateString(),
    },
    {
      key: 'last_login',
      header: 'Last Login',
      width: '120px',
      render: (u) => u.last_login ? new Date(u.last_login).toLocaleDateString() : 'Never',
    },
    {
      key: 'actions',
      header: '',
      width: '100px',
      render: (u) => (
        <div style={styles.actions}>
          <button style={styles.actionBtn} onClick={(e) => { e.stopPropagation(); handleEdit(u); }} title="Edit">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"></path>
              <path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"></path>
            </svg>
          </button>
          <button style={{ ...styles.actionBtn, color: '#ef4444' }} onClick={(e) => { e.stopPropagation(); setDeletingUser(u); setShowDeleteConfirm(true); }} title="Delete">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <polyline points="3 6 5 6 21 6"></polyline>
              <path d="M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a2 2 0 012-2h4a2 2 0 012 2v2"></path>
            </svg>
          </button>
        </div>
      ),
    },
  ];

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <div>
          <h1 style={styles.title}>User Management</h1>
          <p style={styles.subtitle}>Manage platform users and access control</p>
        </div>
        <button style={styles.createBtn} onClick={handleCreate}>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <line x1="12" y1="5" x2="12" y2="19"></line>
            <line x1="5" y1="12" x2="19" y2="12"></line>
          </svg>
          Add User
        </button>
      </div>

      {stats && (
        <div style={styles.statsGrid}>
          <div style={styles.statCard}>
            <span style={styles.statValue}>{stats.total_users}</span>
            <span style={styles.statLabel}>Total Users</span>
          </div>
          <div style={styles.statCard}>
            <span style={styles.statValue}>{stats.active_users}</span>
            <span style={styles.statLabel}>Active</span>
          </div>
          <div style={styles.statCard}>
            <span style={styles.statValue}>{stats.admin_users}</span>
            <span style={styles.statLabel}>Admins</span>
          </div>
          <div style={styles.statCard}>
            <span style={styles.statValue}>{stats.by_role?.analyst || 0}</span>
            <span style={styles.statLabel}>Analysts</span>
          </div>
        </div>
      )}

      {error ? (
        <DataError message={error} onRetry={fetchUsers} />
      ) : (
        <div style={styles.tableCard}>
          <DataTable
            data={users}
            columns={columns}
            keyField="id"
            loading={loading}
            emptyMessage="No users found"
          />
        </div>
      )}

      {showModal && (
        <Modal
          isOpen={showModal}
          onClose={() => setShowModal(false)}
          title={editingUser ? 'Edit User' : 'Create User'}
          size="md"
          footer={
            <>
              <button style={styles.cancelBtn} onClick={() => setShowModal(false)}>Cancel</button>
              <button style={styles.saveBtn} onClick={handleSave}>{editingUser ? 'Save Changes' : 'Create User'}</button>
            </>
          }
        >
          <div style={styles.form}>
            <div style={styles.formGroup}>
              <label style={styles.label}>Username</label>
              <input
                style={styles.input}
                value={formData.username}
                onChange={(e) => setFormData({ ...formData, username: e.target.value })}
                placeholder="Enter username"
                disabled={!!editingUser}
              />
            </div>
            <div style={styles.formGroup}>
              <label style={styles.label}>Email</label>
              <input
                style={styles.input}
                type="email"
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                placeholder="user@example.com"
              />
            </div>
            <div style={styles.formGroup}>
              <label style={styles.label}>{editingUser ? 'New Password (leave blank to keep)' : 'Password'}</label>
              <input
                style={styles.input}
                type="password"
                value={formData.password}
                onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                placeholder={editingUser ? 'Leave blank to keep current' : 'Enter password'}
              />
            </div>
            <div style={styles.formGroup}>
              <label style={styles.label}>Role</label>
              <select
                style={styles.select}
                value={formData.role}
                onChange={(e) => setFormData({ ...formData, role: e.target.value as User['role'] })}
              >
                <option value="admin">Admin - Full access</option>
                <option value="analyst">Analyst - View & investigate</option>
                <option value="readonly">Read Only - View only</option>
                <option value="guest">Guest - Limited view</option>
              </select>
            </div>
          </div>
        </Modal>
      )}

      <ConfirmModal
        isOpen={showDeleteConfirm}
        onClose={() => { setShowDeleteConfirm(false); setDeletingUser(null); }}
        onConfirm={handleDelete}
        title="Delete User"
        message={`Are you sure you want to delete "${deletingUser?.username}"? This action cannot be undone.`}
        confirmText="Delete"
        variant="danger"
      />
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  container: { padding: '32px', background: '#f8fafc', minHeight: '100vh' },
  header: { display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '24px' },
  title: { fontSize: '24px', fontWeight: 800, color: '#0f172a', margin: '0 0 4px' },
  subtitle: { fontSize: '14px', color: '#64748b', margin: 0 },
  createBtn: { display: 'flex', alignItems: 'center', gap: '8px', padding: '10px 16px', background: '#2563eb', color: 'white', border: 'none', borderRadius: '8px', fontSize: '13px', fontWeight: 600, cursor: 'pointer' },
  statsGrid: { display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px', marginBottom: '24px' },
  statCard: { background: 'white', borderRadius: '12px', border: '1px solid #e5e7eb', padding: '20px', display: 'flex', flexDirection: 'column', gap: '4px' },
  statValue: { fontSize: '28px', fontWeight: 700, color: '#0f172a' },
  statLabel: { fontSize: '12px', color: '#64748b', textTransform: 'uppercase' },
  tableCard: { background: 'white', borderRadius: '12px', border: '1px solid #e5e7eb', overflow: 'hidden' },
  userCell: { display: 'flex', alignItems: 'center', gap: '12px' },
  avatar: { width: '36px', height: '36px', borderRadius: '50%', background: '#2563eb', color: 'white', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: '14px' },
  userName: { fontWeight: 600, color: '#0f172a', fontSize: '13px' },
  userEmail: { fontSize: '11px', color: '#64748b' },
  roleBadge: { padding: '4px 10px', borderRadius: '4px', fontSize: '10px', fontWeight: 700 },
  statusBtn: { padding: '4px 10px', borderRadius: '4px', fontSize: '10px', fontWeight: 600, cursor: 'pointer', border: 'none', textTransform: 'capitalize' },
  actions: { display: 'flex', gap: '8px' },
  actionBtn: { padding: '6px', background: 'transparent', border: 'none', cursor: 'pointer', color: '#64748b', borderRadius: '4px', display: 'flex', alignItems: 'center' },
  form: { display: 'flex', flexDirection: 'column', gap: '16px' },
  formGroup: { display: 'flex', flexDirection: 'column', gap: '6px' },
  label: { fontSize: '12px', fontWeight: 600, color: '#64748b', textTransform: 'uppercase' },
  input: { padding: '10px 12px', border: '1px solid #e5e7eb', borderRadius: '8px', fontSize: '13px', outline: 'none' },
  select: { padding: '10px 12px', border: '1px solid #e5e7eb', borderRadius: '8px', fontSize: '13px', outline: 'none', background: 'white' },
  cancelBtn: { padding: '10px 20px', background: '#f1f5f9', color: '#64748b', border: 'none', borderRadius: '8px', fontSize: '13px', fontWeight: 600, cursor: 'pointer' },
  saveBtn: { padding: '10px 20px', background: '#2563eb', color: 'white', border: 'none', borderRadius: '8px', fontSize: '13px', fontWeight: 600, cursor: 'pointer' },
};

