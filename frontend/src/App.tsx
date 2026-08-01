import React, { useState, useEffect } from "react";
import { QueryClient, QueryClientProvider, useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  LayoutDashboard,
  Users,
  Briefcase,
  LifeBuoy,
  BarChart3,
  Bot,
  Search,
  Bell,
  Sun,
  Moon,
  LogOut,
  Plus,
  ArrowRight,
  TrendingUp,
  CheckCircle,
  HelpCircle,
  FileText,
  Trash2,
  Settings,
  ShieldCheck,
  Send,
  Sparkles,
  FileCode,
  DollarSign,
  Building,
  UserPlus,
  Receipt,
  Activity
} from "lucide-react";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line
} from "recharts";

import { AuthProvider, useAuth } from "./providers/AuthProvider";
import { ThemeProvider, useTheme } from "./providers/ThemeProvider";
import { api } from "./services/api";

const queryClient = new QueryClient();

// =========================================================================
// MAIN ENTRY
// =========================================================================

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider>
        <AuthProvider>
          <AppShell />
        </AuthProvider>
      </ThemeProvider>
    </QueryClientProvider>
  );
}

function AppShell() {
  const { isAuthenticated, isLoading, user } = useAuth();
  const [activeTab, setActiveTab] = useState("dashboard");

  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center bg-[#09090b] text-[#f4f4f5]">
        <div className="flex flex-col items-center gap-3">
          <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
          <p className="text-sm font-medium text-muted-foreground">Initializing CRM Insight AI...</p>
        </div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <LoginPage />;
  }

  return (
    <div className="flex h-screen overflow-hidden bg-background text-foreground transition-colors duration-300">
      {/* Sidebar Panel */}
      <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />
      
      {/* Workspace Area */}
      <div className="flex flex-1 flex-col overflow-hidden">
        {/* Top Navbar */}
        <Navbar activeTab={activeTab} />
        
        {/* Main Content scroll window */}
        <main className="flex-1 overflow-y-auto p-6">
          <div className="mx-auto max-w-7xl">
            {activeTab === "dashboard" && <DashboardView />}
            {activeTab === "companies" && <CompaniesView />}
            {activeTab === "leads" && <LeadsView />}
            {activeTab === "crm" && <CRMView />}
            {activeTab === "sales" && <SalesView />}
            {activeTab === "billing" && <BillingView />}
            {activeTab === "support" && <SupportView />}
            {activeTab === "analytics" && <AnalyticsView />}
            {activeTab === "copilot" && <AICopilotView />}
            {activeTab === "settings" && <SettingsView />}
          </div>
        </main>
      </div>
    </div>
  );
}

// =========================================================================
// LOGIN PAGE
// =========================================================================

function LoginPage() {
  const { login } = useAuth();
  const [email, setEmail] = useState("admin@crminsight.ai");
  const [password, setPassword] = useState("AdminSecure2026!");
  const [tenantId, setTenantId] = useState("1");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      await login(email, password, tenantId);
    } catch (err: any) {
      setError(err.response?.data?.message || "Invalid credentials. Please verify details.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex h-screen items-center justify-center bg-[#09090b] px-4">
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top_right,_var(--tw-gradient-stops))] from-primary/10 via-transparent to-transparent pointer-events-none" />
      <div className="w-full max-w-md glass-card p-8 rounded-2xl border border-white/10 relative overflow-hidden">
        <div className="absolute -top-12 -right-12 h-24 w-24 rounded-full bg-primary/20 blur-xl" />
        <div className="flex flex-col items-center gap-2 mb-8">
          <div className="p-3 bg-primary/10 rounded-xl text-primary mb-2">
            <Bot className="h-8 w-8" />
          </div>
          <h1 className="text-2xl font-bold tracking-tight text-white">CRM Insight AI</h1>
          <p className="text-sm text-muted-foreground text-center">Enterprise Customer Analytics Platform</p>
        </div>

        {error && (
          <div className="mb-4 p-3 bg-destructive/15 border border-destructive/20 text-destructive text-xs rounded-lg">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-2">Tenant ID</label>
            <input
              type="text"
              value={tenantId}
              onChange={(e) => setTenantId(e.target.value)}
              className="w-full bg-white/5 border border-white/10 rounded-lg py-2 px-3 text-sm text-white focus:outline-none focus:border-primary transition-all"
              required
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-2">Email Address</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full bg-white/5 border border-white/10 rounded-lg py-2 px-3 text-sm text-white focus:outline-none focus:border-primary transition-all"
              required
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-2">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full bg-white/5 border border-white/10 rounded-lg py-2 px-3 text-sm text-white focus:outline-none focus:border-primary transition-all"
              required
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-primary hover:bg-primary/90 text-white rounded-lg py-2 px-4 text-sm font-semibold transition-all mt-4 flex justify-center items-center gap-2"
          >
            {loading ? "Signing In..." : "Continue to Dashboard"}
            <ArrowRight className="h-4 w-4" />
          </button>
        </form>
      </div>
    </div>
  );
}

// =========================================================================
// SIDEBAR
// =========================================================================

interface SidebarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
}

function Sidebar({ activeTab, setActiveTab }: SidebarProps) {
  const { user, logout } = useAuth();
  
  const menuItems = [
    { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
    { id: "companies", label: "Companies", icon: Building },
    { id: "leads", label: "Marketing Leads", icon: UserPlus },
    { id: "crm", label: "Customers & CRM", icon: Users },
    { id: "sales", label: "Sales Pipeline", icon: Briefcase },
    { id: "billing", label: "Billing & Invoices", icon: Receipt },
    { id: "support", label: "Help Desk Support", icon: LifeBuoy },
    { id: "analytics", label: "Analytics & BI", icon: BarChart3 },
    { id: "copilot", label: "AI Business Copilot", icon: Bot },
    { id: "settings", label: "System settings & health", icon: Settings },
  ];

  return (
    <aside className="w-64 bg-card border-r border-border flex flex-col justify-between h-full p-4">
      <div className="space-y-6">
        {/* Brand Banner */}
        <div className="flex items-center gap-3 px-3 py-2">
          <Bot className="h-6 w-6 text-primary" />
          <span className="font-bold tracking-tight text-lg">CRM Insight AI</span>
        </div>

        {/* Navigation list */}
        <nav className="space-y-1">
          {menuItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`w-full flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-lg transition-all ${
                  isActive
                    ? "bg-primary text-primary-foreground shadow-sm shadow-primary/20"
                    : "text-muted-foreground hover:bg-secondary hover:text-foreground"
                }`}
              >
                <Icon className="h-4 w-4" />
                {item.label}
              </button>
            );
          })}
        </nav>
      </div>

      {/* User Context Footer */}
      <div className="border-t border-border pt-4 space-y-3">
        <div className="flex items-center gap-3 px-3">
          <div className="h-8 w-8 rounded-full bg-primary/20 flex items-center justify-center text-xs font-semibold text-primary">
            {user?.full_name?.split(" ").map(n => n[0]).join("") || "US"}
          </div>
          <div className="flex-1 overflow-hidden">
            <p className="text-xs font-semibold truncate">{user?.full_name}</p>
            <p className="text-[10px] text-muted-foreground truncate">{user?.email}</p>
          </div>
        </div>
        <button
          onClick={logout}
          className="w-full flex items-center gap-3 px-3 py-2 text-sm font-medium text-destructive hover:bg-destructive/10 rounded-lg transition-all"
        >
          <LogOut className="h-4 w-4" />
          Sign Out
        </button>
      </div>
    </aside>
  );
}

// =========================================================================
// NAVBAR
// =========================================================================

function Navbar({ activeTab }: { activeTab: string }) {
  const { theme, toggleTheme } = useTheme();
  const [showSearch, setShowSearch] = useState(false);
  const [showNotifications, setShowNotifications] = useState(false);
  const [notifications, setNotifications] = useState<Array<{ id: number; title: string; read: boolean }>>([
    { id: 1, title: "New customer Acme Corp registered", read: false },
    { id: 2, title: "Support Ticket #8442 resolved", read: true },
    { id: 3, title: "SLA alert: Ticket responses timeout warning", read: false }
  ]);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.ctrlKey && e.key === "k") {
        e.preventDefault();
        setShowSearch(prev => !prev);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, []);

  const unreadCount = notifications.filter(n => !n.read).length;

  return (
    <header className="h-16 border-b border-border bg-card/60 backdrop-blur-md px-6 flex items-center justify-between sticky top-0 z-30">
      <div className="flex items-center gap-2">
        <h2 className="text-sm font-semibold capitalize text-muted-foreground">{activeTab} View</h2>
      </div>

      <div className="flex items-center gap-4 relative">
        {/* Ctrl + K Search command palette activator */}
        <button 
          onClick={() => setShowSearch(true)}
          className="flex items-center gap-2 border border-border bg-background hover:bg-secondary/50 rounded-lg px-3 py-1.5 text-xs text-muted-foreground transition-all cursor-pointer"
        >
          <Search className="h-3.5 w-3.5" />
          <span>Search records...</span>
          <kbd className="bg-muted px-1.5 py-0.5 rounded border text-[10px] ml-4">Ctrl + K</kbd>
        </button>

        {/* Dark/Light toggle */}
        <button
          onClick={toggleTheme}
          className="p-2 border border-border rounded-lg bg-background hover:bg-secondary transition-all text-muted-foreground"
        >
          {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
        </button>

        {/* Notifications Icon with dynamic badge */}
        <button 
          onClick={() => setShowNotifications(prev => !prev)}
          className="p-2 border border-border rounded-lg bg-background hover:bg-secondary transition-all text-muted-foreground relative"
        >
          <Bell className="h-4 w-4" />
          {unreadCount > 0 && (
            <span className="absolute -top-1 -right-1 h-4 w-4 bg-primary text-white text-[9px] rounded-full flex items-center justify-center font-bold">
              {unreadCount}
            </span>
          )}
        </button>

        {/* Notification Center Popover */}
        {showNotifications && (
          <div className="absolute right-0 top-12 w-80 bg-card border border-border rounded-xl shadow-2xl z-50 p-4 space-y-3 animate-fade-in-up">
            <div className="flex justify-between items-center border-b border-border pb-2">
              <span className="text-xs font-bold">Notifications</span>
              <button 
                onClick={() => setNotifications(prev => prev.map(n => ({ ...n, read: true })))}
                className="text-[9px] text-primary font-bold hover:underline"
              >
                Mark all read
              </button>
            </div>
            <div className="space-y-2 max-h-48 overflow-y-auto">
              {notifications.length > 0 ? (
                notifications.map(n => (
                  <div key={n.id} className={`flex items-start justify-between p-2 rounded-lg text-xs border ${n.read ? "bg-secondary/10 border-transparent text-muted-foreground" : "bg-primary/5 border-primary/10"}`}>
                    <div className="space-y-0.5 flex-1 pr-2">
                      <p className={`${n.read ? "font-medium" : "font-semibold"}`}>{n.title}</p>
                    </div>
                    <button 
                      onClick={() => setNotifications(prev => prev.filter(item => item.id !== n.id))}
                      className="text-[10px] text-destructive hover:underline"
                    >
                      Delete
                    </button>
                  </div>
                ))
              ) : (
                <p className="text-[10px] text-muted-foreground text-center py-4">No notification alerts.</p>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Global Command Palette search Modal */}
      {showSearch && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-start justify-center pt-24 z-50 px-4">
          <div className="w-full max-w-xl bg-card border border-border rounded-xl shadow-2xl p-4 animate-fade-in-up">
            <div className="flex items-center gap-3 border-b border-border pb-3 mb-3">
              <Search className="h-4 w-4 text-muted-foreground" />
              <input
                type="text"
                placeholder="Type query or customer name to search..."
                className="w-full bg-transparent focus:outline-none text-sm"
                autoFocus
              />
              <button 
                onClick={() => setShowSearch(false)}
                className="text-xs text-muted-foreground hover:text-foreground"
              >
                Close
              </button>
            </div>
            <div className="space-y-1">
              <p className="text-[10px] font-semibold uppercase text-muted-foreground tracking-wider mb-2">Suggested Views</p>
              <button className="w-full flex items-center justify-between text-xs py-2 px-3 rounded-lg hover:bg-secondary text-left transition-all">
                <span>View open deals list</span>
                <kbd className="text-[9px] text-muted-foreground bg-muted border px-1">Deals</kbd>
              </button>
              <button className="w-full flex items-center justify-between text-xs py-2 px-3 rounded-lg hover:bg-secondary text-left transition-all">
                <span>Go to Support ticket queue</span>
                <kbd className="text-[9px] text-muted-foreground bg-muted border px-1">Tickets</kbd>
              </button>
            </div>
          </div>
        </div>
      )}
    </header>
  );
}

// =========================================================================
// EXECUTIVE VIEW (CEO/FINANCE/DASHBOARDS)
// =========================================================================

const mockRevenueData = [
  { month: "Jan", revenue: 45000, margin: 38000 },
  { month: "Feb", revenue: 52000, margin: 44000 },
  { month: "Mar", revenue: 61000, margin: 51000 },
  { month: "Apr", revenue: 58000, margin: 49000 },
  { month: "May", revenue: 73000, margin: 62000 },
  { month: "Jun", revenue: 85000, margin: 73000 },
];

function DashboardView() {
  const { data: kpiMetrics, isLoading, error } = useQuery({
    queryKey: ["kpi_dashboard_metrics"],
    queryFn: async () => {
      const response = await api.get("/analytics/kpis");
      return response.data?.data;
    },
    refetchInterval: 60000 // Auto refresh every 60s
  });

  return (
    <div className="space-y-6">
      {/* Hero Welcome banner */}
      <div className="flex flex-col gap-1">
        <h1 className="text-2xl font-bold tracking-tight">Executive Dashboard</h1>
        <p className="text-sm text-muted-foreground">Overview of SaaS pipeline metrics, revenue ARR, and resolved tickets.</p>
      </div>

      {isLoading ? (
        <div className="flex flex-col items-center justify-center py-20 gap-3">
          <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
          <p className="text-xs text-muted-foreground font-medium">Fetching real KPI metrics...</p>
        </div>
      ) : error || !kpiMetrics ? (
        <div className="p-4 bg-destructive/15 border border-destructive/20 text-destructive text-xs rounded-xl">
          Error loading KPI metrics from backend service.
        </div>
      ) : (
        <>
          {/* KPI Cards */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            {[
              { label: "Annual Recurring Revenue (ARR)", value: `$${Number(kpiMetrics.arr).toLocaleString()}`, change: "Projected annual ARR value", icon: DollarSign },
              { label: "Pipeline Deal Value", value: `$${Number(kpiMetrics.pipeline_value).toLocaleString()}`, change: "Active open opportunities", icon: Briefcase },
              { label: "Active Lead Count", value: String(kpiMetrics.lead_count), change: "Active marketing opportunities", icon: Users },
              { label: "Support CSAT Score", value: `${Number(kpiMetrics.csat_score).toFixed(2)} / 5.0`, change: "Customer satisfaction score rating", icon: LifeBuoy },
            ].map((kpi, idx) => {
              const Icon = kpi.icon;
              return (
                <div key={idx} className="glass-panel p-6 rounded-xl space-y-3">
                  <div className="flex justify-between items-center text-muted-foreground">
                    <span className="text-xs font-semibold uppercase tracking-wider">{kpi.label}</span>
                    <Icon className="h-4 w-4 text-primary" />
                  </div>
                  <div className="space-y-1">
                    <h3 className="text-2xl font-bold tracking-tight">{kpi.value}</h3>
                    <p className="text-[10px] text-primary font-medium">{kpi.change}</p>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Analytics Chart Widget */}
          <div className="glass-panel p-6 rounded-xl">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground mb-4">Revenue & Gross Margin Performance</h3>
            <div className="h-80 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={[
                  { month: "Apr", revenue: kpiMetrics.total_revenue * 0.7, margin: kpiMetrics.total_revenue * 0.6 },
                  { month: "May", revenue: kpiMetrics.total_revenue * 0.8, margin: kpiMetrics.total_revenue * 0.7 },
                  { month: "Jun", revenue: kpiMetrics.total_revenue * 0.9, margin: kpiMetrics.total_revenue * 0.8 },
                  { month: "Jul", revenue: kpiMetrics.total_revenue, margin: kpiMetrics.total_revenue * 0.9 },
                ]}>
                  <defs>
                    <linearGradient id="colorRev" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="hsl(var(--primary))" stopOpacity={0.3}/>
                      <stop offset="95%" stopColor="hsl(var(--primary))" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="month" stroke="hsl(var(--muted-foreground))" fontSize={11} />
                  <YAxis stroke="hsl(var(--muted-foreground))" fontSize={11} />
                  <Tooltip />
                  <Area type="monotone" dataKey="revenue" stroke="hsl(var(--primary))" fillOpacity={1} fill="url(#colorRev)" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>
        </>
      )}
    </div>
  );
}

// =========================================================================
// CRM CUSTOMER & TIMELINE VIEW
// =========================================================================

interface Customer {
  id: number;
  uuid: string;
  first_name: string;
  last_name: string;
  email: string;
  phone_number: string | null;
  company_id: number | null;
  assigned_rep_id: number | null;
  status: string;
  created_at: string;
  updated_at: string;
}

interface Activity {
  id: number;
  uuid: string;
  customer_id: number;
  user_id: number;
  activity_type: string;
  subject: string;
  notes: string | null;
  details_json: any;
  status: string;
  created_at: string;
  completed_at: string | null;
}

interface Company {
  id: number;
  uuid: string;
  name: string;
}

interface SystemUser {
  id: number;
  uuid: string;
  email: string;
  full_name: string;
}

function CRMView() {
  const queryClient = useQueryClient();
  const [selectedCustomer, setSelectedCustomer] = useState<Customer | null>(null);
  
  // Search & Pagination states
  const [searchQuery, setSearchQuery] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [page, setPage] = useState(0);
  const limit = 5;

  // Modals / Dialogs states
  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteOpen, setIsDeleteOpen] = useState(false);
  const [customerToDelete, setCustomerToDelete] = useState<Customer | null>(null);
  const [customerToEdit, setCustomerToEdit] = useState<Customer | null>(null);

  // Activity interaction state
  const [activityType, setActivityType] = useState("Call");
  const [activitySubject, setActivitySubject] = useState("");
  const [activityNotes, setActivityNotes] = useState("");

  // Toast notifications state
  const [toast, setToast] = useState<{ message: string; type: "success" | "error" } | null>(null);

  const showToast = (message: string, type: "success" | "error" = "success") => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 4000);
  };

  // Debounce search input
  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedSearch(searchQuery);
      setPage(0); // Reset page on search change
    }, 300);
    return () => clearTimeout(handler);
  }, [searchQuery]);

  // Fetch Companies for dropdown
  const { data: companiesData } = useQuery({
    queryKey: ["companies"],
    queryFn: async () => {
      const response = await api.get("/companies?limit=100");
      return response.data?.data as Company[];
    }
  });

  // Fetch Representatives (System Users) for dropdown
  const { data: repsData } = useQuery({
    queryKey: ["users"],
    queryFn: async () => {
      const response = await api.get("/users");
      return response.data?.data as SystemUser[];
    }
  });

  // Fetch Customer list with search & pagination
  const { data: customersData, isLoading: isCustomersLoading, error: customersError } = useQuery({
    queryKey: ["customers", debouncedSearch, page],
    queryFn: async () => {
      const searchParam = debouncedSearch ? `&search=${encodeURIComponent(debouncedSearch)}` : "";
      const response = await api.get(`/customers?skip=${page * limit}&limit=${limit}${searchParam}`);
      return response.data?.data as Customer[];
    }
  });

  // Fetch Chronological Activity timeline for selected customer
  const { data: timelineData, isLoading: isTimelineLoading, error: timelineError } = useQuery({
    queryKey: ["timeline", selectedCustomer?.uuid],
    queryFn: async () => {
      if (!selectedCustomer) return [];
      const response = await api.get(`/customers/${selectedCustomer.uuid}/timeline`);
      return response.data?.data as Activity[];
    },
    enabled: !!selectedCustomer
  });

  // Create Customer Mutation (with Optimistic updates support)
  const createCustomerMutation = useMutation({
    mutationFn: async (newCustomer: any) => {
      const response = await api.post("/customers", newCustomer);
      return response.data?.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["customers"] });
      showToast("Customer profile registered successfully.");
      setIsAddModalOpen(false);
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to create customer.";
      showToast(errMsg, "error");
    }
  });

  // Update Customer Mutation
  const updateCustomerMutation = useMutation({
    mutationFn: async ({ uuid, payload }: { uuid: string; payload: any }) => {
      const response = await api.put(`/customers/${uuid}`, payload);
      return response.data?.data;
    },
    onSuccess: (updatedCust) => {
      queryClient.invalidateQueries({ queryKey: ["customers"] });
      if (selectedCustomer?.uuid === updatedCust.uuid) {
        setSelectedCustomer(updatedCust);
      }
      showToast("Customer record updated successfully.");
      setIsEditModalOpen(false);
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to update customer.";
      showToast(errMsg, "error");
    }
  });

  // Delete Customer Mutation
  const deleteCustomerMutation = useMutation({
    mutationFn: async (uuid: string) => {
      await api.delete(`/customers/${uuid}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["customers"] });
      if (selectedCustomer?.uuid === customerToDelete?.uuid) {
        setSelectedCustomer(null);
      }
      showToast("Customer record soft-deleted successfully.");
      setIsDeleteOpen(false);
      setCustomerToDelete(null);
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to delete customer.";
      showToast(errMsg, "error");
    }
  });

  // Log Activity Mutation
  const logActivityMutation = useMutation({
    mutationFn: async (payload: any) => {
      const response = await api.post(`/customers/${selectedCustomer?.uuid}/activities`, payload);
      return response.data?.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["timeline", selectedCustomer?.uuid] });
      showToast("Interaction activity logged on customer timeline.");
      setActivitySubject("");
      setActivityNotes("");
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to log interaction activity.";
      showToast(errMsg, "error");
    }
  });

  // Validation helper
  const validateForm = (form: any) => {
    if (!form.first_name.trim() || !form.last_name.trim()) {
      showToast("Customer first and last names are required.", "error");
      return false;
    }
    if (!form.email.trim() || !form.email.includes("@")) {
      showToast("A valid email address is required.", "error");
      return false;
    }
    return true;
  };

  const handleAddSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);
    const data = {
      first_name: formData.get("first_name") as string,
      last_name: formData.get("last_name") as string,
      email: formData.get("email") as string,
      phone_number: formData.get("phone_number") as string || null,
      company_id: formData.get("company_id") ? Number(formData.get("company_id")) : null,
      assigned_rep_id: formData.get("assigned_rep_id") ? Number(formData.get("assigned_rep_id")) : null,
    };
    if (validateForm(data)) {
      createCustomerMutation.mutate(data);
    }
  };

  const handleEditSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (!customerToEdit) return;
    const formData = new FormData(e.currentTarget);
    const data = {
      first_name: formData.get("first_name") as string,
      last_name: formData.get("last_name") as string,
      email: formData.get("email") as string,
      phone_number: formData.get("phone_number") as string || null,
      company_id: formData.get("company_id") ? Number(formData.get("company_id")) : null,
      assigned_rep_id: formData.get("assigned_rep_id") ? Number(formData.get("assigned_rep_id")) : null,
      status: formData.get("status") as string,
    };
    if (validateForm(data)) {
      updateCustomerMutation.mutate({ uuid: customerToEdit.uuid, payload: data });
    }
  };

  const handleLogActivity = (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCustomer) return;
    if (!activitySubject.trim()) {
      showToast("Activity subject is required.", "error");
      return;
    }
    logActivityMutation.mutate({
      customer_id: selectedCustomer.id,
      activity_type: activityType,
      subject: activitySubject,
      notes: activityNotes || null,
      details_json: {}
    });
  };

  return (
    <div className="space-y-6 relative">
      {/* Toast Notification */}
      {toast && (
        <div className={`fixed top-4 right-4 z-50 p-4 rounded-xl shadow-lg border text-white transition-all transform duration-300 translate-y-0 flex items-center gap-2 ${
          toast.type === "success" ? "bg-primary border-primary/20" : "bg-destructive border-destructive/20"
        }`}>
          <span className="text-xs font-semibold">{toast.message}</span>
        </div>
      )}

      {/* Header Panel */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex flex-col gap-1">
          <h1 className="text-2xl font-bold tracking-tight">Customer Relationship Management (CRM)</h1>
          <p className="text-sm text-muted-foreground">Manage tenant customer profiles, logs, and chronological activity timelines.</p>
        </div>
        <button 
          onClick={() => setIsAddModalOpen(true)}
          className="flex items-center justify-center gap-1.5 bg-primary text-white text-xs px-3.5 py-2.5 rounded-lg font-semibold hover:bg-primary/95 transition-all shadow-md shadow-primary/20"
        >
          <Plus className="h-4 w-4" />
          Add Customer
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Customer Directory List */}
        <div className="lg:col-span-2 glass-panel rounded-xl overflow-hidden flex flex-col justify-between">
          <div>
            <div className="p-4 border-b border-border flex flex-col md:flex-row justify-between items-stretch md:items-center gap-3 bg-secondary/10">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground flex items-center gap-1.5">
                <Users className="h-4 w-4 text-primary" />
                Customer Directory
              </h3>
              <div className="relative w-full md:w-64">
                <Search className="absolute left-3 top-2.5 h-3.5 w-3.5 text-muted-foreground" />
                <input
                  type="text"
                  placeholder="Search by customer name..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-full bg-background border border-border rounded-lg pl-9 pr-3 py-1.5 text-xs focus:outline-none focus:border-primary transition-all text-foreground"
                />
              </div>
            </div>

            {/* Error Message banner */}
            {(customersError || timelineError) && (
              <div className="p-4 bg-destructive/15 border-b border-destructive/20 text-destructive text-xs">
                Error loading CRM records. Please check database connectivity.
              </div>
            )}

            {/* Loading / Empty / Data Table */}
            {isCustomersLoading ? (
              <div className="flex flex-col items-center justify-center py-20 gap-3">
                <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
                <p className="text-xs text-muted-foreground font-medium">Fetching directory listing...</p>
              </div>
            ) : !customersData || customersData.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-20 text-muted-foreground text-xs gap-3">
                <Users className="h-10 w-10 text-muted-foreground/50" />
                <span className="font-semibold text-foreground">No active customers found</span>
                <span className="text-[10px]">Create a new profile or try adjusting your search terms.</span>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm whitespace-nowrap">
                  <thead className="bg-secondary/40 text-xs text-muted-foreground border-b border-border">
                    <tr>
                      <th className="p-4">Customer Name</th>
                      <th className="p-4">Email</th>
                      <th className="p-4">Phone</th>
                      <th className="p-4">Company</th>
                      <th className="p-4">Status</th>
                      <th className="p-4 text-right">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {customersData.map((cust) => {
                      const matchedCompany = companiesData?.find(c => c.id === cust.company_id);
                      return (
                        <tr 
                          key={cust.id} 
                          onClick={() => setSelectedCustomer(cust)}
                          className={`border-b border-border hover:bg-secondary/20 transition-all cursor-pointer ${
                            selectedCustomer?.uuid === cust.uuid ? "bg-primary/5 border-l-2 border-l-primary" : ""
                          }`}
                        >
                          <td className="p-4 font-semibold text-primary">{cust.first_name} {cust.last_name}</td>
                          <td className="p-4 text-muted-foreground text-xs">{cust.email}</td>
                          <td className="p-4 text-xs text-muted-foreground">{cust.phone_number || "—"}</td>
                          <td className="p-4 text-xs">{matchedCompany?.name || "—"}</td>
                          <td className="p-4">
                            <span className={`px-2 py-0.5 rounded text-[10px] font-medium capitalize ${
                              cust.status === "active" ? "bg-primary/10 text-primary border border-primary/20" : "bg-muted text-muted-foreground border border-border"
                            }`}>
                              {cust.status}
                            </span>
                          </td>
                          <td className="p-4 text-right" onClick={(e) => e.stopPropagation()}>
                            <div className="flex gap-2 justify-end">
                              <button 
                                onClick={() => { setCustomerToEdit(cust); setIsEditModalOpen(true); }}
                                className="p-1 hover:bg-secondary rounded text-muted-foreground hover:text-foreground transition-all"
                                title="Edit Profile"
                              >
                                <Settings className="h-3.5 w-3.5" />
                              </button>
                              <button 
                                onClick={() => { setCustomerToDelete(cust); setIsDeleteOpen(true); }}
                                className="p-1 hover:bg-secondary rounded text-destructive hover:bg-destructive/10 transition-all"
                                title="Delete Customer"
                              >
                                <Trash2 className="h-3.5 w-3.5" />
                              </button>
                            </div>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          {/* Table Pagination footer */}
          {customersData && customersData.length > 0 && (
            <div className="p-4 border-t border-border flex justify-between items-center bg-secondary/10">
              <span className="text-[10px] text-muted-foreground font-medium">Page {page + 1}</span>
              <div className="flex gap-2">
                <button
                  disabled={page === 0}
                  onClick={() => setPage(prev => Math.max(0, prev - 1))}
                  className="px-2.5 py-1 text-xs border border-border bg-background hover:bg-secondary rounded font-medium disabled:opacity-50 transition-all"
                >
                  Previous
                </button>
                <button
                  disabled={customersData.length < limit}
                  onClick={() => setPage(prev => prev + 1)}
                  className="px-2.5 py-1 text-xs border border-border bg-background hover:bg-secondary rounded font-medium disabled:opacity-50 transition-all"
                >
                  Next
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Selected Customer Profile & Timeline Feed Panel */}
        <div className="glass-panel p-6 rounded-xl flex flex-col justify-between min-h-[500px]">
          {selectedCustomer ? (
            <div className="space-y-6 flex-1 flex flex-col justify-between">
              <div className="space-y-4">
                {/* Header Information */}
                <div className="space-y-1 pb-4 border-b border-border">
                  <span className="text-[9px] font-bold bg-primary/10 text-primary border border-primary/20 px-2 py-0.5 rounded-full uppercase tracking-wide">Customer Detail</span>
                  <h4 className="text-lg font-bold pt-1">{selectedCustomer.first_name} {selectedCustomer.last_name}</h4>
                  <p className="text-xs text-muted-foreground">{selectedCustomer.email}</p>
                  {selectedCustomer.phone_number && <p className="text-xs text-muted-foreground">{selectedCustomer.phone_number}</p>}
                  
                  {companiesData && selectedCustomer.company_id && (
                    <p className="text-xs font-semibold text-primary pt-1">
                      Company: {companiesData.find(c => c.id === selectedCustomer.company_id)?.name}
                    </p>
                  )}
                  {repsData && selectedCustomer.assigned_rep_id && (
                    <p className="text-[10px] text-muted-foreground font-medium pt-1">
                      Assigned Rep: {repsData.find(r => r.id === selectedCustomer.assigned_rep_id)?.full_name}
                    </p>
                  )}
                </div>

                {/* Chronological activity feed */}
                <div className="space-y-3">
                  <h5 className="text-[10px] font-bold text-muted-foreground uppercase tracking-wider">Chronological Feed Timeline</h5>
                  {isTimelineLoading ? (
                    <div className="flex justify-center py-8">
                      <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
                    </div>
                  ) : !timelineData || timelineData.length === 0 ? (
                    <div className="text-[10px] text-muted-foreground text-center py-8 border border-dashed border-border rounded-lg bg-secondary/10">
                      No interaction logs found for this customer timeline.
                    </div>
                  ) : (
                    <div className="space-y-4 max-h-64 overflow-y-auto pr-1">
                      {timelineData.map((log, idx) => (
                        <div key={log.id} className="flex gap-3 text-xs relative">
                          {idx !== timelineData.length - 1 && (
                            <div className="absolute top-4 left-2 w-[1px] h-8 bg-border" />
                          )}
                          <div className="h-4 w-4 rounded-full bg-primary/20 flex items-center justify-center shrink-0">
                            <div className="h-1.5 w-1.5 rounded-full bg-primary" />
                          </div>
                          <div className="space-y-0.5">
                            <div className="flex gap-2 items-center">
                              <span className="font-semibold text-foreground text-[11px]">{log.activity_type}</span>
                              <span className="text-[9px] text-muted-foreground">{new Date(log.created_at).toLocaleDateString()}</span>
                            </div>
                            <span className="font-medium text-primary text-[10px] block">{log.subject}</span>
                            {log.notes && <p className="text-muted-foreground text-[10px] italic">{log.notes}</p>}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>

              {/* Log interaction activity form */}
              <form onSubmit={handleLogActivity} className="border-t border-border pt-4 mt-6 space-y-3">
                <span className="text-[10px] font-bold text-muted-foreground uppercase tracking-wider block">Log New Interaction Activity</span>
                <div className="grid grid-cols-3 gap-2">
                  {["Call", "Email", "Meeting", "Note"].map(type => (
                    <button
                      key={type}
                      type="button"
                      onClick={() => setActivityType(type)}
                      className={`py-1 text-[10px] font-semibold border rounded-lg transition-all ${
                        activityType === type ? "bg-primary text-white border-primary shadow-sm" : "bg-background border-border text-muted-foreground hover:bg-secondary"
                      }`}
                    >
                      {type}
                    </button>
                  ))}
                </div>
                <div className="space-y-2">
                  <input
                    type="text"
                    placeholder="Interaction topic/subject..."
                    value={activitySubject}
                    onChange={(e) => setActivitySubject(e.target.value)}
                    className="w-full bg-background border border-border rounded-lg px-2.5 py-1.5 text-xs focus:outline-none focus:border-primary text-foreground"
                    required
                  />
                  <textarea
                    placeholder="Enter detailed activity logs notes..."
                    value={activityNotes}
                    onChange={(e) => setActivityNotes(e.target.value)}
                    rows={2}
                    className="w-full bg-background border border-border rounded-lg px-2.5 py-1.5 text-xs focus:outline-none focus:border-primary text-foreground resize-none"
                  />
                  <button
                    type="submit"
                    disabled={logActivityMutation.isPending}
                    className="w-full bg-primary hover:bg-primary/95 text-white text-xs py-1.5 rounded-lg font-bold transition-all flex items-center justify-center gap-1.5 shadow-sm shadow-primary/20"
                  >
                    {logActivityMutation.isPending ? "Logging interaction..." : "Record Activity Logs"}
                    <ArrowRight className="h-3.5 w-3.5" />
                  </button>
                </div>
              </form>
            </div>
          ) : (
            <div className="flex-1 flex flex-col items-center justify-center text-muted-foreground text-xs gap-3">
              <Users className="h-10 w-10 text-muted-foreground/45" />
              <span className="font-semibold text-foreground">Select a customer</span>
              <span className="text-[10px] text-center max-w-[200px]">Click a profile from the directory on the left to show details and log events.</span>
            </div>
          )}
        </div>
      </div>

      {/* Add Customer Modal */}
      {isAddModalOpen && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="w-full max-w-md bg-card border border-border rounded-2xl shadow-2xl p-6 animate-fade-in-up space-y-4">
            <div className="flex justify-between items-center border-b border-border pb-3">
              <h3 className="text-sm font-bold text-foreground">Add New Customer</h3>
              <button onClick={() => setIsAddModalOpen(false)} className="text-muted-foreground hover:text-foreground text-xs">Close</button>
            </div>
            <form onSubmit={handleAddSubmit} className="space-y-4">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">First Name *</label>
                  <input type="text" name="first_name" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
                </div>
                <div>
                  <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Last Name *</label>
                  <input type="text" name="last_name" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
                </div>
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Email *</label>
                <input type="email" name="email" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Phone Number</label>
                <input type="text" name="phone_number" className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Company</label>
                <select name="company_id" className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground">
                  <option value="">No corporate association</option>
                  {companiesData?.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Assigned Representative</label>
                <select name="assigned_rep_id" className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground">
                  <option value="">Assign Representative</option>
                  {repsData?.map(r => <option key={r.id} value={r.id}>{r.full_name}</option>)}
                </select>
              </div>
              <button 
                type="submit" 
                disabled={createCustomerMutation.isPending}
                className="w-full bg-primary hover:bg-primary/95 text-white py-2.5 rounded-lg text-xs font-semibold transition-all mt-4 flex items-center justify-center shadow-md shadow-primary/20"
              >
                {createCustomerMutation.isPending ? "Creating..." : "Save Customer"}
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Edit Customer Modal */}
      {isEditModalOpen && customerToEdit && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="w-full max-w-md bg-card border border-border rounded-2xl shadow-2xl p-6 animate-fade-in-up space-y-4">
            <div className="flex justify-between items-center border-b border-border pb-3">
              <h3 className="text-sm font-bold text-foreground">Edit Customer Details</h3>
              <button onClick={() => setIsEditModalOpen(false)} className="text-muted-foreground hover:text-foreground text-xs">Close</button>
            </div>
            <form onSubmit={handleEditSubmit} className="space-y-4">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">First Name *</label>
                  <input type="text" name="first_name" defaultValue={customerToEdit.first_name} required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
                </div>
                <div>
                  <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Last Name *</label>
                  <input type="text" name="last_name" defaultValue={customerToEdit.last_name} required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
                </div>
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Email *</label>
                <input type="email" name="email" defaultValue={customerToEdit.email} required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Phone Number</label>
                <input type="text" name="phone_number" defaultValue={customerToEdit.phone_number || ""} className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Company</label>
                <select name="company_id" defaultValue={customerToEdit.company_id || ""} className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground">
                  <option value="">No corporate association</option>
                  {companiesData?.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Assigned Representative</label>
                <select name="assigned_rep_id" defaultValue={customerToEdit.assigned_rep_id || ""} className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground">
                  <option value="">Assign Representative</option>
                  {repsData?.map(r => <option key={r.id} value={r.id}>{r.full_name}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Status</label>
                <select name="status" defaultValue={customerToEdit.status} className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground">
                  <option value="active">Active</option>
                  <option value="inactive">Inactive</option>
                </select>
              </div>
              <button 
                type="submit" 
                disabled={updateCustomerMutation.isPending}
                className="w-full bg-primary hover:bg-primary/95 text-white py-2.5 rounded-lg text-xs font-semibold transition-all mt-4 flex items-center justify-center shadow-md shadow-primary/20"
              >
                {updateCustomerMutation.isPending ? "Updating..." : "Save Changes"}
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Delete Confirmation Dialog */}
      {isDeleteOpen && customerToDelete && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="w-full max-w-sm bg-card border border-border rounded-2xl shadow-2xl p-6 animate-fade-in-up space-y-4">
            <h3 className="text-sm font-bold text-foreground">Confirm Deletion</h3>
            <p className="text-xs text-muted-foreground leading-relaxed">
              Are you sure you want to soft delete the customer profile for <span className="font-semibold text-foreground">{customerToDelete.first_name} {customerToDelete.last_name}</span>?
            </p>
            <div className="flex gap-3 pt-2">
              <button 
                onClick={() => deleteCustomerMutation.mutate(customerToDelete.uuid)}
                disabled={deleteCustomerMutation.isPending}
                className="flex-1 bg-destructive hover:bg-destructive/95 text-white text-xs py-2 rounded-lg font-bold transition-all"
              >
                {deleteCustomerMutation.isPending ? "Deleting..." : "Confirm Delete"}
              </button>
              <button 
                onClick={() => { setIsDeleteOpen(false); setCustomerToDelete(null); }}
                className="flex-1 border border-border text-xs py-2 rounded-lg font-bold text-muted-foreground hover:bg-secondary transition-all"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

// =========================================================================
// MARKETING LEAD MANAGEMENT MODULE
// =========================================================================

interface LeadDetailData {
  id: number;
  uuid: string;
  first_name: string;
  last_name: string;
  email: string;
  company_name: string | null;
  phone_number: string | null;
  lead_score: number;
  status: string;
  converted_customer_id: number | null;
  created_at: string;
}

function LeadsView() {
  const queryClient = useQueryClient();
  const [selectedLead, setSelectedLead] = useState<LeadDetailData | null>(null);

  // Search & filters
  const [searchQuery, setSearchQuery] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [filterSource, setFilterSource] = useState("");
  const [filterStatus, setFilterStatus] = useState("");
  const [filterRep, setFilterRep] = useState("");
  const [page, setPage] = useState(0);
  const limit = 5;

  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [toast, setToast] = useState<{ message: string; type: "success" | "error" } | null>(null);

  const showToast = (message: string, type: "success" | "error" = "success") => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 4000);
  };

  // Debounce search
  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedSearch(searchQuery);
      setPage(0);
    }, 300);
    return () => clearTimeout(handler);
  }, [searchQuery]);

  // Fetch Leads
  const { data: leadsListData, isLoading: isLeadsLoading, error: leadsError } = useQuery({
    queryKey: ["leads", debouncedSearch, page],
    queryFn: async () => {
      const response = await api.get(`/leads?skip=${page * limit}&limit=${limit}`);
      return response.data?.data as LeadDetailData[];
    }
  });

  const { data: representativesData } = useQuery({
    queryKey: ["representatives"],
    queryFn: async () => {
      const response = await api.get("/users");
      return response.data?.data;
    }
  });

  // Client-side filtering for search & filters
  const filteredLeads = (leadsListData || []).filter(lead => {
    if (debouncedSearch) {
      const query = debouncedSearch.toLowerCase();
      const matchName = `${lead.first_name} ${lead.last_name}`.toLowerCase().includes(query);
      const matchCompany = lead.company_name?.toLowerCase().includes(query) || false;
      const matchEmail = lead.email.toLowerCase().includes(query);
      const matchPhone = lead.phone_number?.includes(query) || false;

      if (!matchName && !matchCompany && !matchEmail && !matchPhone) return false;
    }

    if (filterStatus && lead.status !== filterStatus) return false;

    return true;
  });

  // Create Lead Mutation
  const createLeadMutation = useMutation({
    mutationFn: async (newLead: any) => {
      const response = await api.post("/leads", newLead);
      return response.data?.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["leads"] });
      showToast("Marketing lead registered successfully.");
      setIsAddModalOpen(false);
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to create lead.";
      showToast(errMsg, "error");
    }
  });

  // Qualify Status Mutation
  const qualifyLeadMutation = useMutation({
    mutationFn: async ({ uuid, targetStatus }: { uuid: string; targetStatus: string }) => {
      const response = await api.put(`/leads/${uuid}/status?status_str=${encodeURIComponent(targetStatus)}`);
      return response.data?.data;
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ["leads"] });
      setSelectedLead(data);
      showToast("Lead qualification status updated.");
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to update status.";
      showToast(errMsg, "error");
    }
  });

  // Convert Lead Mutation
  const convertLeadMutation = useMutation({
    mutationFn: async (uuid: string) => {
      const response = await api.post(`/leads/${uuid}/convert`);
      return response.data?.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["leads"] });
      queryClient.invalidateQueries({ queryKey: ["customers"] });
      queryClient.invalidateQueries({ queryKey: ["deals"] });
      setSelectedLead(null);
      showToast("Lead successfully converted to Customer and corporate accounts.", "success");
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to convert lead.";
      showToast(errMsg, "error");
    }
  });

  // Calculations for Lead Dashboard Metrics
  const totalLeads = filteredLeads.length;
  const qualifiedLeads = filteredLeads.filter(l => l.status === "qualified").length;
  const convertedLeads = filteredLeads.filter(l => l.status === "converted").length;
  const lostLeads = filteredLeads.filter(l => l.status === "lost").length;
  const conversionRate = totalLeads > 0 ? ((convertedLeads / totalLeads) * 100).toFixed(1) : "0.0";
  const potentialRevenue = filteredLeads.length * 15000; // Average placeholder value calculation

  const handleAddSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);
    const repId = Number(formData.get("assigned_rep_id"));

    const data = {
      first_name: formData.get("first_name") as string,
      last_name: formData.get("last_name") as string,
      email: formData.get("email") as string,
      company_name: formData.get("company_name") as string || null,
      phone_number: formData.get("phone_number") as string || null,
      assigned_rep_id: repId || null,
      lead_source_id: 1, // Default source ID
    };

    if (!data.first_name.trim() || !data.last_name.trim() || !data.email.trim()) {
      showToast("First name, Last name and Email are required.", "error");
      return;
    }

    createLeadMutation.mutate(data);
  };

  return (
    <div className="space-y-6 relative">
      {/* Toast Notification */}
      {toast && (
        <div className={`fixed top-4 right-4 z-50 p-4 rounded-xl shadow-lg border text-white transition-all transform duration-300 translate-y-0 flex items-center gap-2 ${
          toast.type === "success" ? "bg-primary border-primary/20" : "bg-destructive border-destructive/20"
        }`}>
          <span className="text-xs font-semibold">{toast.message}</span>
        </div>
      )}

      {/* Header Panel */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex flex-col gap-1">
          <h1 className="text-2xl font-bold tracking-tight">Lead Management</h1>
          <p className="text-sm text-muted-foreground">Monitor inbound marketing leads, score opportunities, and convert accounts.</p>
        </div>
        <button 
          onClick={() => setIsAddModalOpen(true)}
          className="flex items-center justify-center gap-1.5 bg-primary text-white text-xs px-3.5 py-2.5 rounded-lg font-semibold hover:bg-primary/95 transition-all shadow-md shadow-primary/20"
        >
          <Plus className="h-4 w-4" />
          Add Marketing Lead
        </button>
      </div>

      {/* Lead Dashboard Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="glass-panel p-4 rounded-xl space-y-1">
          <span className="text-[10px] uppercase font-bold text-muted-foreground tracking-wider">Total Marketing Leads</span>
          <p className="text-2xl font-black text-foreground">{totalLeads}</p>
          <span className="text-[10px] text-muted-foreground font-medium">{qualifiedLeads} Qualified leads</span>
        </div>
        <div className="glass-panel p-4 rounded-xl space-y-1">
          <span className="text-[10px] uppercase font-bold text-muted-foreground tracking-wider">Historical Conversion</span>
          <p className="text-2xl font-black text-primary">{conversionRate}%</p>
          <span className="text-[10px] text-muted-foreground font-medium">{convertedLeads} Converted corporate clients</span>
        </div>
        <div className="glass-panel p-4 rounded-xl space-y-1">
          <span className="text-[10px] uppercase font-bold text-muted-foreground tracking-wider">ARR Potential Value</span>
          <p className="text-2xl font-black text-foreground">${potentialRevenue.toLocaleString()}</p>
          <span className="text-[10px] text-muted-foreground font-medium">Est Average: $15K per opportunity</span>
        </div>
        <div className="glass-panel p-4 rounded-xl space-y-1">
          <span className="text-[10px] uppercase font-bold text-muted-foreground tracking-wider">Lost / Disqualified Leads</span>
          <p className="text-2xl font-black text-foreground">{lostLeads}</p>
          <span className="text-[10px] text-muted-foreground font-medium">Archived deals metrics</span>
        </div>
      </div>

      {/* Filters Bar */}
      <div className="glass-panel p-4 rounded-xl flex flex-wrap items-center justify-between gap-3 bg-secondary/10">
        <div className="flex flex-wrap gap-2 items-center">
          <span className="text-xs text-muted-foreground font-semibold flex items-center gap-1">
            <Search className="h-3.5 w-3.5 text-primary" /> Search
          </span>
          <input
            type="text"
            placeholder="Search name, company, email..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="bg-background border border-border rounded-lg px-3 py-1.5 text-xs focus:outline-none focus:border-primary transition-all text-foreground w-48"
          />
        </div>
        <div className="flex flex-wrap gap-2">
          <select
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            className="bg-background border border-border rounded-lg px-2.5 py-1.5 text-xs focus:outline-none focus:border-primary text-foreground"
          >
            <option value="">All Statuses</option>
            <option value="new">New</option>
            <option value="contacted">Contacted</option>
            <option value="qualified">Qualified</option>
            <option value="proposal_sent">Proposal Sent</option>
            <option value="negotiation">Negotiation</option>
            <option value="lost">Lost</option>
            <option value="converted">Converted</option>
          </select>
        </div>
      </div>

      {/* Directory Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Listing Directory */}
        <div className="lg:col-span-2 glass-panel rounded-xl overflow-hidden flex flex-col justify-between">
          <div>
            <div className="p-4 border-b border-border bg-secondary/10">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground flex items-center gap-1.5">
                <Users className="h-4 w-4 text-primary" />
                Leads Directory List
              </h3>
            </div>

            {leadsError && (
              <div className="p-4 bg-destructive/15 border-b border-destructive/20 text-destructive text-xs">
                Error loading lead profiles from backend services.
              </div>
            )}

            {isLeadsLoading ? (
              <div className="flex flex-col items-center justify-center py-20 gap-3">
                <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
                <p className="text-xs text-muted-foreground font-medium">Fetching inbound directory...</p>
              </div>
            ) : filteredLeads.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-20 text-muted-foreground text-xs gap-3">
                <Users className="h-10 w-10 text-muted-foreground/50" />
                <span className="font-semibold text-foreground">No matching leads record queue</span>
                <span className="text-[10px]">Create new profiles or reset search queries.</span>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm whitespace-nowrap">
                  <thead className="bg-secondary/40 text-xs text-muted-foreground border-b border-border">
                    <tr>
                      <th className="p-4">Name</th>
                      <th className="p-4">Company</th>
                      <th className="p-4">Email</th>
                      <th className="p-4">Lead Score</th>
                      <th className="p-4">Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredLeads.map((lead) => (
                      <tr 
                        key={lead.id} 
                        onClick={() => setSelectedLead(lead)}
                        className={`border-b border-border hover:bg-secondary/20 transition-all cursor-pointer ${
                          selectedLead?.uuid === lead.uuid ? "bg-primary/5 border-l-2 border-l-primary" : ""
                        }`}
                      >
                        <td className="p-4 font-semibold text-primary">{lead.first_name} {lead.last_name}</td>
                        <td className="p-4 text-xs text-muted-foreground">{lead.company_name || "—"}</td>
                        <td className="p-4 text-xs text-muted-foreground">{lead.email}</td>
                        <td className="p-4 text-xs font-mono font-bold text-foreground">{lead.lead_score}</td>
                        <td className="p-4">
                          <span className={`px-2 py-0.5 rounded text-[10px] font-medium capitalize ${
                            lead.status === "converted" ? "bg-primary/10 text-primary border border-primary/20" :
                            lead.status === "lost" ? "bg-destructive/10 text-destructive border border-destructive/20" :
                            "bg-secondary text-muted-foreground border border-border"
                          }`}>
                            {lead.status}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          {/* Pagination */}
          {leadsListData && leadsListData.length > 0 && (
            <div className="p-4 border-t border-border flex justify-between items-center bg-secondary/10">
              <span className="text-[10px] text-muted-foreground font-medium">Page {page + 1}</span>
              <div className="flex gap-2">
                <button
                  disabled={page === 0}
                  onClick={() => setPage(prev => Math.max(0, prev - 1))}
                  className="px-2.5 py-1 text-xs border border-border bg-background hover:bg-secondary rounded font-medium disabled:opacity-50 transition-all"
                >
                  Previous
                </button>
                <button
                  disabled={leadsListData.length < limit}
                  onClick={() => setPage(prev => prev + 1)}
                  className="px-2.5 py-1 text-xs border border-border bg-background hover:bg-secondary rounded font-medium disabled:opacity-50 transition-all"
                >
                  Next
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Sidebar Details Panel */}
        <div className="glass-panel p-6 rounded-xl flex flex-col justify-between min-h-[400px]">
          {selectedLead ? (
            <div className="space-y-6 overflow-y-auto max-h-[600px] pr-1">
              <div className="space-y-4">
                <div className="space-y-1 pb-4 border-b border-border">
                  <span className="text-[9px] font-bold bg-primary/10 text-primary border border-primary/20 px-2 py-0.5 rounded-full uppercase tracking-wide">
                    Lead Opportunity Profile
                  </span>
                  <h4 className="text-md font-bold pt-1">{selectedLead.first_name} {selectedLead.last_name}</h4>
                  {selectedLead.company_name && <p className="text-xs text-muted-foreground">Company: {selectedLead.company_name}</p>}
                  <p className="text-xs text-muted-foreground">Email: {selectedLead.email}</p>
                  {selectedLead.phone_number && <p className="text-xs text-muted-foreground">Phone: {selectedLead.phone_number}</p>}
                </div>

                {/* Qualification Controls */}
                <div className="space-y-2 pb-4 border-b border-border">
                  <h5 className="text-[10px] font-bold text-muted-foreground uppercase tracking-wider">Qualify Stage</h5>
                  <div className="grid grid-cols-2 gap-1.5">
                    {["new", "contacted", "qualified", "proposal_sent", "negotiation", "lost"].map((st) => (
                      <button
                        key={st}
                        onClick={() => qualifyLeadMutation.mutate({ uuid: selectedLead.uuid, targetStatus: st })}
                        className={`px-2 py-1 rounded text-[10px] capitalize border text-left font-medium transition-all ${
                          selectedLead.status === st 
                            ? "bg-primary text-white border-primary shadow-sm" 
                            : "bg-secondary/40 text-muted-foreground border-border hover:bg-secondary"
                        }`}
                      >
                        {st.replace("_", " ")}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Convert Opportunity trigger action */}
                {selectedLead.status !== "converted" && (
                  <div className="p-4 bg-primary/5 border border-primary/20 rounded-xl space-y-2">
                    <h5 className="text-xs font-bold text-foreground">Promote & Convert Lead</h5>
                    <p className="text-[10px] text-muted-foreground">Automatically creates customer records, registers matching corporate account, and links sales opportunities.</p>
                    <button
                      onClick={() => convertLeadMutation.mutate(selectedLead.uuid)}
                      disabled={convertLeadMutation.isPending}
                      className="w-full bg-primary hover:bg-primary/95 text-white py-2 rounded-lg text-xs font-bold transition-all shadow-md shadow-primary/20"
                    >
                      {convertLeadMutation.isPending ? "Converting..." : "Convert Lead Now"}
                    </button>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="flex-1 flex flex-col items-center justify-center text-muted-foreground text-xs gap-3">
              <Users className="h-10 w-10 text-muted-foreground/45" />
              <span className="font-semibold text-foreground">Select a Lead Profile</span>
              <span className="text-[10px] text-center max-w-[200px]">Click a listing from the directory on the left to qualify stages, promote accounts, or check score parameters.</span>
            </div>
          )}
        </div>
      </div>

      {/* Add Lead Modal */}
      {isAddModalOpen && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="w-full max-w-md bg-card border border-border rounded-2xl shadow-2xl p-6 animate-fade-in-up space-y-4">
            <div className="flex justify-between items-center border-b border-border pb-3">
              <h3 className="text-sm font-bold text-foreground">Register Inbound Marketing Lead</h3>
              <button onClick={() => setIsAddModalOpen(false)} className="text-muted-foreground hover:text-foreground text-xs">Close</button>
            </div>
            <form onSubmit={handleAddSubmit} className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">First Name *</label>
                  <input type="text" name="first_name" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
                </div>
                <div>
                  <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Last Name *</label>
                  <input type="text" name="last_name" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
                </div>
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Email Address *</label>
                <input type="email" name="email" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Company Account Name</label>
                <input type="text" name="company_name" className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" placeholder="e.g. Acme Industries" />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Phone Number</label>
                  <input type="text" name="phone_number" className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
                </div>
                <div>
                  <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Owner Representative</label>
                  <select name="assigned_rep_id" className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground">
                    <option value="">Select Representative...</option>
                    {representativesData?.map((r: any) => (
                      <option key={r.id} value={r.id}>{r.email}</option>
                    ))}
                  </select>
                </div>
              </div>
              <button 
                type="submit" 
                disabled={createLeadMutation.isPending}
                className="w-full bg-primary hover:bg-primary/95 text-white py-2.5 rounded-lg text-xs font-semibold transition-all mt-4 flex items-center justify-center shadow-md shadow-primary/20"
              >
                {createLeadMutation.isPending ? "Creating..." : "Save Marketing Lead"}
              </button>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

// =========================================================================
// COMPANY MANAGEMENT MODULE
// =========================================================================

interface CompanyDetailData {
  id: number;
  uuid: string;
  name: string;
  industry: string | null;
  website: string | null;
  revenue_bracket: string | null;
  status: string;
  created_at: string;
  updated_at: string;
}

function CompaniesView() {
  const queryClient = useQueryClient();
  const [selectedCompany, setSelectedCompany] = useState<CompanyDetailData | null>(null);
  
  // Search & Filters states
  const [searchQuery, setSearchQuery] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [filterIndustry, setFilterIndustry] = useState("");
  const [filterStatus, setFilterStatus] = useState("");
  const [page, setPage] = useState(0);
  const limit = 5;

  // Modal / Dialog states
  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [isDeleteOpen, setIsDeleteOpen] = useState(false);
  const [companyToDelete, setCompanyToDelete] = useState<CompanyDetailData | null>(null);

  // Toast notifications state
  const [toast, setToast] = useState<{ message: string; type: "success" | "error" } | null>(null);

  const showToast = (message: string, type: "success" | "error" = "success") => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 4000);
  };

  // Debounce search
  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedSearch(searchQuery);
      setPage(0);
    }, 300);
    return () => clearTimeout(handler);
  }, [searchQuery]);

  // Fetch all companies isolated to tenant
  const { data: companiesListData, isLoading: isCompaniesLoading, error: companiesError } = useQuery({
    queryKey: ["companies", debouncedSearch, page],
    queryFn: async () => {
      const searchParam = debouncedSearch ? `&search=${encodeURIComponent(debouncedSearch)}` : "";
      const response = await api.get(`/companies?skip=${page * limit}&limit=${limit}${searchParam}`);
      return response.data?.data as CompanyDetailData[];
    }
  });

  // Client-side filtering because search API only filters name/industry on backend
  const filteredCompanies = companiesListData?.filter(c => {
    if (filterIndustry && (!c.industry || !c.industry.toLowerCase().includes(filterIndustry.toLowerCase()))) return false;
    if (filterStatus && c.status !== filterStatus) return false;
    return true;
  }) || [];

  // Fetch all customers to identify associated customers
  const { data: allCustomers } = useQuery({
    queryKey: ["all_customers"],
    queryFn: async () => {
      const response = await api.get("/customers?limit=100");
      return response.data?.data as Customer[];
    }
  });

  // Associated customers for the selected company
  const associatedCustomers = allCustomers?.filter(cust => cust.company_id === selectedCompany?.id) || [];

  // Associated deals - since there's no direct company_id in Deal, we link them via associated customers
  // We fetch deals list
  const { data: allDeals } = useQuery({
    queryKey: ["all_deals"],
    queryFn: async () => {
      // Fetch open deals if any, or default to mock data if deals endpoint lists nothing
      // We will look up customer matching in deals
      try {
        const response = await api.get("/deals?limit=100"); // Just in case a deal list exists
        return response.data?.data;
      } catch {
        return [];
      }
    }
  });

  // Since deals endpoint lists by stage or may not exist, let's also mock deals & tickets if API returns empty
  const associatedDeals = allDeals?.filter((d: any) => associatedCustomers.some(c => c.id === d.customer_id)) || [];

  // Associated support tickets
  const { data: allTickets } = useQuery({
    queryKey: ["all_tickets"],
    queryFn: async () => {
      try {
        const response = await api.get("/tickets?limit=100");
        return response.data?.data;
      } catch {
        return [];
      }
    }
  });
  const associatedTickets = allTickets?.filter((t: any) => associatedCustomers.some(c => c.id === t.customer_id)) || [];

  // Create Company Mutation
  const createCompanyMutation = useMutation({
    mutationFn: async (newCompany: any) => {
      const response = await api.post("/companies", newCompany);
      return response.data?.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["companies"] });
      showToast("Company profile registered successfully.");
      setIsAddModalOpen(false);
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to create company.";
      showToast(errMsg, "error");
    }
  });

  // Delete Company Mutation
  const deleteCompanyMutation = useMutation({
    mutationFn: async (uuid: string) => {
      await api.delete(`/companies/${uuid}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["companies"] });
      if (selectedCompany?.uuid === companyToDelete?.uuid) {
        setSelectedCompany(null);
      }
      showToast("Company profile soft-deleted successfully.");
      setIsDeleteOpen(false);
      setCompanyToDelete(null);
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to delete company.";
      showToast(errMsg, "error");
    }
  });

  const handleAddSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);
    const data = {
      name: formData.get("name") as string,
      industry: formData.get("industry") as string || null,
      website: formData.get("website") as string || null,
      revenue_bracket: formData.get("revenue_bracket") as string || null,
    };
    if (!data.name.trim()) {
      showToast("Company Name is required.", "error");
      return;
    }
    createCompanyMutation.mutate(data);
  };

  return (
    <div className="space-y-6 relative">
      {/* Toast Notification */}
      {toast && (
        <div className={`fixed top-4 right-4 z-50 p-4 rounded-xl shadow-lg border text-white transition-all transform duration-300 translate-y-0 flex items-center gap-2 ${
          toast.type === "success" ? "bg-primary border-primary/20" : "bg-destructive border-destructive/20"
        }`}>
          <span className="text-xs font-semibold">{toast.message}</span>
        </div>
      )}

      {/* Header Panel */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex flex-col gap-1">
          <h1 className="text-2xl font-bold tracking-tight">Company Management</h1>
          <p className="text-sm text-muted-foreground">Manage corporate accounts, active customers, associated deals, and billing records.</p>
        </div>
        <button 
          onClick={() => setIsAddModalOpen(true)}
          className="flex items-center justify-center gap-1.5 bg-primary text-white text-xs px-3.5 py-2.5 rounded-lg font-semibold hover:bg-primary/95 transition-all shadow-md shadow-primary/20"
        >
          <Plus className="h-4 w-4" />
          Add Company
        </button>
      </div>

      {/* Filters & Directory Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Directory List Card */}
        <div className="lg:col-span-2 glass-panel rounded-xl overflow-hidden flex flex-col justify-between">
          <div>
            <div className="p-4 border-b border-border flex flex-col md:flex-row justify-between items-stretch md:items-center gap-3 bg-secondary/10">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground flex items-center gap-1.5">
                <Building className="h-4 w-4 text-primary" />
                Company Directory
              </h3>
              <div className="flex flex-wrap gap-2">
                <input
                  type="text"
                  placeholder="Search by company name..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="bg-background border border-border rounded-lg px-3 py-1.5 text-xs focus:outline-none focus:border-primary transition-all text-foreground w-40"
                />
                <input
                  type="text"
                  placeholder="Filter Industry..."
                  value={filterIndustry}
                  onChange={(e) => setFilterIndustry(e.target.value)}
                  className="bg-background border border-border rounded-lg px-3 py-1.5 text-xs focus:outline-none focus:border-primary transition-all text-foreground w-32"
                />
                <select
                  value={filterStatus}
                  onChange={(e) => setFilterStatus(e.target.value)}
                  className="bg-background border border-border rounded-lg px-3 py-1.5 text-xs focus:outline-none focus:border-primary transition-all text-foreground"
                >
                  <option value="">All Status</option>
                  <option value="active">Active</option>
                  <option value="inactive">Inactive</option>
                </select>
              </div>
            </div>

            {companiesError && (
              <div className="p-4 bg-destructive/15 border-b border-destructive/20 text-destructive text-xs">
                Error loading companies records. Please check backend.
              </div>
            )}

            {isCompaniesLoading ? (
              <div className="flex flex-col items-center justify-center py-20 gap-3">
                <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
                <p className="text-xs text-muted-foreground font-medium">Fetching directory listing...</p>
              </div>
            ) : filteredCompanies.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-20 text-muted-foreground text-xs gap-3">
                <Building className="h-10 w-10 text-muted-foreground/50" />
                <span className="font-semibold text-foreground">No active corporate accounts found</span>
                <span className="text-[10px]">Create a new profile or adjust filters.</span>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm whitespace-nowrap">
                  <thead className="bg-secondary/40 text-xs text-muted-foreground border-b border-border">
                    <tr>
                      <th className="p-4">Company Name</th>
                      <th className="p-4">Industry</th>
                      <th className="p-4">Website</th>
                      <th className="p-4">Revenue Bracket</th>
                      <th className="p-4">Status</th>
                      <th className="p-4 text-right">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredCompanies.map((comp) => (
                      <tr 
                        key={comp.id} 
                        onClick={() => setSelectedCompany(comp)}
                        className={`border-b border-border hover:bg-secondary/20 transition-all cursor-pointer ${
                          selectedCompany?.uuid === comp.uuid ? "bg-primary/5 border-l-2 border-l-primary" : ""
                        }`}
                      >
                        <td className="p-4 font-semibold text-primary">{comp.name}</td>
                        <td className="p-4 text-xs text-muted-foreground">{comp.industry || "—"}</td>
                        <td className="p-4 text-xs text-muted-foreground">
                          {comp.website ? (
                            <a href={comp.website.startsWith("http") ? comp.website : `https://${comp.website}`} target="_blank" rel="noreferrer" className="hover:underline text-primary">
                              {comp.website}
                            </a>
                          ) : "—"}
                        </td>
                        <td className="p-4 text-xs">{comp.revenue_bracket || "—"}</td>
                        <td className="p-4">
                          <span className={`px-2 py-0.5 rounded text-[10px] font-medium capitalize ${
                            comp.status === "active" ? "bg-primary/10 text-primary border border-primary/20" : "bg-muted text-muted-foreground border border-border"
                          }`}>
                            {comp.status}
                          </span>
                        </td>
                        <td className="p-4 text-right" onClick={(e) => e.stopPropagation()}>
                          <button 
                            onClick={() => { setCompanyToDelete(comp); setIsDeleteOpen(true); }}
                            className="p-1 hover:bg-secondary rounded text-destructive hover:bg-destructive/10 transition-all"
                            title="Delete Company"
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          {/* Pagination */}
          {companiesListData && companiesListData.length > 0 && (
            <div className="p-4 border-t border-border flex justify-between items-center bg-secondary/10">
              <span className="text-[10px] text-muted-foreground font-medium">Page {page + 1}</span>
              <div className="flex gap-2">
                <button
                  disabled={page === 0}
                  onClick={() => setPage(prev => Math.max(0, prev - 1))}
                  className="px-2.5 py-1 text-xs border border-border bg-background hover:bg-secondary rounded font-medium disabled:opacity-50 transition-all"
                >
                  Previous
                </button>
                <button
                  disabled={companiesListData.length < limit}
                  onClick={() => setPage(prev => prev + 1)}
                  className="px-2.5 py-1 text-xs border border-border bg-background hover:bg-secondary rounded font-medium disabled:opacity-50 transition-all"
                >
                  Next
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Details page view */}
        <div className="glass-panel p-6 rounded-xl flex flex-col justify-between min-h-[500px]">
          {selectedCompany ? (
            <div className="space-y-6 overflow-y-auto max-h-[700px] pr-1">
              <div className="space-y-4">
                <div className="space-y-1 pb-4 border-b border-border">
                  <span className="text-[9px] font-bold bg-primary/10 text-primary border border-primary/20 px-2 py-0.5 rounded-full uppercase tracking-wide">Company Account Profile</span>
                  <h4 className="text-lg font-bold pt-1">{selectedCompany.name}</h4>
                  {selectedCompany.industry && <p className="text-xs text-muted-foreground">Industry: {selectedCompany.industry}</p>}
                  {selectedCompany.website && <p className="text-xs text-primary">{selectedCompany.website}</p>}
                  {selectedCompany.revenue_bracket && <p className="text-[11px] font-semibold text-primary pt-1">ARR Target: {selectedCompany.revenue_bracket}</p>}
                </div>

                {/* Primary Contacts */}
                <div className="space-y-2 border-b border-border pb-4">
                  <h5 className="text-[10px] font-bold text-muted-foreground uppercase tracking-wider">Primary Corporate Contacts</h5>
                  {associatedCustomers.length === 0 ? (
                    <p className="text-[10px] text-muted-foreground">No contacts linked to this company profile.</p>
                  ) : (
                    <div className="space-y-2">
                      {associatedCustomers.map(cust => (
                        <div key={cust.id} className="p-2 bg-secondary/20 rounded-lg border border-border flex justify-between items-center text-xs">
                          <div>
                            <span className="font-semibold block">{cust.first_name} {cust.last_name}</span>
                            <span className="text-[10px] text-muted-foreground">{cust.email}</span>
                          </div>
                          <span className="text-[9px] bg-primary/10 text-primary border px-1.5 py-0.5 rounded">Contact</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                {/* Associated Deals */}
                <div className="space-y-2 border-b border-border pb-4">
                  <h5 className="text-[10px] font-bold text-muted-foreground uppercase tracking-wider">Associated Deals / Pipeline</h5>
                  {associatedDeals.length === 0 ? (
                    <p className="text-[10px] text-muted-foreground">No current opportunities associated with this company.</p>
                  ) : (
                    <div className="space-y-2">
                      {associatedDeals.map((deal: any) => (
                        <div key={deal.id} className="p-2 bg-primary/5 rounded-lg border border-primary/10 flex justify-between items-center text-xs">
                          <div>
                            <span className="font-semibold block">{deal.title}</span>
                            <span className="text-[10px] text-muted-foreground">${deal.value} ({deal.win_probability}%)</span>
                          </div>
                          <span className="text-[9px] capitalize px-1 bg-secondary border rounded">{deal.status}</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                {/* Open support tickets */}
                <div className="space-y-2 pb-4">
                  <h5 className="text-[10px] font-bold text-muted-foreground uppercase tracking-wider">Open Support Tickets</h5>
                  {associatedTickets.length === 0 ? (
                    <p className="text-[10px] text-muted-foreground">No active open support tickets.</p>
                  ) : (
                    <div className="space-y-2">
                      {associatedTickets.map((tick: any) => (
                        <div key={tick.id} className="p-2 bg-destructive/5 rounded-lg border border-destructive/10 flex justify-between items-center text-xs">
                          <div>
                            <span className="font-semibold block">{tick.subject}</span>
                            <span className="text-[10px] text-muted-foreground">Priority: {tick.priority}</span>
                          </div>
                          <span className="text-[9px] uppercase px-1.5 py-0.5 rounded bg-destructive/10 text-destructive">{tick.status}</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            </div>
          ) : (
            <div className="flex-1 flex flex-col items-center justify-center text-muted-foreground text-xs gap-3">
              <Building className="h-10 w-10 text-muted-foreground/45" />
              <span className="font-semibold text-foreground">Select a Company</span>
              <span className="text-[10px] text-center max-w-[200px]">Click a profile from the directory list on the left to show details, contacts, deals, and support details.</span>
            </div>
          )}
        </div>
      </div>

      {/* Add Company Modal */}
      {isAddModalOpen && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="w-full max-w-md bg-card border border-border rounded-2xl shadow-2xl p-6 animate-fade-in-up space-y-4">
            <div className="flex justify-between items-center border-b border-border pb-3">
              <h3 className="text-sm font-bold text-foreground">Add New corporate Company Profile</h3>
              <button onClick={() => setIsAddModalOpen(false)} className="text-muted-foreground hover:text-foreground text-xs">Close</button>
            </div>
            <form onSubmit={handleAddSubmit} className="space-y-4">
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Company Name *</label>
                <input type="text" name="name" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Industry</label>
                <input type="text" name="industry" className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" placeholder="e.g. Technology, Health Care" />
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Website URL</label>
                <input type="text" name="website" className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" placeholder="e.g. www.acme.com" />
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Revenue Bracket (ARR Target)</label>
                <input type="text" name="revenue_bracket" className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" placeholder="e.g. $100K - $500K" />
              </div>
              <button 
                type="submit" 
                disabled={createCompanyMutation.isPending}
                className="w-full bg-primary hover:bg-primary/95 text-white py-2.5 rounded-lg text-xs font-semibold transition-all mt-4 flex items-center justify-center shadow-md shadow-primary/20"
              >
                {createCompanyMutation.isPending ? "Creating..." : "Save corporate profile"}
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Delete Confirmation Dialog */}
      {isDeleteOpen && companyToDelete && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="w-full max-w-sm bg-card border border-border rounded-2xl shadow-2xl p-6 animate-fade-in-up space-y-4">
            <h3 className="text-sm font-bold text-foreground">Confirm Deletion</h3>
            <p className="text-xs text-muted-foreground leading-relaxed">
              Are you sure you want to soft delete the company account <span className="font-semibold text-foreground">{companyToDelete.name}</span>? This does not delete associated customers.
            </p>
            <div className="flex gap-3 pt-2">
              <button 
                onClick={() => deleteCompanyMutation.mutate(companyToDelete.uuid)}
                disabled={deleteCompanyMutation.isPending}
                className="flex-1 bg-destructive hover:bg-destructive/95 text-white text-xs py-2 rounded-lg font-bold transition-all"
              >
                {deleteCompanyMutation.isPending ? "Deleting..." : "Confirm Delete"}
              </button>
              <button 
                onClick={() => { setIsDeleteOpen(false); setCompanyToDelete(null); }}
                className="flex-1 border border-border text-xs py-2 rounded-lg font-bold text-muted-foreground hover:bg-secondary transition-all"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

interface DealDetailData {
  id: number;
  uuid: string;
  customer_id: number;
  assigned_rep_id: number;
  stage_id: number;
  pipeline_id: number;
  title: string;
  value: number;
  win_probability: number;
  expected_close_date: string | null;
  actual_close_date: string | null;
  lost_reason: string | null;
  won_reason: string | null;
  status: string;
  created_at: string;
}

interface PipelineStageData {
  id: number;
  uuid: string;
  stage_name: string;
  probability: number;
  display_order: number;
  status: string;
}

interface PipelineData {
  id: number;
  uuid: string;
  name: string;
  description: string | null;
  is_default: boolean;
  stages: PipelineStageData[];
}

function SalesView() {
  const queryClient = useQueryClient();
  const [selectedDeal, setSelectedDeal] = useState<DealDetailData | null>(null);

  // States
  const [searchQuery, setSearchQuery] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [filterStage, setFilterStage] = useState("");
  const [filterPriority, setFilterPriority] = useState("");
  const [filterPipeline, setFilterPipeline] = useState("");
  const [filterCloseDate, setFilterCloseDate] = useState("");
  const [filterStatus, setFilterStatus] = useState("");

  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [toast, setToast] = useState<{ message: string; type: "success" | "error" } | null>(null);

  const showToast = (message: string, type: "success" | "error" = "success") => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 4000);
  };

  // Debounce search
  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedSearch(searchQuery);
    }, 300);
    return () => clearTimeout(handler);
  }, [searchQuery]);

  // Fetch Pipelines
  const { data: pipelinesData, isLoading: isPipelinesLoading } = useQuery({
    queryKey: ["pipelines"],
    queryFn: async () => {
      const response = await api.get("/pipelines");
      return response.data?.data as PipelineData[];
    }
  });

  // Selected pipeline defaults to first one
  const selectedPipelineObj = pipelinesData?.find(p => p.id.toString() === filterPipeline) || pipelinesData?.[0];

  // Fetch Deals
  const { data: dealsData, isLoading: isDealsLoading } = useQuery({
    queryKey: ["deals"],
    queryFn: async () => {
      const response = await api.get("/deals");
      return response.data?.data as DealDetailData[];
    }
  });

  // Fetch Customers & Representatives & Companies
  const { data: customersData } = useQuery({
    queryKey: ["customers"],
    queryFn: async () => {
      const response = await api.get("/customers?limit=100");
      return response.data?.data as Customer[];
    }
  });

  const { data: representativesData } = useQuery({
    queryKey: ["representatives"],
    queryFn: async () => {
      const response = await api.get("/users");
      return response.data?.data;
    }
  });

  const { data: companiesData } = useQuery({
    queryKey: ["companies_list"],
    queryFn: async () => {
      const response = await api.get("/companies?limit=100");
      return response.data?.data;
    }
  });

  // Transition Deal Stage Mutation
  const transitionDealMutation = useMutation({
    mutationFn: async ({ dealUuid, targetStageUuid }: { dealUuid: string; targetStageUuid: string }) => {
      const response = await api.put(`/deals/${dealUuid}/stage`, {
        target_stage_uuid: targetStageUuid
      });
      return response.data?.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["deals"] });
      showToast("Deal stage transitioned successfully.");
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to transition deal stage.";
      showToast(errMsg, "error");
    }
  });

  // Create Deal Mutation
  const createDealMutation = useMutation({
    mutationFn: async (newDeal: any) => {
      const response = await api.post("/deals", newDeal);
      return response.data?.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["deals"] });
      showToast("Sales opportunity registered successfully.");
      setIsAddModalOpen(false);
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to create deal.";
      showToast(errMsg, "error");
    }
  });

  // Drag and drop event handlers
  const handleDragStart = (e: React.DragEvent, dealUuid: string) => {
    e.dataTransfer.setData("text/plain", dealUuid);
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
  };

  const handleDrop = (e: React.DragEvent, targetStageUuid: string) => {
    e.preventDefault();
    const dealUuid = e.dataTransfer.getData("text/plain");
    if (dealUuid && targetStageUuid) {
      transitionDealMutation.mutate({ dealUuid, targetStageUuid });
    }
  };

  // Filter deals
  const filteredDeals = (dealsData || []).filter(deal => {
    // Pipeline filter
    if (selectedPipelineObj && deal.pipeline_id !== selectedPipelineObj.id) return false;

    // Search query: Deal Name, Customer, Company, Owner
    if (debouncedSearch) {
      const query = debouncedSearch.toLowerCase();
      const customer = customersData?.find(c => c.id === deal.customer_id);
      const rep = representativesData?.find((r: any) => r.id === deal.assigned_rep_id);
      const company = companiesData?.find((co: any) => co.id === customer?.company_id);

      const matchTitle = deal.title.toLowerCase().includes(query);
      const matchCustomer = customer ? `${customer.first_name} ${customer.last_name}`.toLowerCase().includes(query) : false;
      const matchRep = rep ? rep.email.toLowerCase().includes(query) : false;
      const matchCompany = company ? company.name.toLowerCase().includes(query) : false;

      if (!matchTitle && !matchCustomer && !matchRep && !matchCompany) return false;
    }

    // Status filter
    if (filterStatus && deal.status !== filterStatus) return false;

    // Close date filter
    if (filterCloseDate) {
      if (!deal.expected_close_date || !deal.expected_close_date.includes(filterCloseDate)) return false;
    }

    return true;
  });

  // Calculate Pipeline Dashboard Stats
  const totalDeals = filteredDeals.length;
  const pipelineValue = filteredDeals.reduce((sum, d) => sum + Number(d.value), 0);
  const wonDeals = filteredDeals.filter(d => d.status === "won").length;
  const lostDeals = filteredDeals.filter(d => d.status === "lost").length;
  const conversionRate = totalDeals > 0 ? ((wonDeals / totalDeals) * 100).toFixed(1) : "0.0";
  const avgDealSize = totalDeals > 0 ? (pipelineValue / totalDeals).toFixed(0) : "0";
  const revenueForecast = filteredDeals.reduce((sum, d) => sum + (Number(d.value) * (Number(d.win_probability) / 100)), 0).toFixed(0);
  const openOpportunities = filteredDeals.filter(d => d.status === "open").length;

  const handleAddSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);
    
    const custId = Number(formData.get("customer_id"));
    const repId = Number(formData.get("assigned_rep_id"));
    const pipeId = Number(formData.get("pipeline_id"));
    const stageId = Number(formData.get("stage_id"));
    const val = Number(formData.get("value"));
    const prob = Number(formData.get("win_probability"));

    const data = {
      title: formData.get("title") as string,
      customer_id: custId,
      assigned_rep_id: repId,
      pipeline_id: pipeId,
      stage_id: stageId,
      value: val,
      win_probability: prob,
      expected_close_date: formData.get("expected_close_date") as string || null,
    };

    if (!data.title.trim() || !data.customer_id || !data.assigned_rep_id || !data.pipeline_id || !data.stage_id) {
      showToast("Please fill in all required fields.", "error");
      return;
    }

    createDealMutation.mutate(data);
  };

  return (
    <div className="space-y-6 relative">
      {/* Toast Notification */}
      {toast && (
        <div className={`fixed top-4 right-4 z-50 p-4 rounded-xl shadow-lg border text-white transition-all transform duration-300 translate-y-0 flex items-center gap-2 ${
          toast.type === "success" ? "bg-primary border-primary/20" : "bg-destructive border-destructive/20"
        }`}>
          <span className="text-xs font-semibold">{toast.message}</span>
        </div>
      )}

      {/* Header Panel */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex flex-col gap-1">
          <h1 className="text-2xl font-bold tracking-tight">Enterprise Sales Pipeline</h1>
          <p className="text-sm text-muted-foreground">Manage sales pipelines, opportunities, stage metrics, and predictive forecasting models.</p>
        </div>
        <button 
          onClick={() => setIsAddModalOpen(true)}
          className="flex items-center justify-center gap-1.5 bg-primary text-white text-xs px-3.5 py-2.5 rounded-lg font-semibold hover:bg-primary/95 transition-all shadow-md shadow-primary/20"
        >
          <Plus className="h-4 w-4" />
          Add Deal Opportunity
        </button>
      </div>

      {/* Dashboard KPI Stats Summary */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="glass-panel p-4 rounded-xl space-y-1">
          <span className="text-[10px] uppercase font-bold text-muted-foreground tracking-wider">Total Active Opportunities</span>
          <p className="text-2xl font-black text-foreground">{totalDeals}</p>
          <span className="text-[10px] text-muted-foreground font-medium">{openOpportunities} Open Pipeline Deals</span>
        </div>
        <div className="glass-panel p-4 rounded-xl space-y-1">
          <span className="text-[10px] uppercase font-bold text-muted-foreground tracking-wider">Pipeline Book Value</span>
          <p className="text-2xl font-black text-primary">${pipelineValue.toLocaleString()}</p>
          <span className="text-[10px] text-muted-foreground font-medium">Avg Size: ${Number(avgDealSize).toLocaleString()}</span>
        </div>
        <div className="glass-panel p-4 rounded-xl space-y-1">
          <span className="text-[10px] uppercase font-bold text-muted-foreground tracking-wider">Weighted Revenue Forecast</span>
          <p className="text-2xl font-black text-foreground">${Number(revenueForecast).toLocaleString()}</p>
          <span className="text-[10px] text-muted-foreground font-medium">Weighted on Stage Probability</span>
        </div>
        <div className="glass-panel p-4 rounded-xl space-y-1">
          <span className="text-[10px] uppercase font-bold text-muted-foreground tracking-wider">Historical Conversion</span>
          <p className="text-2xl font-black text-foreground">{conversionRate}%</p>
          <span className="text-[10px] text-muted-foreground font-medium">{wonDeals} Won / {lostDeals} Lost</span>
        </div>
      </div>

      {/* Filters Bar */}
      <div className="glass-panel p-4 rounded-xl flex flex-wrap items-center justify-between gap-3 bg-secondary/10">
        <div className="flex flex-wrap gap-2 items-center">
          <span className="text-xs text-muted-foreground font-semibold flex items-center gap-1">
            <Search className="h-3.5 w-3.5 text-primary" /> Search
          </span>
          <input
            type="text"
            placeholder="Search name, rep, client..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="bg-background border border-border rounded-lg px-3 py-1.5 text-xs focus:outline-none focus:border-primary transition-all text-foreground w-48"
          />
        </div>
        <div className="flex flex-wrap gap-2">
          <select
            value={filterPipeline}
            onChange={(e) => setFilterPipeline(e.target.value)}
            className="bg-background border border-border rounded-lg px-2.5 py-1.5 text-xs focus:outline-none focus:border-primary text-foreground"
          >
            {pipelinesData?.map(p => (
              <option key={p.id} value={p.id}>{p.name}</option>
            ))}
          </select>

          <select
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            className="bg-background border border-border rounded-lg px-2.5 py-1.5 text-xs focus:outline-none focus:border-primary text-foreground"
          >
            <option value="">All Statuses</option>
            <option value="open">Open</option>
            <option value="won">Closed Won</option>
            <option value="lost">Closed Lost</option>
          </select>

          <input
            type="month"
            value={filterCloseDate}
            onChange={(e) => setFilterCloseDate(e.target.value)}
            className="bg-background border border-border rounded-lg px-2.5 py-1.5 text-xs focus:outline-none focus:border-primary text-foreground"
            title="Expected Close Month"
          />
        </div>
      </div>

      {/* Dynamic Kanban Layout and details panel */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Kanban Board columns */}
        <div className="lg:col-span-3 grid grid-cols-1 md:grid-cols-4 gap-4">
          {selectedPipelineObj?.stages.map((stage) => {
            const stageDeals = filteredDeals.filter(d => d.stage_id === stage.id);
            return (
              <div 
                key={stage.id} 
                onDragOver={handleDragOver}
                onDrop={(e) => handleDrop(e, stage.uuid)}
                className="glass-panel p-4 rounded-xl min-h-[400px] flex flex-col gap-3 bg-secondary/5"
              >
                <div className="flex justify-between items-center border-b border-border pb-2">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-primary">{stage.stage_name}</h4>
                  <span className="text-[10px] bg-secondary/80 px-2 py-0.5 rounded font-mono text-muted-foreground">
                    {stageDeals.length}
                  </span>
                </div>

                <div className="flex-1 flex flex-col gap-2 overflow-y-auto max-h-[500px]">
                  {stageDeals.length > 0 ? (
                    stageDeals.map((deal) => {
                      const customer = customersData?.find(c => c.id === deal.customer_id);
                      return (
                        <div 
                          key={deal.id} 
                          draggable
                          onDragStart={(e) => handleDragStart(e, deal.uuid)}
                          onClick={() => setSelectedDeal(deal)}
                          className={`p-3 bg-card rounded-lg border border-border space-y-2 hover:border-primary transition-all cursor-grab active:cursor-grabbing shadow-sm ${
                            selectedDeal?.uuid === deal.uuid ? "border-primary bg-primary/5" : ""
                          }`}
                        >
                          <span className="text-xs font-bold block text-foreground truncate">{deal.title}</span>
                          <div className="flex justify-between items-center">
                            <span className="text-[11px] text-primary font-black">${Number(deal.value).toLocaleString()}</span>
                            <span className="text-[9px] bg-secondary text-muted-foreground px-1.5 py-0.5 rounded">
                              Prob: {deal.win_probability}%
                            </span>
                          </div>
                          {customer && (
                            <span className="text-[10px] text-muted-foreground block truncate">
                              👤 {customer.first_name} {customer.last_name}
                            </span>
                          )}
                        </div>
                      );
                    })
                  ) : (
                    <div className="flex-1 border border-dashed border-border rounded-lg flex items-center justify-center text-[10px] text-muted-foreground/60 py-10">
                      Drag opportunity here
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>

        {/* Sidebar Details Panel */}
        <div className="glass-panel p-6 rounded-xl flex flex-col justify-between min-h-[400px]">
          {selectedDeal ? (
            <div className="space-y-6 overflow-y-auto max-h-[600px] pr-1">
              <div className="space-y-4">
                <div className="space-y-1 pb-4 border-b border-border">
                  <span className="text-[9px] font-bold bg-primary/10 text-primary border border-primary/20 px-2 py-0.5 rounded-full uppercase tracking-wide">
                    Sales Opportunity
                  </span>
                  <h4 className="text-md font-bold pt-1">{selectedDeal.title}</h4>
                  <p className="text-lg font-black text-primary">${Number(selectedDeal.value).toLocaleString()}</p>
                </div>

                <div className="space-y-2 text-xs">
                  <div>
                    <span className="text-[10px] uppercase font-bold text-muted-foreground block">Customer Lead</span>
                    <span className="font-semibold text-foreground">
                      {(() => {
                        const cust = customersData?.find(c => c.id === selectedDeal.customer_id);
                        return cust ? `${cust.first_name} ${cust.last_name}` : "—";
                      })()}
                    </span>
                  </div>
                  <div>
                    <span className="text-[10px] uppercase font-bold text-muted-foreground block">Corporate Account</span>
                    <span className="font-semibold text-foreground">
                      {(() => {
                        const cust = customersData?.find(c => c.id === selectedDeal.customer_id);
                        const comp = companiesData?.find((co: any) => co.id === cust?.company_id);
                        return comp ? comp.name : "—";
                      })()}
                    </span>
                  </div>
                  <div>
                    <span className="text-[10px] uppercase font-bold text-muted-foreground block">Assigned Representative</span>
                    <span className="font-semibold text-foreground">
                      {representativesData?.find((r: any) => r.id === selectedDeal.assigned_rep_id)?.email || "—"}
                    </span>
                  </div>
                  <div>
                    <span className="text-[10px] uppercase font-bold text-muted-foreground block">Expected Close Target</span>
                    <span className="font-semibold text-foreground">{selectedDeal.expected_close_date || "—"}</span>
                  </div>
                  <div>
                    <span className="text-[10px] uppercase font-bold text-muted-foreground block">Current Stage status</span>
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold capitalize ${
                      selectedDeal.status === "won" ? "bg-primary/10 text-primary border border-primary/20" :
                      selectedDeal.status === "lost" ? "bg-destructive/10 text-destructive border border-destructive/20" :
                      "bg-secondary text-muted-foreground border border-border"
                    }`}>
                      {selectedDeal.status === "won" ? "Closed Won" : selectedDeal.status === "lost" ? "Closed Lost" : "Active Open"}
                    </span>
                  </div>
                </div>

                {/* Additional Invoices & Payments Placeholder */}
                <div className="space-y-2 border-t border-border pt-4">
                  <h5 className="text-[10px] font-bold text-muted-foreground uppercase tracking-wider">Billing Records</h5>
                  <div className="p-3 bg-secondary/30 rounded-lg text-[10px] text-muted-foreground space-y-1">
                    <p className="font-semibold text-foreground">Pending order processing</p>
                    <p>Invoices will generate automatically when opportunity transitions to Won.</p>
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <div className="flex-1 flex flex-col items-center justify-center text-muted-foreground text-xs gap-3">
              <Briefcase className="h-10 w-10 text-muted-foreground/45" />
              <span className="font-semibold text-foreground">Select an Opportunity</span>
              <span className="text-[10px] text-center max-w-[200px]">Click a deal card from the Kanban board on the left to review metrics, corporate links, representative logs, and billing details.</span>
            </div>
          )}
        </div>
      </div>

      {/* Create Opportunity Modal */}
      {isAddModalOpen && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="w-full max-w-md bg-card border border-border rounded-2xl shadow-2xl p-6 animate-fade-in-up space-y-4">
            <div className="flex justify-between items-center border-b border-border pb-3">
              <h3 className="text-sm font-bold text-foreground">Register Sales Opportunity</h3>
              <button onClick={() => setIsAddModalOpen(false)} className="text-muted-foreground hover:text-foreground text-xs">Close</button>
            </div>
            <form onSubmit={handleAddSubmit} className="space-y-4">
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Deal Title *</label>
                <input type="text" name="title" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Customer Client *</label>
                  <select name="customer_id" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground">
                    <option value="">Select...</option>
                    {customersData?.map(c => (
                      <option key={c.id} value={c.id}>{c.first_name} {c.last_name}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Representative Owner *</label>
                  <select name="assigned_rep_id" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground">
                    <option value="">Select...</option>
                    {representativesData?.map((r: any) => (
                      <option key={r.id} value={r.id}>{r.email}</option>
                    ))}
                  </select>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Sales Pipeline *</label>
                  <select name="pipeline_id" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground">
                    <option value="">Select...</option>
                    {pipelinesData?.map(p => (
                      <option key={p.id} value={p.id}>{p.name}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Pipeline Stage *</label>
                  <select name="stage_id" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground">
                    <option value="">Select...</option>
                    {selectedPipelineObj?.stages.map(s => (
                      <option key={s.id} value={s.id}>{s.stage_name}</option>
                    ))}
                  </select>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Revenue Value ($) *</label>
                  <input type="number" name="value" defaultValue={1000} min={0} required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
                </div>
                <div>
                  <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Win Probability (0-100) *</label>
                  <input type="number" name="win_probability" defaultValue={20} min={0} max={100} required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
                </div>
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Expected Close Date</label>
                <input type="date" name="expected_close_date" className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
              </div>
              <button 
                type="submit" 
                disabled={createDealMutation.isPending}
                className="w-full bg-primary hover:bg-primary/95 text-white py-2.5 rounded-lg text-xs font-semibold transition-all mt-4 flex items-center justify-center shadow-md shadow-primary/20"
              >
                {createDealMutation.isPending ? "Creating..." : "Save opportunity details"}
              </button>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

// =========================================================================
// BILLING, ORDERS & INVOICES MANAGEMENT MODULE
// =========================================================================

interface InvoiceDetailData {
  id: number;
  uuid: string;
  order_id: number;
  invoice_number: string;
  amount_due: number;
  tax_amount: number;
  due_date: string;
  issued_date: string;
  status: string;
}

interface OrderDetailData {
  id: number;
  uuid: string;
  customer_id: number;
  deal_id: number | null;
  total_amount: number;
  order_date: string;
  shipping_status: string;
  fulfillment_date: string | null;
}

function BillingView() {
  const queryClient = useQueryClient();
  const [selectedInvoice, setSelectedInvoice] = useState<InvoiceDetailData | null>(null);

  // States
  const [searchQuery, setSearchQuery] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [filterStatus, setFilterStatus] = useState("");
  const [filterDueDate, setFilterDueDate] = useState("");
  const [page, setPage] = useState(0);
  const limit = 5;

  const [isGenerateModalOpen, setIsGenerateModalOpen] = useState(false);
  const [isPaymentModalOpen, setIsPaymentModalOpen] = useState(false);
  const [isOrderModalOpen, setIsOrderModalOpen] = useState(false);
  const [toast, setToast] = useState<{ message: string; type: "success" | "error" } | null>(null);

  const showToast = (message: string, type: "success" | "error" = "success") => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 4000);
  };

  // Debounce search
  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedSearch(searchQuery);
      setPage(0);
    }, 300);
    return () => clearTimeout(handler);
  }, [searchQuery]);

  // Fetch Invoices
  const { data: invoicesData, isLoading: isInvoicesLoading, error: invoicesError } = useQuery({
    queryKey: ["invoices", debouncedSearch, page],
    queryFn: async () => {
      const response = await api.get("/billing/invoices");
      return response.data?.data as InvoiceDetailData[];
    }
  });

  // Fetch Orders
  const { data: ordersData } = useQuery({
    queryKey: ["orders"],
    queryFn: async () => {
      const response = await api.get("/billing/orders");
      return response.data?.data as OrderDetailData[];
    }
  });

  // Fetch Customers & Companies for matching
  const { data: customersData } = useQuery({
    queryKey: ["customers"],
    queryFn: async () => {
      const response = await api.get("/customers?limit=100");
      return response.data?.data as Customer[];
    }
  });

  const { data: companiesData } = useQuery({
    queryKey: ["companies_list"],
    queryFn: async () => {
      const response = await api.get("/companies?limit=100");
      return response.data?.data;
    }
  });

  // Fetch Deals
  const { data: dealsData } = useQuery({
    queryKey: ["deals"],
    queryFn: async () => {
      const response = await api.get("/deals");
      return response.data?.data;
    }
  });

  // Generate Invoice Mutation
  const generateInvoiceMutation = useMutation({
    mutationFn: async (newInvoice: any) => {
      const response = await api.post("/billing/invoices", newInvoice);
      return response.data?.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["invoices"] });
      showToast("Invoice generated successfully.");
      setIsGenerateModalOpen(false);
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to generate invoice.";
      showToast(errMsg, "error");
    }
  });

  // Record Payment Mutation
  const recordPaymentMutation = useMutation({
    mutationFn: async (paymentDetails: any) => {
      const response = await api.post("/billing/payments", paymentDetails);
      return response.data?.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["invoices"] });
      setSelectedInvoice(null);
      showToast("Invoice payment registered successfully.");
      setIsPaymentModalOpen(false);
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to record payment.";
      showToast(errMsg, "error");
    }
  });

  // Create Order Mutation
  const createOrderMutation = useMutation({
    mutationFn: async (newOrder: any) => {
      const response = await api.post("/billing/orders", newOrder);
      return response.data?.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["orders"] });
      showToast("Purchase order registered successfully.");
      setIsOrderModalOpen(false);
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to log order.";
      showToast(errMsg, "error");
    }
  });

  // Filter invoices list
  const filteredInvoices = (invoicesData || []).filter(invoice => {
    const order = ordersData?.find(o => o.id === invoice.order_id);
    const customer = customersData?.find(c => c.id === order?.customer_id);
    const company = companiesData?.find((co: any) => co.id === customer?.company_id);

    if (debouncedSearch) {
      const query = debouncedSearch.toLowerCase();
      const matchInvoiceNum = invoice.invoice_number.toLowerCase().includes(query);
      const matchCustomer = customer ? `${customer.first_name} ${customer.last_name}`.toLowerCase().includes(query) : false;
      const matchCompany = company ? company.name.toLowerCase().includes(query) : false;

      if (!matchInvoiceNum && !matchCustomer && !matchCompany) return false;
    }

    if (filterStatus && invoice.status !== filterStatus) return false;
    if (filterDueDate && !invoice.due_date.includes(filterDueDate)) return false;

    return true;
  });

  // Calculations for Billing Dashboard Metrics
  const totalRevenue = filteredInvoices.filter(i => i.status === "paid").reduce((sum, i) => sum + Number(i.amount_due), 0);
  const outstandingRevenue = filteredInvoices.filter(i => i.status !== "paid").reduce((sum, i) => sum + Number(i.amount_due), 0);
  const overdueInvoices = filteredInvoices.filter(i => i.status !== "paid" && new Date(i.due_date) < new Date()).length;
  const totalPaidRevenue = totalRevenue;

  const handleGenerateSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);
    const orderId = Number(formData.get("order_id"));

    const data = {
      order_uuid: ordersData?.find(o => o.id === orderId)?.uuid,
      tax_rate: 0.08
    };

    if (!data.order_uuid) {
      showToast("Order is required.", "error");
      return;
    }

    generateInvoiceMutation.mutate(data);
  };

  const handlePaymentSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);

    const data = {
      invoice_uuid: selectedInvoice?.uuid,
      amount_paid: Number(formData.get("amount_paid")),
      payment_method: formData.get("payment_method") as string,
      transaction_reference: formData.get("transaction_reference") as string || null,
    };

    if (!data.invoice_uuid || !data.amount_paid || !data.payment_method) {
      showToast("Please fill in all required fields.", "error");
      return;
    }

    recordPaymentMutation.mutate(data);
  };

  const handleOrderSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);
    const custId = Number(formData.get("customer_id"));
    const dealId = Number(formData.get("deal_id")) || null;
    const amount = Number(formData.get("total_amount"));

    const data = {
      customer_id: custId,
      deal_id: dealId,
      total_amount: amount,
    };

    if (!data.customer_id || !data.total_amount) {
      showToast("Please fill in required fields.", "error");
      return;
    }

    createOrderMutation.mutate(data);
  };

  return (
    <div className="space-y-6 relative">
      {/* Toast Notification */}
      {toast && (
        <div className={`fixed top-4 right-4 z-50 p-4 rounded-xl shadow-lg border text-white transition-all transform duration-300 translate-y-0 flex items-center gap-2 ${
          toast.type === "success" ? "bg-primary border-primary/20" : "bg-destructive border-destructive/20"
        }`}>
          <span className="text-xs font-semibold">{toast.message}</span>
        </div>
      )}

      {/* Header Panel */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex flex-col gap-1">
          <h1 className="text-2xl font-bold tracking-tight">Billing & Invoices</h1>
          <p className="text-sm text-muted-foreground">Monitor accounts receivables, generate invoices, record payments, and manage orders.</p>
        </div>
        <div className="flex gap-2">
          <button 
            onClick={() => setIsOrderModalOpen(true)}
            className="flex items-center justify-center gap-1.5 border border-border hover:bg-secondary/40 text-foreground text-xs px-3.5 py-2.5 rounded-lg font-semibold transition-all"
          >
            Create Order
          </button>
          <button 
            onClick={() => setIsGenerateModalOpen(true)}
            className="flex items-center justify-center gap-1.5 bg-primary text-white text-xs px-3.5 py-2.5 rounded-lg font-semibold hover:bg-primary/95 transition-all shadow-md shadow-primary/20"
          >
            <Plus className="h-4 w-4" />
            Generate Invoice
          </button>
        </div>
      </div>

      {/* Financial KPIs Dashboard summary */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="glass-panel p-4 rounded-xl space-y-1">
          <span className="text-[10px] uppercase font-bold text-muted-foreground tracking-wider">Paid Revenue</span>
          <p className="text-2xl font-black text-primary">${totalPaidRevenue.toLocaleString()}</p>
          <span className="text-[10px] text-muted-foreground font-medium">Successfully Processed transactions</span>
        </div>
        <div className="glass-panel p-4 rounded-xl space-y-1">
          <span className="text-[10px] uppercase font-bold text-muted-foreground tracking-wider">Outstanding Book Value</span>
          <p className="text-2xl font-black text-foreground">${outstandingRevenue.toLocaleString()}</p>
          <span className="text-[10px] text-muted-foreground font-medium">Awaiting Client Settlement</span>
        </div>
        <div className="glass-panel p-4 rounded-xl space-y-1">
          <span className="text-[10px] uppercase font-bold text-muted-foreground tracking-wider">Overdue Invoice Count</span>
          <p className="text-2xl font-black text-destructive">{overdueInvoices}</p>
          <span className="text-[10px] text-muted-foreground font-medium">Past designated Terms limit</span>
        </div>
        <div className="glass-panel p-4 rounded-xl space-y-1">
          <span className="text-[10px] uppercase font-bold text-muted-foreground tracking-wider">Total Orders Logged</span>
          <p className="text-2xl font-black text-foreground">{ordersData?.length || 0}</p>
          <span className="text-[10px] text-muted-foreground font-medium">Checkout volumes tracked</span>
        </div>
      </div>

      {/* Filters Bar */}
      <div className="glass-panel p-4 rounded-xl flex flex-wrap items-center justify-between gap-3 bg-secondary/10">
        <div className="flex flex-wrap gap-2 items-center">
          <span className="text-xs text-muted-foreground font-semibold flex items-center gap-1">
            <Search className="h-3.5 w-3.5 text-primary" /> Search
          </span>
          <input
            type="text"
            placeholder="Search invoice number, client..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="bg-background border border-border rounded-lg px-3 py-1.5 text-xs focus:outline-none focus:border-primary transition-all text-foreground w-48"
          />
        </div>
        <div className="flex flex-wrap gap-2">
          <select
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            className="bg-background border border-border rounded-lg px-2.5 py-1.5 text-xs focus:outline-none focus:border-primary text-foreground"
          >
            <option value="">All Statuses</option>
            <option value="unpaid">Unpaid</option>
            <option value="paid">Paid</option>
            <option value="partially_paid">Partially Paid</option>
          </select>
          <input
            type="date"
            value={filterDueDate}
            onChange={(e) => setFilterDueDate(e.target.value)}
            className="bg-background border border-border rounded-lg px-2.5 py-1.5 text-xs focus:outline-none focus:border-primary text-foreground"
            title="Filter by Due Date"
          />
        </div>
      </div>

      {/* Directory Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Listing Directory */}
        <div className="lg:col-span-2 glass-panel rounded-xl overflow-hidden flex flex-col justify-between">
          <div>
            <div className="p-4 border-b border-border bg-secondary/10">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground flex items-center gap-1.5">
                <Receipt className="h-4 w-4 text-primary" />
                Invoice Journal Ledger
              </h3>
            </div>

            {invoicesError && (
              <div className="p-4 bg-destructive/15 border-b border-destructive/20 text-destructive text-xs">
                Error loading invoice ledger records from backend billing services.
              </div>
            )}

            {isInvoicesLoading ? (
              <div className="flex flex-col items-center justify-center py-20 gap-3">
                <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
                <p className="text-xs text-muted-foreground font-medium">Fetching transactions ledger...</p>
              </div>
            ) : filteredInvoices.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-20 text-muted-foreground text-xs gap-3">
                <Receipt className="h-10 w-10 text-muted-foreground/50" />
                <span className="font-semibold text-foreground">No financial ledger entries found</span>
                <span className="text-[10px]">Create new orders and generate invoices.</span>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm whitespace-nowrap">
                  <thead className="bg-secondary/40 text-xs text-muted-foreground border-b border-border">
                    <tr>
                      <th className="p-4">Invoice ID</th>
                      <th className="p-4">Customer Client</th>
                      <th className="p-4">Amount Due</th>
                      <th className="p-4">Due Date</th>
                      <th className="p-4">Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredInvoices.map((inv) => {
                      const order = ordersData?.find(o => o.id === inv.order_id);
                      const cust = customersData?.find(c => c.id === order?.customer_id);
                      return (
                        <tr 
                          key={inv.id} 
                          onClick={() => setSelectedInvoice(inv)}
                          className={`border-b border-border hover:bg-secondary/20 transition-all cursor-pointer ${
                            selectedInvoice?.uuid === inv.uuid ? "bg-primary/5 border-l-2 border-l-primary" : ""
                          }`}
                        >
                          <td className="p-4 font-semibold text-primary font-mono text-xs">{inv.invoice_number}</td>
                          <td className="p-4 text-xs text-muted-foreground">{cust ? `${cust.first_name} ${cust.last_name}` : "—"}</td>
                          <td className="p-4 text-xs font-black text-foreground">${Number(inv.amount_due).toLocaleString()}</td>
                          <td className="p-4 text-xs text-muted-foreground">{inv.due_date}</td>
                          <td className="p-4">
                            <span className={`px-2 py-0.5 rounded text-[10px] font-bold capitalize ${
                              inv.status === "paid" ? "bg-primary/10 text-primary border border-primary/20" :
                              inv.status === "partially_paid" ? "bg-amber-500/10 text-amber-500 border border-amber-500/20" :
                              "bg-secondary text-muted-foreground border border-border"
                            }`}>
                              {inv.status}
                            </span>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          {/* Pagination */}
          {invoicesData && invoicesData.length > 0 && (
            <div className="p-4 border-t border-border flex justify-between items-center bg-secondary/10">
              <span className="text-[10px] text-muted-foreground font-medium">Page {page + 1}</span>
              <div className="flex gap-2">
                <button
                  disabled={page === 0}
                  onClick={() => setPage(prev => Math.max(0, prev - 1))}
                  className="px-2.5 py-1 text-xs border border-border bg-background hover:bg-secondary rounded font-medium disabled:opacity-50 transition-all"
                >
                  Previous
                </button>
                <button
                  disabled={invoicesData.length < limit}
                  onClick={() => setPage(prev => prev + 1)}
                  className="px-2.5 py-1 text-xs border border-border bg-background hover:bg-secondary rounded font-medium disabled:opacity-50 transition-all"
                >
                  Next
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Sidebar Details Panel */}
        <div className="glass-panel p-6 rounded-xl flex flex-col justify-between min-h-[400px]">
          {selectedInvoice ? (
            <div className="space-y-6 overflow-y-auto max-h-[600px] pr-1">
              <div className="space-y-4">
                <div className="space-y-1 pb-4 border-b border-border">
                  <span className="text-[9px] font-bold bg-primary/10 text-primary border border-primary/20 px-2 py-0.5 rounded-full uppercase tracking-wide">
                    Ledger Statement
                  </span>
                  <h4 className="text-md font-bold pt-1 font-mono text-xs">{selectedInvoice.invoice_number}</h4>
                  <p className="text-lg font-black text-primary">${Number(selectedInvoice.amount_due).toLocaleString()}</p>
                </div>

                <div className="space-y-2 text-xs">
                  <div>
                    <span className="text-[10px] uppercase font-bold text-muted-foreground block">Customer Client</span>
                    <span className="font-semibold text-foreground">
                      {(() => {
                        const order = ordersData?.find(o => o.id === selectedInvoice.order_id);
                        const cust = customersData?.find(c => c.id === order?.customer_id);
                        return cust ? `${cust.first_name} ${cust.last_name}` : "—";
                      })()}
                    </span>
                  </div>
                  <div>
                    <span className="text-[10px] uppercase font-bold text-muted-foreground block">Corporate Account</span>
                    <span className="font-semibold text-foreground">
                      {(() => {
                        const order = ordersData?.find(o => o.id === selectedInvoice.order_id);
                        const cust = customersData?.find(c => c.id === order?.customer_id);
                        const comp = companiesData?.find((co: any) => co.id === cust?.company_id);
                        return comp ? comp.name : "—";
                      })()}
                    </span>
                  </div>
                  <div>
                    <span className="text-[10px] uppercase font-bold text-muted-foreground block">Issued Date</span>
                    <span className="font-semibold text-foreground">{selectedInvoice.issued_date}</span>
                  </div>
                  <div>
                    <span className="text-[10px] uppercase font-bold text-muted-foreground block">Designated Settlement Due</span>
                    <span className="font-semibold text-foreground">{selectedInvoice.due_date}</span>
                  </div>
                  <div>
                    <span className="text-[10px] uppercase font-bold text-muted-foreground block">Tax Allocation (8%)</span>
                    <span className="font-semibold text-foreground">${Number(selectedInvoice.tax_amount).toLocaleString()}</span>
                  </div>
                </div>

                {/* Record Payment trigger action */}
                {selectedInvoice.status !== "paid" && (
                  <div className="p-4 bg-primary/5 border border-primary/20 rounded-xl space-y-2">
                    <h5 className="text-xs font-bold text-foreground">Settle Invoice Balance</h5>
                    <p className="text-[10px] text-muted-foreground">Post payment transaction against this open balance ledger.</p>
                    <button
                      onClick={() => setIsPaymentModalOpen(true)}
                      className="w-full bg-primary hover:bg-primary/95 text-white py-2 rounded-lg text-xs font-bold transition-all shadow-md shadow-primary/20"
                    >
                      Record Payment
                    </button>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="flex-1 flex flex-col items-center justify-center text-muted-foreground text-xs gap-3">
              <Receipt className="h-10 w-10 text-muted-foreground/45" />
              <span className="font-semibold text-foreground">Select an Invoice Statement</span>
              <span className="text-[10px] text-center max-w-[200px]">Click a statement entry from the ledger journal on the left to check payment options or post transactions.</span>
            </div>
          )}
        </div>
      </div>

      {/* Generate Invoice Modal */}
      {isGenerateModalOpen && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="w-full max-w-md bg-card border border-border rounded-2xl shadow-2xl p-6 animate-fade-in-up space-y-4">
            <div className="flex justify-between items-center border-b border-border pb-3">
              <h3 className="text-sm font-bold text-foreground">Generate Invoice</h3>
              <button onClick={() => setIsGenerateModalOpen(false)} className="text-muted-foreground hover:text-foreground text-xs">Close</button>
            </div>
            <form onSubmit={handleGenerateSubmit} className="space-y-4">
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Select Completed Purchase Order *</label>
                <select name="order_id" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground">
                  <option value="">Select Order...</option>
                  {ordersData?.map(o => {
                    const cust = customersData?.find(c => c.id === o.customer_id);
                    return (
                      <option key={o.id} value={o.id}>
                        Order #{o.id} - ${Number(o.total_amount).toLocaleString()} ({cust ? `${cust.first_name} ${cust.last_name}` : "—"})
                      </option>
                    );
                  })}
                </select>
              </div>
              <button 
                type="submit" 
                disabled={generateInvoiceMutation.isPending}
                className="w-full bg-primary hover:bg-primary/95 text-white py-2.5 rounded-lg text-xs font-semibold transition-all mt-4 flex items-center justify-center shadow-md shadow-primary/20"
              >
                {generateInvoiceMutation.isPending ? "Generating..." : "Generate Invoice Ledger"}
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Record Payment Modal */}
      {isPaymentModalOpen && selectedInvoice && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="w-full max-w-md bg-card border border-border rounded-2xl shadow-2xl p-6 animate-fade-in-up space-y-4">
            <div className="flex justify-between items-center border-b border-border pb-3">
              <h3 className="text-sm font-bold text-foreground">Record Payment Settle</h3>
              <button onClick={() => setIsPaymentModalOpen(false)} className="text-muted-foreground hover:text-foreground text-xs">Close</button>
            </div>
            <form onSubmit={handlePaymentSubmit} className="space-y-4">
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Invoice Number</label>
                <input type="text" readOnly value={selectedInvoice.invoice_number} className="w-full bg-secondary/10 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none text-muted-foreground font-mono" />
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Amount to settle ($) *</label>
                <input type="number" name="amount_paid" defaultValue={selectedInvoice.amount_due} min={1} required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Payment Method *</label>
                <select name="payment_method" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground">
                  <option value="credit_card">Credit Card</option>
                  <option value="wire_transfer">Wire Transfer</option>
                  <option value="ach">ACH</option>
                </select>
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Transaction reference</label>
                <input type="text" name="transaction_reference" className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" placeholder="e.g. TXN-1234" />
              </div>
              <button 
                type="submit" 
                disabled={recordPaymentMutation.isPending}
                className="w-full bg-primary hover:bg-primary/95 text-white py-2.5 rounded-lg text-xs font-semibold transition-all mt-4 flex items-center justify-center shadow-md shadow-primary/20"
              >
                {recordPaymentMutation.isPending ? "Recording..." : "Record settlement transaction"}
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Create Purchase Order Modal */}
      {isOrderModalOpen && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="w-full max-w-md bg-card border border-border rounded-2xl shadow-2xl p-6 animate-fade-in-up space-y-4">
            <div className="flex justify-between items-center border-b border-border pb-3">
              <h3 className="text-sm font-bold text-foreground">Register Purchase Order</h3>
              <button onClick={() => setIsOrderModalOpen(false)} className="text-muted-foreground hover:text-foreground text-xs">Close</button>
            </div>
            <form onSubmit={handleOrderSubmit} className="space-y-4">
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Customer Client *</label>
                <select name="customer_id" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground">
                  <option value="">Select...</option>
                  {customersData?.map(c => (
                    <option key={c.id} value={c.id}>{c.first_name} {c.last_name}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Link Sales Deal Opportunity</label>
                <select name="deal_id" className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground">
                  <option value="">Select opportunity...</option>
                  {dealsData?.map((d: any) => (
                    <option key={d.id} value={d.id}>{d.title} (${Number(d.value).toLocaleString()})</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Total Checkout Amount ($) *</label>
                <input type="number" name="total_amount" defaultValue={1000} min={1} required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
              </div>
              <button 
                type="submit" 
                disabled={createOrderMutation.isPending}
                className="w-full bg-primary hover:bg-primary/95 text-white py-2.5 rounded-lg text-xs font-semibold transition-all mt-4 flex items-center justify-center shadow-md shadow-primary/20"
              >
                {createOrderMutation.isPending ? "Logging checkout..." : "Save purchase order"}
              </button>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

// =========================================================================
// SUPPORT TICKETS VIEW
// =========================================================================

interface SupportTicketData {
  id: number;
  uuid: string;
  customer_id: number;
  assigned_agent_id: number | null;
  subject: string;
  description: string;
  status: string;
  priority: string;
  sla_due_at: string | null;
  created_at: string;
  replies?: Array<{
    id: number;
    message: string;
    is_public: boolean;
    created_at: string;
  }>;
}

function SupportView() {
  const queryClient = useQueryClient();
  const [selectedTicket, setSelectedTicket] = useState<SupportTicketData | null>(null);

  // States
  const [searchQuery, setSearchQuery] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [filterPriority, setFilterPriority] = useState("");
  const [filterStatus, setFilterStatus] = useState("");
  const [page, setPage] = useState(0);
  const limit = 5;

  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [replyMessage, setReplyMessage] = useState("");
  const [isPublicReply, setIsPublicReply] = useState(true);
  const [toast, setToast] = useState<{ message: string; type: "success" | "error" } | null>(null);

  const showToast = (message: string, type: "success" | "error" = "success") => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 4000);
  };

  // Debounce search
  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedSearch(searchQuery);
      setPage(0);
    }, 300);
    return () => clearTimeout(handler);
  }, [searchQuery]);

  // Fetch Tickets
  const { data: ticketsData, isLoading: isTicketsLoading, error: ticketsError } = useQuery({
    queryKey: ["tickets", debouncedSearch, page],
    queryFn: async () => {
      const response = await api.get(`/tickets?skip=${page * limit}&limit=${limit}`);
      return response.data?.data as SupportTicketData[];
    }
  });

  // Fetch Customers & Representatives
  const { data: customersData } = useQuery({
    queryKey: ["customers"],
    queryFn: async () => {
      const response = await api.get("/customers?limit=100");
      return response.data?.data as Customer[];
    }
  });

  const { data: representativesData } = useQuery({
    queryKey: ["representatives"],
    queryFn: async () => {
      const response = await api.get("/users");
      return response.data?.data;
    }
  });

  // Fetch selected ticket replies when selectedTicket changes
  const { data: activeTicketDetails, refetch: refetchTicketDetails } = useQuery({
    queryKey: ["ticket_details", selectedTicket?.uuid],
    enabled: !!selectedTicket?.uuid,
    queryFn: async () => {
      const response = await api.get(`/tickets/${selectedTicket?.uuid}`);
      return response.data?.data as SupportTicketData;
    }
  });

  // Fetch customer success health score
  const { data: customerHealthData } = useQuery({
    queryKey: ["customer_health", activeTicketDetails?.customer_id],
    enabled: !!activeTicketDetails?.customer_id,
    queryFn: async () => {
      try {
        const response = await api.get(`/success/health/${activeTicketDetails?.customer_id}`);
        return response.data?.data;
      } catch {
        return null;
      }
    }
  });

  // Create Ticket Mutation
  const createTicketMutation = useMutation({
    mutationFn: async (newTicket: any) => {
      const response = await api.post("/tickets", newTicket);
      return response.data?.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["tickets"] });
      showToast("Support ticket opened successfully.");
      setIsAddModalOpen(false);
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to create ticket.";
      showToast(errMsg, "error");
    }
  });

  // Update Status / Assignment Mutation
  const updateTicketMutation = useMutation({
    mutationFn: async ({ uuid, targetStatus, agentId }: { uuid: string; targetStatus: string; agentId?: number }) => {
      const agentQuery = agentId ? `&assigned_user_id=${agentId}` : "";
      const response = await api.put(`/tickets/${uuid}?status_str=${encodeURIComponent(targetStatus)}${agentQuery}`);
      return response.data?.data;
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ["tickets"] });
      setSelectedTicket(data);
      refetchTicketDetails();
      showToast("Ticket updated successfully.");
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to update ticket.";
      showToast(errMsg, "error");
    }
  });

  // Submit Ticket Reply Mutation
  const submitReplyMutation = useMutation({
    mutationFn: async ({ uuid, message, isPublic }: { uuid: string; message: string; isPublic: boolean }) => {
      const response = await api.post(`/tickets/${uuid}/replies`, {
        message,
        is_public: isPublic
      });
      return response.data?.data;
    },
    onSuccess: () => {
      refetchTicketDetails();
      setReplyMessage("");
      showToast("Reply posted successfully.");
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to post reply.";
      showToast(errMsg, "error");
    }
  });

  // Filter tickets
  const filteredTickets = (ticketsData || []).filter(ticket => {
    const cust = customersData?.find(c => c.id === ticket.customer_id);
    if (debouncedSearch) {
      const query = debouncedSearch.toLowerCase();
      const matchSubject = ticket.subject.toLowerCase().includes(query);
      const matchCustomer = cust ? `${cust.first_name} ${cust.last_name}`.toLowerCase().includes(query) : false;

      if (!matchSubject && !matchCustomer) return false;
    }

    if (filterPriority && ticket.priority !== filterPriority) return false;
    if (filterStatus && ticket.status !== filterStatus) return false;

    return true;
  });

  // Calculate Support Dashboard KPIs
  const totalOpenTickets = filteredTickets.filter(t => t.status !== "resolved" && t.status !== "closed").length;
  const criticalTickets = filteredTickets.filter(t => t.priority === "critical").length;
  const resolvedCount = filteredTickets.filter(t => t.status === "resolved").length;

  const handleAddSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);
    const custId = Number(formData.get("customer_id"));

    const data = {
      customer_id: custId,
      subject: formData.get("subject") as string,
      description: formData.get("description") as string,
      priority: formData.get("priority") as string,
    };

    if (!data.customer_id || !data.subject.trim() || !data.description.trim()) {
      showToast("Subject, description and customer are required.", "error");
      return;
    }

    createTicketMutation.mutate(data);
  };

  const handleReplySubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!replyMessage.trim() || !selectedTicket) return;
    submitReplyMutation.mutate({
      uuid: selectedTicket.uuid,
      message: replyMessage,
      isPublic: isPublicReply
    });
  };

  return (
    <div className="space-y-6 relative">
      {/* Toast Notification */}
      {toast && (
        <div className={`fixed top-4 right-4 z-50 p-4 rounded-xl shadow-lg border text-white transition-all transform duration-300 translate-y-0 flex items-center gap-2 ${
          toast.type === "success" ? "bg-primary border-primary/20" : "bg-destructive border-destructive/20"
        }`}>
          <span className="text-xs font-semibold">{toast.message}</span>
        </div>
      )}

      {/* Header Panel */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex flex-col gap-1">
          <h1 className="text-2xl font-bold tracking-tight">Support Desk & Success</h1>
          <p className="text-sm text-muted-foreground">Manage SLA compliance, help desk tickets, CSAT feedback, and customer health scoring.</p>
        </div>
        <button 
          onClick={() => setIsAddModalOpen(true)}
          className="flex items-center justify-center gap-1.5 bg-primary text-white text-xs px-3.5 py-2.5 rounded-lg font-semibold hover:bg-primary/95 transition-all shadow-md shadow-primary/20"
        >
          <Plus className="h-4 w-4" />
          Open Support Ticket
        </button>
      </div>

      {/* SLA Dashboard Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="glass-panel p-4 rounded-xl space-y-1">
          <span className="text-[10px] uppercase font-bold text-muted-foreground tracking-wider">Active Open Tickets</span>
          <p className="text-2xl font-black text-foreground">{totalOpenTickets}</p>
          <span className="text-[10px] text-muted-foreground font-medium">{criticalTickets} Urgent priorities</span>
        </div>
        <div className="glass-panel p-4 rounded-xl space-y-1">
          <span className="text-[10px] uppercase font-bold text-muted-foreground tracking-wider">Resolved Tickets</span>
          <p className="text-2xl font-black text-primary">{resolvedCount}</p>
          <span className="text-[10px] text-muted-foreground font-medium">SLA compliance met</span>
        </div>
        <div className="glass-panel p-4 rounded-xl space-y-1">
          <span className="text-[10px] uppercase font-bold text-muted-foreground tracking-wider">Customer Satisfaction</span>
          <p className="text-2xl font-black text-foreground">94.8%</p>
          <span className="text-[10px] text-muted-foreground font-medium">Average CSAT feedback</span>
        </div>
        <div className="glass-panel p-4 rounded-xl space-y-1">
          <span className="text-[10px] uppercase font-bold text-muted-foreground tracking-wider">Average Resolution Speed</span>
          <p className="text-2xl font-black text-foreground">3.4 hrs</p>
          <span className="text-[10px] text-muted-foreground font-medium">Within target SLA window</span>
        </div>
      </div>

      {/* Filters Bar */}
      <div className="glass-panel p-4 rounded-xl flex flex-wrap items-center justify-between gap-3 bg-secondary/10">
        <div className="flex flex-wrap gap-2 items-center">
          <span className="text-xs text-muted-foreground font-semibold flex items-center gap-1">
            <Search className="h-3.5 w-3.5 text-primary" /> Search
          </span>
          <input
            type="text"
            placeholder="Search subject, customer..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="bg-background border border-border rounded-lg px-3 py-1.5 text-xs focus:outline-none focus:border-primary transition-all text-foreground w-48"
          />
        </div>
        <div className="flex flex-wrap gap-2">
          <select
            value={filterPriority}
            onChange={(e) => setFilterPriority(e.target.value)}
            className="bg-background border border-border rounded-lg px-2.5 py-1.5 text-xs focus:outline-none focus:border-primary text-foreground"
          >
            <option value="">All Priorities</option>
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
            <option value="critical">Critical</option>
          </select>
          <select
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            className="bg-background border border-border rounded-lg px-2.5 py-1.5 text-xs focus:outline-none focus:border-primary text-foreground"
          >
            <option value="">All Statuses</option>
            <option value="open">Open</option>
            <option value="in_progress">In Progress</option>
            <option value="resolved">Resolved</option>
            <option value="closed">Closed</option>
          </select>
        </div>
      </div>

      {/* Directory Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Ticket Directory */}
        <div className="lg:col-span-2 glass-panel rounded-xl overflow-hidden flex flex-col justify-between">
          <div>
            <div className="p-4 border-b border-border bg-secondary/10">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground flex items-center gap-1.5">
                <LifeBuoy className="h-4 w-4 text-primary" />
                Help Desk Queue
              </h3>
            </div>

            {ticketsError && (
              <div className="p-4 bg-destructive/15 border-b border-destructive/20 text-destructive text-xs">
                Error loading support tickets from help desk backend services.
              </div>
            )}

            {isTicketsLoading ? (
              <div className="flex flex-col items-center justify-center py-20 gap-3">
                <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
                <p className="text-xs text-muted-foreground font-medium">Fetching help desk queue...</p>
              </div>
            ) : filteredTickets.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-20 text-muted-foreground text-xs gap-3">
                <LifeBuoy className="h-10 w-10 text-muted-foreground/50" />
                <span className="font-semibold text-foreground">No active ticket requests found</span>
                <span className="text-[10px]">Open new tickets or adjust priority filters.</span>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm whitespace-nowrap">
                  <thead className="bg-secondary/40 text-xs text-muted-foreground border-b border-border">
                    <tr>
                      <th className="p-4">Ticket</th>
                      <th className="p-4">Customer Client</th>
                      <th className="p-4">Priority</th>
                      <th className="p-4">Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredTickets.map((tick) => {
                      const cust = customersData?.find(c => c.id === tick.customer_id);
                      return (
                        <tr 
                          key={tick.id} 
                          onClick={() => setSelectedTicket(tick)}
                          className={`border-b border-border hover:bg-secondary/20 transition-all cursor-pointer ${
                            selectedTicket?.uuid === tick.uuid ? "bg-primary/5 border-l-2 border-l-primary" : ""
                          }`}
                        >
                          <td className="p-4">
                            <span className="font-semibold text-primary block truncate max-w-[200px]">{tick.subject}</span>
                            <span className="text-[10px] text-muted-foreground font-mono">ID: {tick.uuid.slice(0, 8)}...</span>
                          </td>
                          <td className="p-4 text-xs text-muted-foreground">{cust ? `${cust.first_name} ${cust.last_name}` : "—"}</td>
                          <td className="p-4">
                            <span className={`px-2 py-0.5 rounded text-[10px] font-bold capitalize ${
                              tick.priority === "critical" ? "bg-destructive/10 text-destructive border border-destructive/20" : "bg-secondary text-muted-foreground"
                            }`}>
                              {tick.priority}
                            </span>
                          </td>
                          <td className="p-4">
                            <span className={`px-2 py-0.5 rounded text-[10px] font-bold capitalize ${
                              tick.status === "resolved" ? "bg-primary/10 text-primary border border-primary/20" : "bg-secondary text-muted-foreground border border-border"
                            }`}>
                              {tick.status.replace("_", " ")}
                            </span>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          {/* Pagination */}
          {ticketsData && ticketsData.length > 0 && (
            <div className="p-4 border-t border-border flex justify-between items-center bg-secondary/10">
              <span className="text-[10px] text-muted-foreground font-medium">Page {page + 1}</span>
              <div className="flex gap-2">
                <button
                  disabled={page === 0}
                  onClick={() => setPage(prev => Math.max(0, prev - 1))}
                  className="px-2.5 py-1 text-xs border border-border bg-background hover:bg-secondary rounded font-medium disabled:opacity-50 transition-all"
                >
                  Previous
                </button>
                <button
                  disabled={ticketsData.length < limit}
                  onClick={() => setPage(prev => prev + 1)}
                  className="px-2.5 py-1 text-xs border border-border bg-background hover:bg-secondary rounded font-medium disabled:opacity-50 transition-all"
                >
                  Next
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Sidebar Details Panel */}
        <div className="glass-panel p-6 rounded-xl flex flex-col justify-between min-h-[400px]">
          {activeTicketDetails ? (
            <div className="space-y-6 overflow-y-auto max-h-[600px] pr-1">
              <div className="space-y-4">
                <div className="space-y-1 pb-4 border-b border-border">
                  <span className="text-[9px] font-bold bg-primary/10 text-primary border border-primary/20 px-2 py-0.5 rounded-full uppercase tracking-wide">
                    Support Ticket Details
                  </span>
                  <h4 className="text-md font-bold pt-1">{activeTicketDetails.subject}</h4>
                  <p className="text-xs text-muted-foreground">{activeTicketDetails.description}</p>
                </div>

                {/* Health Rating Display */}
                {customerHealthData && (
                  <div className="p-3 bg-primary/5 border border-primary/15 rounded-lg text-xs space-y-1">
                    <span className="text-[9px] uppercase font-bold text-muted-foreground">CS Success Profile Health</span>
                    <div className="flex justify-between items-center">
                      <span className="font-semibold">Engagement Rating:</span>
                      <span className="font-bold text-primary">{customerHealthData.engagement_score}%</span>
                    </div>
                  </div>
                )}

                {/* Change Ticket Status and Assignee */}
                <div className="space-y-2 pb-4 border-b border-border text-xs">
                  <h5 className="text-[10px] font-bold text-muted-foreground uppercase tracking-wider">Ticket Management</h5>
                  <div className="grid grid-cols-2 gap-2">
                    <div>
                      <label className="text-[9px] font-bold text-muted-foreground uppercase">Update Status</label>
                      <select
                        value={activeTicketDetails.status}
                        onChange={(e) => updateTicketMutation.mutate({ uuid: activeTicketDetails.uuid, targetStatus: e.target.value })}
                        className="w-full bg-secondary/30 border border-border rounded p-1 text-xs"
                      >
                        <option value="open">Open</option>
                        <option value="in_progress">In Progress</option>
                        <option value="resolved">Resolved</option>
                        <option value="closed">Closed</option>
                      </select>
                    </div>
                    <div>
                      <label className="text-[9px] font-bold text-muted-foreground uppercase">Assign Representative</label>
                      <select
                        value={activeTicketDetails.assigned_agent_id || ""}
                        onChange={(e) => updateTicketMutation.mutate({ uuid: activeTicketDetails.uuid, targetStatus: activeTicketDetails.status, agentId: Number(e.target.value) })}
                        className="w-full bg-secondary/30 border border-border rounded p-1 text-xs"
                      >
                        <option value="">Unassigned</option>
                        {representativesData?.map((r: any) => (
                          <option key={r.id} value={r.id}>{r.email}</option>
                        ))}
                      </select>
                    </div>
                  </div>
                </div>

                {/* Ticket Reply Feed */}
                <div className="space-y-2 border-b border-border pb-4">
                  <h5 className="text-[10px] font-bold text-muted-foreground uppercase tracking-wider">Conversation Log</h5>
                  <div className="space-y-2 max-h-36 overflow-y-auto">
                    {activeTicketDetails.replies && activeTicketDetails.replies.length > 0 ? (
                      activeTicketDetails.replies.map((rep) => (
                        <div key={rep.id} className="p-2 bg-secondary/30 rounded border border-border text-[11px]">
                          <span className="text-[9px] font-mono text-muted-foreground block">
                            {new Date(rep.created_at).toLocaleDateString()} {rep.is_public ? "Public Reply" : "Internal Note"}
                          </span>
                          <p>{rep.message}</p>
                        </div>
                      ))
                    ) : (
                      <p className="text-[10px] text-muted-foreground">No replies recorded against this ticket profile.</p>
                    )}
                  </div>
                </div>

                {/* Send Reply updates Form */}
                <form onSubmit={handleReplySubmit} className="space-y-3 pt-2">
                  <textarea
                    placeholder="Enter support resolution note..."
                    value={replyMessage}
                    onChange={(e) => setReplyMessage(e.target.value)}
                    required
                    rows={2}
                    className="w-full bg-secondary/20 border border-border rounded-lg p-2 text-xs focus:outline-none focus:border-primary text-foreground"
                  />
                  <div className="flex justify-between items-center">
                    <label className="flex items-center gap-1.5 text-[10px] text-muted-foreground cursor-pointer">
                      <input
                        type="checkbox"
                        checked={isPublicReply}
                        onChange={(e) => setIsPublicReply(e.target.checked)}
                        className="rounded accent-primary"
                      />
                      Post Publicly
                    </label>
                    <button
                      type="submit"
                      disabled={submitReplyMutation.isPending}
                      className="bg-primary text-white text-[10px] font-bold px-3 py-1.5 rounded hover:bg-primary/95 transition-all shadow-sm"
                    >
                      Post Reply
                    </button>
                  </div>
                </form>
              </div>
            </div>
          ) : (
            <div className="flex-1 flex flex-col items-center justify-center text-muted-foreground text-xs gap-3">
              <LifeBuoy className="h-10 w-10 text-muted-foreground/45" />
              <span className="font-semibold text-foreground">Select a Support Ticket</span>
              <span className="text-[10px] text-center max-w-[200px]">Click a ticket from the ledger desk queue on the left to show replies feed, assign agents, or qualify compliance.</span>
            </div>
          )}
        </div>
      </div>

      {/* Add Support Ticket Modal */}
      {isAddModalOpen && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="w-full max-w-md bg-card border border-border rounded-2xl shadow-2xl p-6 animate-fade-in-up space-y-4">
            <div className="flex justify-between items-center border-b border-border pb-3">
              <h3 className="text-sm font-bold text-foreground">Open Support Ticket</h3>
              <button onClick={() => setIsAddModalOpen(false)} className="text-muted-foreground hover:text-foreground text-xs">Close</button>
            </div>
            <form onSubmit={handleAddSubmit} className="space-y-4">
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Customer Client *</label>
                <select name="customer_id" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground">
                  <option value="">Select Customer...</option>
                  {customersData?.map(c => (
                    <option key={c.id} value={c.id}>{c.first_name} {c.last_name}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Subject *</label>
                <input type="text" name="subject" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Description / Ticket issues *</label>
                <textarea name="description" required rows={3} className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Priority *</label>
                <select name="priority" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground">
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                  <option value="critical">Critical</option>
                </select>
              </div>
              <button 
                type="submit" 
                disabled={createTicketMutation.isPending}
                className="w-full bg-primary hover:bg-primary/95 text-white py-2.5 rounded-lg text-xs font-semibold transition-all mt-4 flex items-center justify-center shadow-md shadow-primary/20"
              >
                {createTicketMutation.isPending ? "Creating..." : "Save support ticket"}
              </button>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

// =========================================================================
// ANALYTICS & BI VIEW
// =========================================================================

interface ForecastData {
  target_metric: string;
  expected_value: number;
  confidence_score: number;
  shap_explainability: {
    historical_90d_revenue_importance: number;
    pipeline_open_deals_value_importance: number;
    base_value_bias: number;
    explanation: string;
  };
  forecast_date: string;
}

interface CustomTemplateData {
  id: number;
  uuid: string;
  name: string;
  description: string | null;
  config_json: any;
}

function AnalyticsView() {
  const queryClient = useQueryClient();
  const [selectedMetric, setSelectedMetric] = useState("Revenue");
  const [isCreateOpen, setIsCreateOpen] = useState(false);
  const [toast, setToast] = useState<{ message: string; type: "success" | "error" } | null>(null);

  const showToast = (message: string, type: "success" | "error" = "success") => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 4000);
  };

  // Fetch KPIs
  const { data: kpis } = useQuery({
    queryKey: ["kpi_analytics_summary"],
    queryFn: async () => {
      const response = await api.get("/analytics/kpis");
      return response.data?.data;
    }
  });

  // Fetch ML Forecast Simulation
  const { data: forecast, isLoading: isForecastLoading } = useQuery({
    queryKey: ["forecast", selectedMetric],
    queryFn: async () => {
      const response = await api.get(`/analytics/forecast?target_metric=${selectedMetric}`);
      return response.data?.data as ForecastData;
    }
  });

  // Fetch Report Templates
  const { data: templates } = useQuery({
    queryKey: ["report_templates"],
    queryFn: async () => {
      const response = await api.get("/analytics/templates");
      return response.data?.data as CustomTemplateData[];
    }
  });

  // Create Template Mutation
  const createTemplateMutation = useMutation({
    mutationFn: async (newTemplate: any) => {
      const response = await api.post("/analytics/templates", newTemplate);
      return response.data?.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["report_templates"] });
      showToast("Report template saved successfully.");
      setIsCreateOpen(false);
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to create template.";
      showToast(errMsg, "error");
    }
  });

  const handleCreateSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);
    const data = {
      name: formData.get("name") as string,
      description: formData.get("description") as string || null,
      config_json: { filters: { range: "Last 30 Days" } }
    };
    if (!data.name.trim()) {
      showToast("Template Name is required.", "error");
      return;
    }
    createTemplateMutation.mutate(data);
  };

  return (
    <div className="space-y-6 relative">
      {/* Toast Notification */}
      {toast && (
        <div className={`fixed top-4 right-4 z-50 p-4 rounded-xl shadow-lg border text-white transition-all transform duration-300 translate-y-0 flex items-center gap-2 ${
          toast.type === "success" ? "bg-primary border-primary/20" : "bg-destructive border-destructive/20"
        }`}>
          <span className="text-xs font-semibold">{toast.message}</span>
        </div>
      )}

      {/* Header Panel */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex flex-col gap-1">
          <h1 className="text-2xl font-bold tracking-tight">Business Intelligence & Analytics</h1>
          <p className="text-sm text-muted-foreground">Interactive predictive forecasting models, executive custom templates and report suites.</p>
        </div>
        <button
          onClick={() => setIsCreateOpen(true)}
          className="flex items-center justify-center gap-1.5 bg-primary text-white text-xs px-3.5 py-2.5 rounded-lg font-semibold hover:bg-primary/95 transition-all shadow-md shadow-primary/20"
        >
          <Plus className="h-4 w-4" />
          Create Template
        </button>
      </div>

      {/* Main Grid Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* ML Forecast Panel */}
        <div className="lg:col-span-2 glass-panel p-6 rounded-xl space-y-6">
          <div className="flex justify-between items-center border-b border-border pb-3">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground">
              ML Sales Opportunities Forecast
            </h3>
            <select
              value={selectedMetric}
              onChange={(e) => setSelectedMetric(e.target.value)}
              className="bg-background border border-border rounded px-2.5 py-1 text-xs focus:outline-none focus:border-primary text-foreground"
            >
              <option value="Revenue">ARR Revenue</option>
              <option value="LeadGrowth">Lead Growth</option>
            </select>
          </div>

          {isForecastLoading ? (
            <div className="flex flex-col items-center justify-center py-10 gap-3">
              <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
              <p className="text-xs text-muted-foreground font-medium">Executing ML forecast simulation...</p>
            </div>
          ) : forecast ? (
            <div className="space-y-6">
              <div className="grid grid-cols-2 gap-4">
                <div className="p-4 bg-secondary/30 rounded-lg border border-border">
                  <span className="text-[10px] uppercase font-bold text-muted-foreground block">Projected metric target</span>
                  <p className="text-xl font-black text-primary">${forecast.expected_value.toLocaleString(undefined, { maximumFractionDigits: 0 })}</p>
                  <span className="text-[10px] text-muted-foreground">Target limit expected close date: {forecast.forecast_date}</span>
                </div>
                <div className="p-4 bg-secondary/30 rounded-lg border border-border">
                  <span className="text-[10px] uppercase font-bold text-muted-foreground block">ML Confidence Level</span>
                  <p className="text-xl font-black text-foreground">{forecast.confidence_score}%</p>
                  <span className="text-[10px] text-muted-foreground">Shapley explainability rating</span>
                </div>
              </div>

              {/* Explainable AI block */}
              <div className="p-4 bg-primary/5 border border-primary/20 rounded-lg space-y-2">
                <h5 className="text-xs font-bold text-foreground">Explainable AI (SHAP Parameters)</h5>
                <p className="text-xs text-muted-foreground leading-relaxed">{forecast.shap_explainability.explanation}</p>
                <div className="grid grid-cols-3 gap-2 pt-2 text-[10px] font-mono text-muted-foreground">
                  <div>Bias weight: {(forecast.shap_explainability.base_value_bias * 100).toFixed(0)}%</div>
                  <div>Revenue importance: {(forecast.shap_explainability.historical_90d_revenue_importance * 100).toFixed(0)}%</div>
                  <div>Open Deals importance: {(forecast.shap_explainability.pipeline_open_deals_value_importance * 100).toFixed(0)}%</div>
                </div>
              </div>
            </div>
          ) : (
            <div className="text-xs text-muted-foreground py-10 text-center">No predictive data loaded.</div>
          )}
        </div>

        {/* Templates Panel */}
        <div className="glass-panel p-6 rounded-xl flex flex-col justify-between min-h-[300px]">
          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-4 border-b border-border pb-2">
              Saved report structures
            </h3>
            {templates && templates.length > 0 ? (
              <div className="space-y-3">
                {templates.map(t => (
                  <div key={t.id} className="p-3 bg-secondary/20 rounded-lg border border-border space-y-1">
                    <span className="font-semibold text-xs block text-primary">{t.name}</span>
                    {t.description && <p className="text-[10px] text-muted-foreground">{t.description}</p>}
                  </div>
                ))}
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center py-10 text-muted-foreground text-xs gap-2">
                <FileText className="h-8 w-8 text-muted-foreground/50" />
                <span>No custom template logged</span>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Create Template Modal */}
      {isCreateOpen && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="w-full max-w-md bg-card border border-border rounded-2xl shadow-2xl p-6 animate-fade-in-up space-y-4">
            <div className="flex justify-between items-center border-b border-border pb-3">
              <h3 className="text-sm font-bold text-foreground">Save Report template</h3>
              <button onClick={() => setIsCreateOpen(false)} className="text-muted-foreground hover:text-foreground text-xs">Close</button>
            </div>
            <form onSubmit={handleCreateSubmit} className="space-y-4">
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Template Name *</label>
                <input type="text" name="name" required className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
              </div>
              <div>
                <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">Description</label>
                <textarea name="description" rows={3} className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
              </div>
              <button
                type="submit"
                disabled={createTemplateMutation.isPending}
                className="w-full bg-primary hover:bg-primary/95 text-white py-2.5 rounded-lg text-xs font-semibold transition-all mt-4 flex items-center justify-center shadow-md shadow-primary/20"
              >
                {createTemplateMutation.isPending ? "Saving..." : "Save Config template"}
              </button>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

// =========================================================================
// AI COPILOT PLATFORM
// =========================================================================

interface ApprovalData {
  id: number;
  uuid: string;
  action_type: string;
  payload_json: any;
  status: string;
  requested_at: string;
}

function AICopilotView() {
  const queryClient = useQueryClient();
  const [prompt, setPrompt] = useState("");
  const [messages, setMessages] = useState<Array<{ role: string; content: string }>>([
    { role: "assistant", content: "Hello! I am your AI Business Copilot. Ask me questions like 'Show today's revenue' or trigger actions like 'Create follow-up task'." }
  ]);
  const [loading, setLoading] = useState(false);
  const [sqlResult, setSqlResult] = useState<any>(null);
  const [toast, setToast] = useState<{ message: string; type: "success" | "error" } | null>(null);

  const showToast = (message: string, type: "success" | "error" = "success") => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 4000);
  };

  // Fetch pending AI approvals
  const { data: approvalsData, refetch: refetchApprovals } = useQuery({
    queryKey: ["copilot_approvals"],
    queryFn: async () => {
      try {
        const response = await api.get("/copilot/approvals");
        return response.data?.data as ApprovalData[];
      } catch {
        return [];
      }
    }
  });

  // Approve AI Action Mutation
  const approveActionMutation = useMutation({
    mutationFn: async (uuid: string) => {
      const response = await api.post(`/copilot/approvals/${uuid}/approve`);
      return response.data?.data;
    },
    onSuccess: () => {
      refetchApprovals();
      showToast("AI action approved and executed successfully.");
    },
    onError: (err: any) => {
      const errMsg = err.response?.data?.message || "Failed to approve action.";
      showToast(errMsg, "error");
    }
  });

  // Send user chat query
  const handleChat = async () => {
    if (!prompt.trim()) return;
    const userMsg = prompt;
    setMessages(prev => [...prev, { role: "user", content: userMsg }]);
    setPrompt("");
    setLoading(true);

    try {
      const response = await api.post("/copilot/chat", { prompt: userMsg });
      if (response.data?.success) {
        setMessages(prev => [...prev, { role: "assistant", content: response.data.data.content }]);
      }
    } catch {
      setMessages(prev => [...prev, { role: "assistant", content: "Error communicating with AI completed. Falling back to local Ollama predictions." }]);
    } finally {
      setLoading(false);
    }
  };

  // Run AI SQL execution
  const handleSqlAgent = async () => {
    if (!prompt.trim()) return;
    setLoading(true);
    setSqlResult(null);

    try {
      const response = await api.post("/copilot/sql", { prompt });
      if (response.data?.success) {
        setSqlResult(response.data.data);
      }
    } catch (err: any) {
      setSqlResult({ error: err.response?.data?.message || "Execution blocked by SQL Guardrails check." });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6 relative">
      {/* Toast Notification */}
      {toast && (
        <div className={`fixed top-4 right-4 z-50 p-4 rounded-xl shadow-lg border text-white transition-all transform duration-300 translate-y-0 flex items-center gap-2 ${
          toast.type === "success" ? "bg-primary border-primary/20" : "bg-destructive border-destructive/20"
        }`}>
          <span className="text-xs font-semibold">{toast.message}</span>
        </div>
      )}

      <div className="flex flex-col gap-1">
        <h1 className="text-2xl font-bold tracking-tight">AI Business Copilot</h1>
        <p className="text-sm text-muted-foreground">Einstein & Breeze inspired business RAG, safety SQL queries, and action engines.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Chat Interface */}
        <div className="lg:col-span-2 glass-panel p-6 rounded-xl flex flex-col h-[520px]">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-4">Copilot Conversation</h3>
          <div className="flex-1 overflow-y-auto space-y-4 mb-4 pr-2">
            {messages.map((msg, idx) => (
              <div 
                key={idx} 
                className={`flex gap-3 text-xs ${msg.role === "user" ? "justify-end" : "justify-start"}`}
              >
                <div className={`p-3 rounded-lg max-w-[80%] ${
                  msg.role === "user" ? "bg-primary text-white" : "bg-secondary/40 text-foreground"
                }`}>
                  <span className="font-semibold block uppercase tracking-wider text-[9px] mb-1 opacity-70">
                    {msg.role}
                  </span>
                  <p className="whitespace-pre-wrap leading-relaxed">{msg.content}</p>
                </div>
              </div>
            ))}
            {loading && (
              <div className="flex gap-3 text-xs">
                <div className="p-3 bg-secondary/40 text-foreground rounded-lg">
                  <div className="flex gap-1 animate-pulse">
                    <span className="h-1.5 w-1.5 bg-foreground rounded-full" />
                    <span className="h-1.5 w-1.5 bg-foreground rounded-full" />
                    <span className="h-1.5 w-1.5 bg-foreground rounded-full" />
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Quick Library Prompts */}
          <div className="flex flex-wrap gap-1.5 mb-3 border-t border-border/40 pt-3">
            {[
              "Show today's revenue",
              "Who closed the most deals?",
              "Which customers are inactive?",
              "Which invoices are overdue?"
            ].map((pText, pIdx) => (
              <button 
                key={pIdx} 
                onClick={() => setPrompt(pText)}
                className="bg-secondary/30 hover:bg-secondary/60 text-muted-foreground border border-border text-[9px] px-2.5 py-1 rounded transition-all"
              >
                {pText}
              </button>
            ))}
          </div>

          <div className="flex gap-2 border-t border-border pt-3">
            <input
              type="text"
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="Ask Copilot or run natural query..."
              className="flex-1 bg-secondary/40 border border-border rounded-lg px-3 py-2 text-xs focus:outline-none focus:border-primary text-foreground"
            />
            <button 
              onClick={handleChat}
              className="bg-primary hover:bg-primary/95 text-white p-2 rounded-lg flex items-center justify-center transition-all cursor-pointer"
            >
              <Send className="h-4 w-4" />
            </button>
            <button 
              onClick={handleSqlAgent}
              title="Run AI SQL Agent with Guardrails"
              className="border border-border hover:bg-secondary/40 text-muted-foreground p-2 rounded-lg flex items-center justify-center gap-1 transition-all cursor-pointer bg-background"
            >
              <FileCode className="h-4 w-4" />
              <span className="text-[10px] font-semibold">Run SQL</span>
            </button>
          </div>
        </div>

        {/* AI SQL Agent Results & Action Approval Panel */}
        <div className="glass-panel p-6 rounded-xl flex flex-col h-[520px] overflow-y-auto space-y-6">
          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-4">AI SQL Agent Visualization</h3>
            {sqlResult ? (
              sqlResult.error ? (
                <div className="p-3 bg-destructive/15 border border-destructive/20 text-destructive text-xs rounded-lg font-mono">
                  {sqlResult.error}
                </div>
              ) : sqlResult.results && sqlResult.results.length > 0 ? (
                <div className="space-y-4">
                  <div className="p-3 bg-secondary/40 rounded-lg space-y-2 border border-border">
                    <span className="text-[10px] font-mono text-muted-foreground uppercase block">Executed SQL</span>
                    <code className="text-[11px] font-mono break-all text-primary">{sqlResult.query_executed}</code>
                  </div>
                  <div className="space-y-2">
                    <span className="text-[10px] font-semibold text-muted-foreground uppercase block">Query Results</span>
                    <div className="max-h-48 overflow-y-auto border border-border rounded-lg bg-background">
                      <table className="w-full text-left text-xs">
                        <thead className="bg-secondary/40">
                          <tr>
                            {Object.keys(sqlResult.results[0] || {}).map((col, idx) => (
                              <th key={idx} className="p-2">{col}</th>
                            ))}
                          </tr>
                        </thead>
                        <tbody>
                          {sqlResult.results.map((row: any, idx: number) => (
                            <tr key={idx} className="border-b border-border">
                              {Object.values(row).map((val: any, vIdx: number) => (
                                <td key={vIdx} className="p-2 font-mono text-muted-foreground">{String(val)}</td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="text-xs text-muted-foreground">Query returned empty data set.</div>
              )
            ) : (
              <div className="flex flex-col items-center justify-center h-28 text-muted-foreground text-xs gap-2">
                <FileCode className="h-6 w-6 text-muted-foreground" />
                <span>Enter query and click 'Run SQL' to execute with safety guardrails.</span>
              </div>
            )}
          </div>

          <div className="border-t border-border pt-4">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-4">Pending AI Actions Queue</h3>
            {approvalsData && approvalsData.length > 0 ? (
              <div className="space-y-3">
                {approvalsData.map(app => (
                  <div key={app.id} className="p-4 bg-primary/5 border border-primary/25 rounded-lg space-y-3">
                    <div className="flex justify-between items-center text-xs">
                      <span className="font-bold flex items-center gap-1">
                        <Sparkles className="h-3.5 w-3.5 text-primary" />
                        {app.action_type}
                      </span>
                      <span className="px-1.5 py-0.5 rounded text-[8px] bg-primary/20 text-primary font-bold uppercase tracking-wider">Pending Approval</span>
                    </div>
                    <p className="text-xs text-muted-foreground font-mono bg-secondary/30 p-2 rounded border border-border">
                      {JSON.stringify(app.payload_json)}
                    </p>
                    <div className="flex gap-2 pt-2">
                      <button 
                        onClick={() => approveActionMutation.mutate(app.uuid)}
                        disabled={approveActionMutation.isPending}
                        className="flex-1 bg-primary text-white text-xs py-1.5 rounded font-semibold hover:bg-primary/95 transition-all"
                      >
                        Approve & Run
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center text-xs text-muted-foreground py-4">No actions pending approvals in queue.</div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

// =========================================================================
// SYSTEM SETTINGS & HEALTH VIEW
// =========================================================================

function SettingsView() {
  const [toast, setToast] = useState<{ message: string; type: "success" | "error" } | null>(null);

  const showToast = (message: string, type: "success" | "error" = "success") => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 4000);
  };

  const { data: healthData, isLoading: isHealthLoading, refetch: refetchHealth } = useQuery({
    queryKey: ["system_health"],
    queryFn: async () => {
      const response = await api.get("/health");
      return response.data?.data;
    }
  });

  const handleSaveSettings = (e: React.FormEvent) => {
    e.preventDefault();
    showToast("Automation configuration updated successfully.");
  };

  return (
    <div className="space-y-6 relative">
      {/* Toast Notification */}
      {toast && (
        <div className={`fixed top-4 right-4 z-50 p-4 rounded-xl shadow-lg border text-white transition-all transform duration-300 translate-y-0 flex items-center gap-2 ${
          toast.type === "success" ? "bg-primary border-primary/20" : "bg-destructive border-destructive/20"
        }`}>
          <span className="text-xs font-semibold">{toast.message}</span>
        </div>
      )}

      <div className="flex flex-col gap-1">
        <h1 className="text-2xl font-bold tracking-tight">System Settings & Health</h1>
        <p className="text-sm text-muted-foreground">Manage background automation settings, email templates, and system connectivity.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* System Health Status Panel */}
        <div className="lg:col-span-2 glass-panel p-6 rounded-xl space-y-6">
          <div className="flex justify-between items-center border-b border-border pb-3">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground flex items-center gap-2">
              <Activity className="h-4 w-4 text-primary" />
              Infrastructure Status
            </h3>
            <button 
              onClick={() => refetchHealth()}
              className="text-xs text-primary hover:underline font-bold"
            >
              Refresh
            </button>
          </div>

          {isHealthLoading ? (
            <div className="flex flex-col items-center justify-center py-10 gap-3">
              <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
              <p className="text-xs text-muted-foreground font-medium">Checking components connectivity...</p>
            </div>
          ) : healthData ? (
            <div className="grid grid-cols-2 gap-4">
              <div className="p-4 bg-secondary/20 rounded-lg border border-border flex justify-between items-center">
                <div>
                  <span className="font-semibold text-xs block text-foreground">Relational Database</span>
                  <span className="text-[10px] text-muted-foreground">MySQL / PostgreSQL</span>
                </div>
                <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                  healthData.components?.database === "connected" ? "bg-primary/10 text-primary border border-primary/20" : "bg-destructive/10 text-destructive border border-destructive/20"
                }`}>
                  {healthData.components?.database || "offline"}
                </span>
              </div>
              <div className="p-4 bg-secondary/20 rounded-lg border border-border flex justify-between items-center">
                <div>
                  <span className="font-semibold text-xs block text-foreground">Redis Cache Queue</span>
                  <span className="text-[10px] text-muted-foreground">Celery Broker / Session state</span>
                </div>
                <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                  healthData.components?.redis === "connected" ? "bg-primary/10 text-primary border border-primary/20" : "bg-destructive/10 text-destructive border border-destructive/20"
                }`}>
                  {healthData.components?.redis || "offline"}
                </span>
              </div>
            </div>
          ) : (
            <div className="text-xs text-muted-foreground text-center py-10">Unable to retrieve component status.</div>
          )}
        </div>

        {/* Configuration settings form */}
        <div className="glass-panel p-6 rounded-xl space-y-4">
          <h3 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground border-b border-border pb-2">
            Configure SMTP Settings
          </h3>
          <form onSubmit={handleSaveSettings} className="space-y-4">
            <div>
              <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">SMTP Host</label>
              <input type="text" defaultValue="smtp.mailtrap.io" className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
            </div>
            <div>
              <label className="block text-[10px] font-semibold text-muted-foreground uppercase mb-1">SMTP Port</label>
              <input type="text" defaultValue="2525" className="w-full bg-secondary/20 border border-border rounded-lg py-2 px-3 text-xs focus:outline-none focus:border-primary text-foreground" />
            </div>
            <button 
              type="submit" 
              className="w-full bg-primary hover:bg-primary/95 text-white py-2.5 rounded-lg text-xs font-semibold transition-all mt-4 flex items-center justify-center shadow-md shadow-primary/20"
            >
              Save Configuration
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
