import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { leadsAPI, approvalAPI } from '@/lib/api'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'

// Crisp SVG Icons
const Icons = {
  check: (
    <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="20 6 9 17 4 12" />
    </svg>
  ),
  skip: (
    <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <polygon points="5 4 15 12 5 20 5 4" />
      <line x1="19" y1="5" x2="19" y2="19" />
    </svg>
  ),
  building: (
    <svg className="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M6 22V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v18Z" />
      <path d="M6 12H4a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h2" />
      <path d="M18 9h2a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-2" />
      <path d="M10 6h4" />
      <path d="M10 10h4" />
      <path d="M10 14h4" />
      <path d="M10 18h4" />
    </svg>
  ),
  user: (
    <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2" />
      <circle cx="12" cy="7" r="4" />
    </svg>
  ),
  clipboard: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2" />
      <rect x="8" y="2" width="8" height="4" rx="1" ry="1" />
    </svg>
  ),
  sparkle: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M12 3v18" />
      <path d="m18.5 8.5-13 7" />
      <path d="m5.5 8.5 13 7" />
    </svg>
  ),
  mail: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <rect width="20" height="16" x="2" y="4" rx="2" />
      <path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7" />
    </svg>
  ),
  search: (
    <svg className="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="11" cy="11" r="8" />
      <path d="M21 21l-4.35-4.35" />
    </svg>
  ),
}

export default function Dashboard() {
  const [page, setPage] = useState(1)
  const [statusFilter, setStatusFilter] = useState<string>('')
  const queryClient = useQueryClient()

  const { data, isLoading } = useQuery({
    queryKey: ['leads', page, statusFilter],
    queryFn: () => leadsAPI.list({ page, page_size: 20, status: statusFilter || undefined }),
  })

  const approveMutation = useMutation({
    mutationFn: (id: string) => approvalAPI.approve(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['leads'] })
    },
  })

  const skipMutation = useMutation({
    mutationFn: (id: string) => approvalAPI.skip(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['leads'] })
    },
  })

  const leads = data?.data?.items || []
  const total = data?.data?.total || 0
  const pages = data?.data?.pages || 1

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'new': return 'bg-primary text-primary-foreground'
      case 'approved': return 'bg-foreground text-primary'
      case 'skipped': return 'bg-secondary text-muted-foreground'
      case 'contacted': return 'bg-accent text-accent-foreground'
      default: return 'bg-secondary text-muted-foreground'
    }
  }

  const getPracticeTypeColor = (type: string) => {
    switch (type) {
      case 'private': return 'bg-emerald-500/20 text-emerald-700 dark:text-emerald-400 border-emerald-500/30'
      case 'pe_funded': return 'bg-amber-500/20 text-amber-700 dark:text-amber-400 border-amber-500/30'
      case 'physician_owned': return 'bg-sky-500/20 text-sky-700 dark:text-sky-400 border-sky-500/30'
      default: return 'bg-secondary text-muted-foreground border-border'
    }
  }

  const getScoreColor = (score: number) => {
    if (score >= 70) return 'bg-primary text-primary-foreground'
    if (score >= 40) return 'bg-primary/30 text-foreground'
    return 'bg-secondary text-muted-foreground'
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-foreground tracking-tight">Leads Dashboard</h1>
          <p className="mt-1 text-muted-foreground">
            Review and manage discovered hiring leads
          </p>
        </div>
        
        <div className="flex items-center gap-3">
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-4 py-2.5 rounded-xl border-2 border-border bg-card text-foreground focus:border-primary focus:ring-4 focus:ring-primary/20 transition-all text-sm font-semibold"
          >
            <option value="">All Statuses</option>
            <option value="new">🆕 New</option>
            <option value="approved">✅ Approved</option>
            <option value="skipped">⏭️ Skipped</option>
            <option value="contacted">📧 Contacted</option>
          </select>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: 'Total Leads', value: total, icon: Icons.clipboard, color: 'gradient-bee', textColor: 'text-black' },
          { label: 'New', value: leads.filter((l: any) => l.status === 'new').length, icon: Icons.sparkle, color: 'bg-primary/20', textColor: 'text-foreground' },
          { label: 'Approved', value: leads.filter((l: any) => l.status === 'approved').length, icon: Icons.check, color: 'bg-foreground', textColor: 'text-primary' },
          { label: 'Contacted', value: leads.filter((l: any) => l.status === 'contacted').length, icon: Icons.mail, color: 'bg-accent', textColor: 'text-accent-foreground' },
        ].map((stat, i) => (
          <Card key={i} className="shadow-card overflow-hidden">
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-muted-foreground font-medium">{stat.label}</p>
                  <p className="text-3xl font-bold mt-1 text-foreground">{stat.value}</p>
                </div>
                <div className={`w-12 h-12 rounded-xl ${stat.color} flex items-center justify-center ${stat.textColor}`}>
                  {stat.icon}
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Leads List */}
      {isLoading ? (
        <div className="flex items-center justify-center py-20">
          <div className="flex flex-col items-center gap-4">
            <div className="w-14 h-14 rounded-xl gradient-bee flex items-center justify-center animate-pulse">
              <svg className="animate-spin h-6 w-6 text-black" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
              </svg>
            </div>
            <p className="text-muted-foreground font-medium">Loading leads...</p>
          </div>
        </div>
      ) : leads.length === 0 ? (
        <Card className="shadow-card">
          <CardContent className="py-20">
            <div className="text-center">
              <div className="w-20 h-20 rounded-2xl gradient-bee flex items-center justify-center mx-auto mb-4 text-black">
                {Icons.search}
              </div>
              <h3 className="text-xl font-bold text-foreground">No leads found</h3>
              <p className="text-muted-foreground mt-2 max-w-sm mx-auto">
                Start a new search in the Discover tab to find hiring opportunities.
              </p>
              <Button className="mt-6">
                Go to Discover →
              </Button>
            </div>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-4">
          {leads.map((lead: any) => (
            <Card key={lead.id} className="shadow-card hover:shadow-card-hover hover:border-primary/50 transition-all duration-300 overflow-hidden group">
              <CardContent className="p-0">
                <div className="flex flex-col md:flex-row">
                  {/* Score indicator */}
                  <div className={`md:w-24 p-4 flex md:flex-col items-center justify-center gap-2 ${getScoreColor(lead.urgency_score)}`}>
                    <span className="text-3xl font-black">{lead.urgency_score}</span>
                    <span className="text-xs font-bold uppercase tracking-wider">Score</span>
                  </div>
                  
                  {/* Main content */}
                  <div className="flex-1 p-5">
                    <div className="flex flex-col md:flex-row md:items-start md:justify-between gap-4">
                      <div className="flex-1">
                        <div className="flex items-start gap-4">
                          <div className="w-14 h-14 rounded-xl bg-secondary flex items-center justify-center text-muted-foreground shrink-0">
                            {Icons.building}
                          </div>
                          <div>
                            <h3 className="font-bold text-lg text-foreground group-hover:text-primary transition-colors">
                              {lead.practice_name}
                            </h3>
                            <p className="text-muted-foreground text-sm font-medium">
                              {lead.location_city}, {lead.location_state} • {lead.role_title}
                            </p>
                            <div className="flex flex-wrap gap-2 mt-3">
                              <span className={`px-3 py-1 rounded-full text-xs font-bold border ${getPracticeTypeColor(lead.practice_type)}`}>
                                {lead.practice_type?.replace('_', ' ')}
                              </span>
                              <span className={`px-3 py-1 rounded-full text-xs font-bold ${getStatusColor(lead.status)}`}>
                                {lead.status}
                              </span>
                            </div>
                          </div>
                        </div>
                        
                        {lead.contacts && lead.contacts.length > 0 && (
                          <div className="mt-4 ml-18">
                            <p className="text-xs font-bold text-muted-foreground uppercase tracking-wider mb-2">
                              Contacts
                            </p>
                            <div className="flex flex-wrap gap-2">
                              {lead.contacts.map((contact: any) => (
                                <div key={contact.id} className="flex items-center gap-2 px-3 py-2 rounded-lg bg-secondary text-sm border border-border">
                                  <span className="w-6 h-6 rounded-full gradient-bee flex items-center justify-center text-black">
                                    {Icons.user}
                                  </span>
                                  <span className="font-semibold text-foreground">{contact.name}</span>
                                  {contact.email && (
                                    <span className="text-muted-foreground">• {contact.email}</span>
                                  )}
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                      
                      {/* Actions */}
                      {lead.status === 'new' && (
                        <div className="flex md:flex-col gap-2 shrink-0">
                          <Button
                            size="sm"
                            onClick={() => approveMutation.mutate(lead.id)}
                            disabled={approveMutation.isPending}
                          >
                            {Icons.check}
                            <span className="ml-1">Approve</span>
                          </Button>
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => skipMutation.mutate(lead.id)}
                            disabled={skipMutation.isPending}
                          >
                            {Icons.skip}
                            <span className="ml-1">Skip</span>
                          </Button>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {/* Pagination */}
      {pages > 1 && (
        <div className="flex justify-center items-center gap-2">
          <Button
            variant="outline"
            onClick={() => setPage(p => Math.max(1, p - 1))}
            disabled={page === 1}
          >
            ← Previous
          </Button>
          <div className="flex items-center gap-1">
            {Array.from({ length: Math.min(5, pages) }, (_, i) => {
              const pageNum = i + 1
              return (
                <button
                  key={pageNum}
                  onClick={() => setPage(pageNum)}
                  className={`w-10 h-10 rounded-xl text-sm font-bold transition-all ${
                    page === pageNum 
                      ? 'gradient-bee text-black' 
                      : 'hover:bg-secondary text-foreground'
                  }`}
                >
                  {pageNum}
                </button>
              )
            })}
            {pages > 5 && <span className="px-2 text-muted-foreground">...</span>}
          </div>
          <Button
            variant="outline"
            onClick={() => setPage(p => Math.min(pages, p + 1))}
            disabled={page === pages}
          >
            Next →
          </Button>
        </div>
      )}
    </div>
  )
}
