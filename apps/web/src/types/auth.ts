// Authentication types for Next.js frontend

export interface User {
  id: number;
  username: string;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  created_at?: string;
}

export enum UserRole {
  ADMIN = "admin",
  FINANCE = "finance", 
  EMPLOYEE = "employee"
}

export interface LoginCredentials {
  username: string;
  password: string;
}

export interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
}

export interface AuthContextType extends AuthState {
  login: (credentials: LoginCredentials) => Promise<void>;
  logout: () => Promise<void>;
  checkAuth: () => Promise<void>;
  clearError: () => void;
}

// Permission checking
export const PERMISSIONS = {
  CHAT_BASIC: 'chat:basic',
  CHAT_ADVANCED: 'chat:advanced',
  VIEW_ALL_DATA: 'view:all_data',
  ACCESS_FINANCIAL_DATA: 'access:financial_data',
  MANAGE_USERS: 'manage:users',
  EXPORT_DATA: 'export:data',
  DASHBOARD_VIEW: 'dashboard:view',
  CUSTOMERS_VIEW: 'customers:view',
  CUSTOMERS_MANAGE: 'customers:manage',
  INVENTORY_VIEW: 'inventory:view',
  INVENTORY_MANAGE: 'inventory:manage',
  SALES_VIEW: 'sales:view',
  SALES_MANAGE: 'sales:manage',
  FINANCE_VIEW: 'finance:view',
  FINANCE_MANAGE: 'finance:manage',
  HR_VIEW: 'hr:view',
  HR_MANAGE: 'hr:manage',
  ANALYTICS_VIEW: 'analytics:view',
  SETTINGS_VIEW: 'settings:view',
  SETTINGS_MANAGE: 'settings:manage',
} as const;

export type Permission = typeof PERMISSIONS[keyof typeof PERMISSIONS];

// Role-based permissions mapping
export const ROLE_PERMISSIONS: Record<UserRole, Permission[]> = {
  [UserRole.ADMIN]: [
    PERMISSIONS.CHAT_BASIC,
    PERMISSIONS.CHAT_ADVANCED,
    PERMISSIONS.VIEW_ALL_DATA,
    PERMISSIONS.ACCESS_FINANCIAL_DATA,
    PERMISSIONS.MANAGE_USERS,
    PERMISSIONS.EXPORT_DATA,
    PERMISSIONS.DASHBOARD_VIEW,
    PERMISSIONS.CUSTOMERS_VIEW,
    PERMISSIONS.CUSTOMERS_MANAGE,
    PERMISSIONS.INVENTORY_VIEW,
    PERMISSIONS.INVENTORY_MANAGE,
    PERMISSIONS.SALES_VIEW,
    PERMISSIONS.SALES_MANAGE,
    PERMISSIONS.FINANCE_VIEW,
    PERMISSIONS.FINANCE_MANAGE,
    PERMISSIONS.HR_VIEW,
    PERMISSIONS.HR_MANAGE,
    PERMISSIONS.ANALYTICS_VIEW,
    PERMISSIONS.SETTINGS_VIEW,
    PERMISSIONS.SETTINGS_MANAGE,
  ],
  [UserRole.FINANCE]: [
    PERMISSIONS.CHAT_BASIC,
    PERMISSIONS.CHAT_ADVANCED,
    PERMISSIONS.ACCESS_FINANCIAL_DATA,
    PERMISSIONS.EXPORT_DATA,
    PERMISSIONS.DASHBOARD_VIEW,
    PERMISSIONS.CUSTOMERS_VIEW,
    PERMISSIONS.INVENTORY_VIEW,
    PERMISSIONS.SALES_VIEW,
    PERMISSIONS.FINANCE_VIEW,
    PERMISSIONS.FINANCE_MANAGE,
    PERMISSIONS.ANALYTICS_VIEW,
  ],
  [UserRole.EMPLOYEE]: [
    PERMISSIONS.CHAT_BASIC,
    PERMISSIONS.DASHBOARD_VIEW,
    PERMISSIONS.CUSTOMERS_VIEW,
    PERMISSIONS.INVENTORY_VIEW,
    PERMISSIONS.SALES_VIEW,
  ],
};

// Helper functions
export function hasPermission(userRole: UserRole, permission: Permission): boolean {
  return ROLE_PERMISSIONS[userRole]?.includes(permission) || false;
}

export function canAccessAdvancedChat(userRole: UserRole): boolean {
  return hasPermission(userRole, PERMISSIONS.CHAT_ADVANCED);
}

export function canAccessFinancialData(userRole: UserRole): boolean {
  return hasPermission(userRole, PERMISSIONS.ACCESS_FINANCIAL_DATA);
}
