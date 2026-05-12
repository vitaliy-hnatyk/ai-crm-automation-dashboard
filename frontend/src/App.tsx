import React, { useEffect, useState } from 'react';
import { Activity, BarChart3, Bot, CheckCircle2, LayoutDashboard, LogOut, Plus, RefreshCw, Target, Users } from 'lucide-react';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { api, clearToken, getToken, setToken } from './api';

type User = { id: string; name: string; email: string; role: string; status: string };
type Lead = { id: string; source: string; status: string; score: number; priority: string; notes: string; created_at: string; contact_id?: string | null };
type Deal = { id: string; name: string; stage: string; value: number; probability: number; status: string; expected_close_date?: string | null };
type Task = { id: string; title: string; description: string; priority: string; status: string; due_at?: string | null };
type ActivityItem = { id: string; type: string; subject: string; body: string; activity_at: string };
type Company = { id: string; name: string; industry: string };
type Contact = { id: string; first_name: string; last_name: string; email: string; company_id?: string | null };
type Dashboard = { total_pipeline_value: number; open_deals: number; won_deals: number; lead_count: number; conversion_rate: number; completed_tasks: number; pending_tasks: number; ai_insights_created: number };

type Tab = 'dashboard' | 'leads' | 'deals' | 'tasks' | 'ai';

const money = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 });

function App() {
  const [tokenExists, setTokenExists] = useState(Boolean(getToken()));
  const [user, setUser] = useState<User | null>(null);
  const [tab, setTab] = useState<Tab>('dashboard');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [funnel, setFunnel] = useState<{ stages: { stage: string; count: number }[] }>({ stages: [] });
  const [leads, setLeads] = useState<Lead[]>([]);
  const [deals, setDeals] = useState<Deal[]>([]);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [activities, setActivities] = useState<ActivityItem[]>([]);
  const [companies, setCompanies] = useState<Company[]>([]);
  const [contacts, setContacts] = useState<Contact[]>([]);

  async function loadAll() {
    if (!getToken()) return;
    setLoading(true);
    setError('');
    try {
      const [me, dash, funnelData, leadsData, dealsData, tasksData, activityData, companyData, contactData] = await Promise.all([
        api<User>('/v1/users/me'),
        api<Dashboard>('/v1/analytics/dashboard'),
        api<{ stages: { stage: string; count: number }[] }>('/v1/analytics/funnel'),
        api<Lead[]>('/v1/leads'),
        api<Deal[]>('/v1/deals'),
        api<Task[]>('/v1/tasks'),
        api<ActivityItem[]>('/v1/activities'),
        api<Company[]>('/v1/companies'),
        api<Contact[]>('/v1/contacts'),
      ]);
      setUser(me);
      setDashboard(dash);
      setFunnel(funnelData);
      setLeads(leadsData);
      setDeals(dealsData);
      setTasks(tasksData);
      setActivities(activityData);
      setCompanies(companyData);
      setContacts(contactData);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load data');
      if ((err as Error).message.includes('token')) {
        clearToken();
        setTokenExists(false);
      }
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadAll();
  }, [tokenExists]);

  function logout() {
    clearToken();
    setTokenExists(false);
    setUser(null);
  }

  if (!tokenExists) {
    return <LoginScreen onLogin={() => setTokenExists(true)} />;
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <Bot size={28} />
          <div>
            <strong>AI CRM</strong>
            <span>Automation Dashboard</span>
          </div>
        </div>

        <nav>
          <NavButton active={tab === 'dashboard'} onClick={() => setTab('dashboard')} icon={<LayoutDashboard size={18} />} label="Dashboard" />
          <NavButton active={tab === 'leads'} onClick={() => setTab('leads')} icon={<Users size={18} />} label="Leads" />
          <NavButton active={tab === 'deals'} onClick={() => setTab('deals')} icon={<Target size={18} />} label="Deals" />
          <NavButton active={tab === 'tasks'} onClick={() => setTab('tasks')} icon={<CheckCircle2 size={18} />} label="Tasks" />
          <NavButton active={tab === 'ai'} onClick={() => setTab('ai')} icon={<Bot size={18} />} label="AI Tools" />
        </nav>

        <div className="sidebar-footer">
          <div className="user-card">
            <strong>{user?.name || 'CRM User'}</strong>
            <span>{user?.email}</span>
          </div>
          <button className="ghost-button" onClick={logout}><LogOut size={16} /> Logout</button>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <p className="eyebrow">Working MVP Project</p>
            <h1>{titleForTab(tab)}</h1>
          </div>
          <button className="primary-button" onClick={loadAll} disabled={loading}>
            <RefreshCw size={16} className={loading ? 'spin' : ''} /> Refresh
          </button>
        </header>

        {error && <div className="alert">{error}</div>}

        {tab === 'dashboard' && <DashboardView dashboard={dashboard} funnel={funnel.stages} deals={deals} leads={leads} tasks={tasks} />}
        {tab === 'leads' && <LeadsView leads={leads} contacts={contacts} reload={loadAll} setError={setError} />}
        {tab === 'deals' && <DealsView deals={deals} companies={companies} leads={leads} reload={loadAll} setError={setError} />}
        {tab === 'tasks' && <TasksView tasks={tasks} leads={leads} deals={deals} reload={loadAll} setError={setError} />}
        {tab === 'ai' && <AIView leads={leads} deals={deals} activities={activities} reload={loadAll} setError={setError} />}
      </main>
    </div>
  );
}

function LoginScreen({ onLogin }: { onLogin: () => void }) {
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [name, setName] = useState('Sales User');
  const [email, setEmail] = useState('admin@example.com');
  const [password, setPassword] = useState('admin123');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      if (mode === 'register') {
        await api('/v1/auth/register', {
          method: 'POST',
          body: JSON.stringify({ name, email, password }),
        });
      }
      const result = await api<{ access_token: string }>('/v1/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password }),
      });
      setToken(result.access_token);
      onLogin();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Authentication failed');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="login-page">
      <form className="login-card" onSubmit={submit}>
        <div className="brand center">
          <Bot size={34} />
          <div>
            <strong>AI CRM</strong>
            <span>Automation Dashboard</span>
          </div>
        </div>
        <h1>{mode === 'login' ? 'Sign in' : 'Create account'}</h1>
        <p className="muted">Use admin@example.com / admin123 for seeded demo data.</p>
        {mode === 'register' && <Input label="Name" value={name} onChange={setName} />}
        <Input label="Email" value={email} onChange={setEmail} />
        <Input label="Password" value={password} onChange={setPassword} type="password" />
        {error && <div className="alert">{error}</div>}
        <button className="primary-button full" disabled={loading}>{loading ? 'Loading...' : mode === 'login' ? 'Login' : 'Register and Login'}</button>
        <button className="link-button" type="button" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>
          {mode === 'login' ? 'Create a new account' : 'Back to login'}
        </button>
      </form>
    </div>
  );
}

function DashboardView({ dashboard, funnel, deals, leads, tasks }: { dashboard: Dashboard | null; funnel: { stage: string; count: number }[]; deals: Deal[]; leads: Lead[]; tasks: Task[] }) {
  const hotLeads = leads.filter((lead) => lead.priority === 'high').length;
  const openTasks = tasks.filter((task) => task.status !== 'completed').length;

  return (
    <section className="stack">
      <div className="grid cards-grid">
        <StatCard label="Pipeline Value" value={money.format(dashboard?.total_pipeline_value || 0)} icon={<BarChart3 />} />
        <StatCard label="Open Deals" value={dashboard?.open_deals ?? 0} icon={<Target />} />
        <StatCard label="Leads" value={dashboard?.lead_count ?? leads.length} icon={<Users />} />
        <StatCard label="Pending Tasks" value={dashboard?.pending_tasks ?? openTasks} icon={<CheckCircle2 />} />
        <StatCard label="Hot Leads" value={hotLeads} icon={<Activity />} />
        <StatCard label="AI Insights" value={dashboard?.ai_insights_created ?? 0} icon={<Bot />} />
      </div>

      <div className="grid two-col">
        <div className="panel">
          <h2>Sales Funnel</h2>
          <div className="chart-wrap">
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={funnel}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="stage" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="count" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="panel">
          <h2>Recent Deals</h2>
          <div className="list">
            {deals.slice(0, 5).map((deal) => <DealRow key={deal.id} deal={deal} />)}
          </div>
        </div>
      </div>
    </section>
  );
}

function LeadsView({ leads, contacts, reload, setError }: { leads: Lead[]; contacts: Contact[]; reload: () => void; setError: (value: string) => void }) {
  const [notes, setNotes] = useState('Interested in demo, pricing, and sales automation.');
  const [source, setSource] = useState('Website');
  const [contactId, setContactId] = useState('');

  async function createLead(e: React.FormEvent) {
    e.preventDefault();
    try {
      await api('/v1/leads', { method: 'POST', body: JSON.stringify({ source, notes, contact_id: contactId || null }) });
      setNotes('');
      reload();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create lead');
    }
  }

  async function scoreLead(id: string) {
    try {
      await api(`/v1/ai/leads/${id}/score`, { method: 'POST' });
      reload();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to score lead');
    }
  }

  return (
    <section className="grid two-col align-start">
      <div className="panel">
        <h2>Create Lead</h2>
        <form onSubmit={createLead} className="form-grid">
          <label>Source<select value={source} onChange={(e) => setSource(e.target.value)}><option>Website</option><option>LinkedIn</option><option>Referral</option><option>Event</option></select></label>
          <label>Contact<select value={contactId} onChange={(e) => setContactId(e.target.value)}><option value="">No contact</option>{contacts.map((c) => <option key={c.id} value={c.id}>{c.first_name} {c.last_name}</option>)}</select></label>
          <label className="full-width">Notes<textarea value={notes} onChange={(e) => setNotes(e.target.value)} rows={5} /></label>
          <button className="primary-button"><Plus size={16} /> Add Lead</button>
        </form>
      </div>
      <div className="panel">
        <h2>Leads</h2>
        <div className="list">
          {leads.map((lead) => <LeadRow key={lead.id} lead={lead} onScore={() => scoreLead(lead.id)} />)}
        </div>
      </div>
    </section>
  );
}

function DealsView({ deals, companies, leads, reload, setError }: { deals: Deal[]; companies: Company[]; leads: Lead[]; reload: () => void; setError: (value: string) => void }) {
  const [name, setName] = useState('CRM Automation Package');
  const [value, setValue] = useState(12000);
  const [companyId, setCompanyId] = useState(companies[0]?.id || '');
  const [leadId, setLeadId] = useState(leads[0]?.id || '');

  useEffect(() => {
    if (!companyId && companies[0]?.id) setCompanyId(companies[0].id);
    if (!leadId && leads[0]?.id) setLeadId(leads[0].id);
  }, [companies, leads]);

  async function createDeal(e: React.FormEvent) {
    e.preventDefault();
    try {
      await api('/v1/deals', {
        method: 'POST',
        body: JSON.stringify({ name, value: Number(value), company_id: companyId || null, lead_id: leadId || null, stage: 'discovery', probability: 30 }),
      });
      reload();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create deal');
    }
  }

  async function updateStage(id: string, stage: string) {
    try {
      await api(`/v1/deals/${id}/stage`, { method: 'PATCH', body: JSON.stringify({ stage }) });
      reload();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update deal');
    }
  }

  return (
    <section className="grid two-col align-start">
      <div className="panel">
        <h2>Create Deal</h2>
        <form onSubmit={createDeal} className="form-grid">
          <Input label="Deal Name" value={name} onChange={setName} />
          <Input label="Value" value={String(value)} onChange={(v) => setValue(Number(v))} type="number" />
          <label>Company<select value={companyId} onChange={(e) => setCompanyId(e.target.value)}><option value="">No company</option>{companies.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}</select></label>
          <label>Lead<select value={leadId} onChange={(e) => setLeadId(e.target.value)}><option value="">No lead</option>{leads.map((l) => <option key={l.id} value={l.id}>{l.source} - {l.priority}</option>)}</select></label>
          <button className="primary-button"><Plus size={16} /> Add Deal</button>
        </form>
      </div>
      <div className="panel">
        <h2>Deals</h2>
        <div className="list">
          {deals.map((deal) => <DealRow key={deal.id} deal={deal} onStageChange={(stage) => updateStage(deal.id, stage)} />)}
        </div>
      </div>
    </section>
  );
}

function TasksView({ tasks, leads, deals, reload, setError }: { tasks: Task[]; leads: Lead[]; deals: Deal[]; reload: () => void; setError: (value: string) => void }) {
  const [title, setTitle] = useState('Follow up with customer');
  const [description, setDescription] = useState('Send pricing details and schedule a demo.');
  const [leadId, setLeadId] = useState('');
  const [dealId, setDealId] = useState('');

  async function createTask(e: React.FormEvent) {
    e.preventDefault();
    try {
      await api('/v1/tasks', { method: 'POST', body: JSON.stringify({ title, description, lead_id: leadId || null, deal_id: dealId || null, priority: 'high' }) });
      reload();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create task');
    }
  }

  async function completeTask(id: string) {
    try {
      await api(`/v1/tasks/${id}/complete`, { method: 'PATCH' });
      reload();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to complete task');
    }
  }

  return (
    <section className="grid two-col align-start">
      <div className="panel">
        <h2>Create Task</h2>
        <form onSubmit={createTask} className="form-grid">
          <Input label="Title" value={title} onChange={setTitle} />
          <label className="full-width">Description<textarea value={description} onChange={(e) => setDescription(e.target.value)} rows={4} /></label>
          <label>Lead<select value={leadId} onChange={(e) => setLeadId(e.target.value)}><option value="">No lead</option>{leads.map((l) => <option key={l.id} value={l.id}>{l.source} - score {l.score}</option>)}</select></label>
          <label>Deal<select value={dealId} onChange={(e) => setDealId(e.target.value)}><option value="">No deal</option>{deals.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}</select></label>
          <button className="primary-button"><Plus size={16} /> Add Task</button>
        </form>
      </div>
      <div className="panel">
        <h2>Tasks</h2>
        <div className="list">
          {tasks.map((task) => <TaskRow key={task.id} task={task} onComplete={() => completeTask(task.id)} />)}
        </div>
      </div>
    </section>
  );
}

function AIView({ leads, deals, activities, reload, setError }: { leads: Lead[]; deals: Deal[]; activities: ActivityItem[]; reload: () => void; setError: (value: string) => void }) {
  const [result, setResult] = useState<any>(null);
  const [selectedLead, setSelectedLead] = useState(leads[0]?.id || '');
  const [selectedDeal, setSelectedDeal] = useState(deals[0]?.id || '');
  const [selectedActivity, setSelectedActivity] = useState(activities[0]?.id || '');

  useEffect(() => {
    if (!selectedLead && leads[0]?.id) setSelectedLead(leads[0].id);
    if (!selectedDeal && deals[0]?.id) setSelectedDeal(deals[0].id);
    if (!selectedActivity && activities[0]?.id) setSelectedActivity(activities[0].id);
  }, [leads, deals, activities]);

  async function run(path: string, body?: unknown) {
    try {
      const data = await api(path, { method: 'POST', ...(body ? { body: JSON.stringify(body) } : {}) });
      setResult(data);
      reload();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'AI action failed');
    }
  }

  return (
    <section className="grid two-col align-start">
      <div className="panel">
        <h2>AI Actions</h2>
        <div className="form-grid">
          <label>Lead<select value={selectedLead} onChange={(e) => setSelectedLead(e.target.value)}>{leads.map((lead) => <option key={lead.id} value={lead.id}>{lead.source} - score {lead.score}</option>)}</select></label>
          <button className="primary-button" onClick={() => run(`/v1/ai/leads/${selectedLead}/score`)}>Score Lead</button>
          <label>Deal<select value={selectedDeal} onChange={(e) => setSelectedDeal(e.target.value)}>{deals.map((deal) => <option key={deal.id} value={deal.id}>{deal.name}</option>)}</select></label>
          <button className="primary-button" onClick={() => run(`/v1/ai/deals/${selectedDeal}/next-action`)}>Recommend Next Action</button>
          <label>Activity<select value={selectedActivity} onChange={(e) => setSelectedActivity(e.target.value)}>{activities.map((activity) => <option key={activity.id} value={activity.id}>{activity.subject}</option>)}</select></label>
          <button className="primary-button" onClick={() => run(`/v1/ai/activities/${selectedActivity}/summarize`)}>Summarize Activity</button>
          <button className="secondary-button full-width" onClick={() => run('/v1/ai/email-drafts', { lead_id: selectedLead || null, purpose: 'follow_up_after_demo', tone: 'professional', extra_context: 'Please include pricing and workflow automation details.' })}>Generate Email Draft</button>
        </div>
      </div>
      <div className="panel">
        <h2>AI Result</h2>
        <pre className="result-box">{result ? JSON.stringify(result, null, 2) : 'Run an AI action to see output here.'}</pre>
      </div>
    </section>
  );
}

function NavButton({ active, onClick, icon, label }: { active: boolean; onClick: () => void; icon: React.ReactNode; label: string }) {
  return <button className={`nav-button ${active ? 'active' : ''}`} onClick={onClick}>{icon}<span>{label}</span></button>;
}

function StatCard({ label, value, icon }: { label: string; value: string | number; icon: React.ReactNode }) {
  return <div className="stat-card"><div className="stat-icon">{icon}</div><span>{label}</span><strong>{value}</strong></div>;
}

function LeadRow({ lead, onScore }: { lead: Lead; onScore: () => void }) {
  return (
    <div className="row-card">
      <div>
        <strong>{lead.source} lead</strong>
        <p>{lead.notes || 'No notes yet.'}</p>
        <div className="badges"><span>{lead.status}</span><span>{lead.priority}</span><span>Score {lead.score}</span></div>
      </div>
      <button className="small-button" onClick={onScore}>AI score</button>
    </div>
  );
}

function DealRow({ deal, onStageChange }: { deal: Deal; onStageChange?: (stage: string) => void }) {
  return (
    <div className="row-card">
      <div>
        <strong>{deal.name}</strong>
        <p>{money.format(deal.value)} · {deal.probability}% probability</p>
        <div className="badges"><span>{deal.stage}</span><span>{deal.status}</span></div>
      </div>
      {onStageChange && <select value={deal.stage} onChange={(e) => onStageChange(e.target.value)}><option>discovery</option><option>demo</option><option>proposal</option><option>negotiation</option><option>won</option><option>lost</option></select>}
    </div>
  );
}

function TaskRow({ task, onComplete }: { task: Task; onComplete: () => void }) {
  return (
    <div className="row-card">
      <div>
        <strong>{task.title}</strong>
        <p>{task.description}</p>
        <div className="badges"><span>{task.priority}</span><span>{task.status}</span></div>
      </div>
      {task.status !== 'completed' && <button className="small-button" onClick={onComplete}>Complete</button>}
    </div>
  );
}

function Input({ label, value, onChange, type = 'text' }: { label: string; value: string; onChange: (value: string) => void; type?: string }) {
  return <label>{label}<input type={type} value={value} onChange={(e) => onChange(e.target.value)} /></label>;
}

function titleForTab(tab: Tab) {
  return { dashboard: 'Dashboard', leads: 'Lead Management', deals: 'Deal Pipeline', tasks: 'Task Management', ai: 'AI Automation Tools' }[tab];
}

export default App;
