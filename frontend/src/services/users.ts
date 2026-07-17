// User Management types and service

export type UserRole = 'admin' | 'analyst' | 'readonly' | 'guest';

export interface User {
  id: number;
  username: string;
  email: string;
  full_name?: string;
  role: UserRole;
  roles: string[];
  status: 'active' | 'inactive' | 'locked';
  created_at: string;
  last_login?: string;
  current_password?: boolean;
}

export interface UserCreatePayload {
  username: string;
  email: string;
  password: string;
  role: UserRole;
  full_name?: string;
}

export interface UserUpdatePayload {
  email?: string;
  password?: string;
  role?: UserRole;
  full_name?: string;
  status?: 'active' | 'inactive';
}

export interface UserStats {
  total_users: number;
  active_users: number;
  admin_users: number;
  by_role: Record<UserRole, number>;
}

export interface Permission {
  id: string;
  name: string;
  description: string;
  category: string;
}

export interface RolePermissions {
  role: UserRole;
  permissions: Permission[];
}
