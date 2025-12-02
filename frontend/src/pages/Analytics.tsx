import { useQuery } from '@tanstack/react-query'
import { analyticsAPI } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  AreaChart,
  Area,
} from 'recharts'

// Crisp SVG Icons
const Icons = {
  chart: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M3 3v18h18" />
      <path d="M18 9l-5 5-4-4-3 3" />
    </svg>
  ),
  mail: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <rect width="20" height="16" x="2" y="4" rx="2" />
      <path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7" />
    </svg>
  ),
  eye: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z" />
      <circle cx="12" cy="12" r="3" />
    </svg>
  ),
  message: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
    </svg>
  ),
  target: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="10" />
      <circle cx="12" cy="12" r="6" />
      <circle cx="12" cy="12" r="2" />
    </svg>
  ),
  clipboard: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2" />
      <rect x="8" y="2" width="8" height="4" rx="1" ry="1" />
    </svg>
  ),
}

export default function Analytics() {
  const { data, isLoading } = useQuery({
    queryKey: ['analytics'],
    queryFn: () => analyticsAPI.get(),
  })

  const analytics = data?.data || {}
  const recentData = analytics.recent_analytics || []

  const statCards = [
    { 
      label: 'Total Leads', 
      value: analytics.total_leads || 0, 
      icon: Icons.clipboard, 
      change: '+12%',
      changeType: 'positive',
      color: 'gradient-bee',
      textColor: 'text-black'
    },
    { 
      label: 'Emails Sent', 
      value: analytics.total_emails_sent || 0, 
      icon: Icons.mail, 
      change: '+8%',
      changeType: 'positive',
      color: 'bg-foreground',
      textColor: 'text-primary'
    },
    { 
      label: 'Open Rate', 
      value: `${analytics.open_rate?.toFixed(1) || 0}%`, 
      icon: Icons.eye, 
      change: '+2.1%',
      changeType: 'positive',
      color: 'bg-accent',
      textColor: 'text-accent-foreground'
    },
    { 
      label: 'Response Rate', 
      value: `${analytics.response_rate?.toFixed(1) || 0}%`, 
      icon: Icons.message, 
      change: '+3.5%',
      changeType: 'positive',
      color: 'gradient-bee',
      textColor: 'text-black'
    },
  ]

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="flex flex-col items-center gap-4">
          <div className="w-14 h-14 rounded-xl gradient-bee flex items-center justify-center animate-pulse">
            <svg className="animate-spin h-6 w-6 text-black" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
            </svg>
          </div>
          <p className="text-muted-foreground font-medium">Loading analytics...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-foreground tracking-tight">Analytics</h1>
        <p className="mt-1 text-muted-foreground">
          Track your recruiting performance and insights
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map((stat, i) => (
          <Card key={i} className="shadow-card hover:shadow-card-hover transition-all duration-300 overflow-hidden">
            <CardContent className="p-6">
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-sm text-muted-foreground font-semibold">{stat.label}</p>
                  <p className="text-3xl font-black mt-2 text-foreground">{stat.value}</p>
                  <div className={`flex items-center gap-1 mt-2 text-sm font-bold ${
                    stat.changeType === 'positive' ? 'text-emerald-600 dark:text-emerald-400' : 'text-red-600 dark:text-red-400'
                  }`}>
                    <span>{stat.changeType === 'positive' ? '↑' : '↓'}</span>
                    <span>{stat.change}</span>
                    <span className="text-muted-foreground font-medium">vs last month</span>
                  </div>
                </div>
                <div className={`w-14 h-14 rounded-2xl ${stat.color} flex items-center justify-center ${stat.textColor} shadow-lg`}>
                  {stat.icon}
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Leads Chart */}
        <Card className="shadow-card">
          <CardHeader>
            <CardTitle className="flex items-center gap-3">
              <span className="w-10 h-10 rounded-xl gradient-bee flex items-center justify-center text-black">
                {Icons.chart}
              </span>
              Leads Over Time
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <AreaChart data={recentData}>
                <defs>
                  <linearGradient id="colorLeads" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="hsl(48, 100%, 50%)" stopOpacity={0.4}/>
                    <stop offset="95%" stopColor="hsl(48, 100%, 50%)" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" className="stroke-border" />
                <XAxis dataKey="date" className="text-muted-foreground" fontSize={12} fontWeight={600} />
                <YAxis className="text-muted-foreground" fontSize={12} fontWeight={600} />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: 'hsl(var(--card))', 
                    borderRadius: '12px', 
                    border: '2px solid hsl(var(--border))',
                    boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                    fontWeight: 600,
                    color: 'hsl(var(--foreground))'
                  }} 
                />
                <Area 
                  type="monotone" 
                  dataKey="leads_discovered" 
                  stroke="hsl(48, 100%, 45%)" 
                  strokeWidth={3}
                  fillOpacity={1} 
                  fill="url(#colorLeads)" 
                  name="Leads Discovered" 
                />
              </AreaChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Email Activity Chart */}
        <Card className="shadow-card">
          <CardHeader>
            <CardTitle className="flex items-center gap-3">
              <span className="w-10 h-10 rounded-xl bg-foreground flex items-center justify-center text-primary">
                {Icons.mail}
              </span>
              Email Activity
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={recentData}>
                <CartesianGrid strokeDasharray="3 3" className="stroke-border" />
                <XAxis dataKey="date" className="text-muted-foreground" fontSize={12} fontWeight={600} />
                <YAxis className="text-muted-foreground" fontSize={12} fontWeight={600} />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: 'hsl(var(--card))', 
                    borderRadius: '12px', 
                    border: '2px solid hsl(var(--border))',
                    boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                    fontWeight: 600,
                    color: 'hsl(var(--foreground))'
                  }} 
                />
                <Bar 
                  dataKey="emails_sent" 
                  fill="hsl(var(--foreground))" 
                  name="Emails Sent" 
                  radius={[6, 6, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Bottom Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Practice Type Distribution */}
        <Card className="shadow-card">
          <CardHeader>
            <CardTitle className="text-lg">Leads by Practice Type</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {Object.entries(analytics.leads_by_practice_type || {}).map(([type, count]) => {
                const total = Object.values(analytics.leads_by_practice_type || {}).reduce((a: any, b: any) => a + b, 0) as number
                const percentage = total > 0 ? ((count as number) / total * 100).toFixed(0) : 0
                const colors: Record<string, string> = {
                  private: 'from-emerald-400 to-emerald-500',
                  pe_funded: 'from-amber-400 to-amber-500',
                  physician_owned: 'from-sky-400 to-sky-500',
                }
                return (
                  <div key={type}>
                    <div className="flex justify-between text-sm mb-2">
                      <span className="font-bold text-foreground capitalize">{type.replace('_', ' ')}</span>
                      <span className="text-muted-foreground font-semibold">{count as number} ({percentage}%)</span>
                    </div>
                    <div className="h-3 bg-secondary rounded-full overflow-hidden">
                      <div 
                        className={`h-full bg-gradient-to-r ${colors[type] || 'from-gray-400 to-gray-500'} rounded-full transition-all duration-500`}
                        style={{ width: `${percentage}%` }}
                      ></div>
                    </div>
                  </div>
                )
              })}
            </div>
          </CardContent>
        </Card>

        {/* Status Distribution */}
        <Card className="shadow-card">
          <CardHeader>
            <CardTitle className="text-lg">Leads by Status</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {Object.entries(analytics.leads_by_status || {}).map(([status, count]) => {
                const total = Object.values(analytics.leads_by_status || {}).reduce((a: any, b: any) => a + b, 0) as number
                const percentage = total > 0 ? ((count as number) / total * 100).toFixed(0) : 0
                const colors: Record<string, string> = {
                  new: 'gradient-bee',
                  approved: 'bg-foreground',
                  skipped: 'bg-secondary',
                  contacted: 'bg-accent',
                }
                const textColors: Record<string, string> = {
                  new: 'text-black',
                  approved: 'text-primary',
                  skipped: 'text-muted-foreground',
                  contacted: 'text-accent-foreground',
                }
                return (
                  <div key={status} className="flex items-center gap-3">
                    <div className={`w-12 h-12 rounded-xl ${colors[status] || 'bg-secondary'} flex items-center justify-center ${textColors[status] || 'text-foreground'} font-bold`}>
                      {(count as number)}
                    </div>
                    <div className="flex-1">
                      <div className="flex justify-between text-sm mb-1">
                        <span className="font-bold text-foreground capitalize">{status}</span>
                        <span className="text-muted-foreground font-semibold">{percentage}%</span>
                      </div>
                      <div className="h-2 bg-secondary rounded-full overflow-hidden">
                        <div 
                          className={`h-full ${status === 'new' ? 'gradient-bee' : colors[status]} rounded-full transition-all duration-500`}
                          style={{ width: `${percentage}%` }}
                        ></div>
                      </div>
                    </div>
                  </div>
                )
              })}
            </div>
          </CardContent>
        </Card>

        {/* Quick Stats */}
        <Card className="shadow-card border-2 border-primary bg-gradient-to-br from-primary/10 to-accent/10">
          <CardHeader>
            <CardTitle className="text-lg">Performance Summary</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-6">
              <div className="text-center p-4 bg-card rounded-xl shadow-sm border border-border">
                <p className="text-5xl font-black text-foreground">{analytics.conversion_rate?.toFixed(1) || 0}%</p>
                <p className="text-sm text-muted-foreground mt-1 font-semibold">Conversion Rate</p>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="text-center p-4 bg-card rounded-xl shadow-sm border border-border">
                  <p className="text-2xl font-black text-foreground">{analytics.total_leads || 0}</p>
                  <p className="text-xs text-muted-foreground font-semibold">Total Leads</p>
                </div>
                <div className="text-center p-4 bg-card rounded-xl shadow-sm border border-border">
                  <p className="text-2xl font-black text-foreground">{analytics.total_emails_sent || 0}</p>
                  <p className="text-xs text-muted-foreground font-semibold">Emails Sent</p>
                </div>
              </div>
              <div className="p-4 bg-foreground rounded-xl shadow-lg">
                <div className="flex items-center gap-3">
                  <div className="w-12 h-12 rounded-xl gradient-bee flex items-center justify-center text-black">
                    {Icons.target}
                  </div>
                  <div>
                    <p className="font-bold text-primary">Goal: 200 leads/month</p>
                    <p className="text-sm text-primary/60 font-medium">
                      {((analytics.total_leads || 0) / 200 * 100).toFixed(0)}% achieved
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
