import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { searchAPI } from '@/lib/api'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

// Crisp SVG Icons
const Icons = {
  search: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="11" cy="11" r="8" />
      <path d="M21 21l-4.35-4.35" />
    </svg>
  ),
  rocket: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z" />
      <path d="M12 15l-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z" />
      <path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0" />
      <path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5" />
    </svg>
  ),
  target: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="10" />
      <circle cx="12" cy="12" r="6" />
      <circle cx="12" cy="12" r="2" />
    </svg>
  ),
  filter: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3" />
    </svg>
  ),
  star: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
    </svg>
  ),
  users: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" />
      <circle cx="9" cy="7" r="4" />
      <path d="M22 21v-2a4 4 0 0 0-3-3.87" />
      <path d="M16 3.13a4 4 0 0 1 0 7.75" />
    </svg>
  ),
  check: (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="20 6 9 17 4 12" />
    </svg>
  ),
  lightbulb: (
    <svg className="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5" />
      <path d="M9 18h6" />
      <path d="M10 22h4" />
    </svg>
  ),
}

export default function Discover() {
  const [keywords, setKeywords] = useState('Physician Assistant, Nurse Practitioner')
  const [locations, setLocations] = useState('nationwide')
  const [excludeRecruiters, setExcludeRecruiters] = useState(true)
  const [searchId, setSearchId] = useState<string | null>(null)

  const searchMutation = useMutation({
    mutationFn: (data: any) => searchAPI.create(data),
    onSuccess: (data) => {
      setSearchId(data.data.id)
    },
    onError: (error: any) => {
      alert(`Error: ${error.response?.data?.detail || error.message}`)
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    const keywordList = keywords.split(',').map(k => k.trim()).filter(k => k)
    const locationList = locations.split(',').map(l => l.trim()).filter(l => l)

    searchMutation.mutate({
      keywords: keywordList,
      locations: locationList.length > 0 ? locationList : ['nationwide'],
      filters: {
        excludeRecruiters,
        practiceTypes: ['private', 'pe_funded', 'physician_owned'],
      },
    })
  }

  return (
    <div className="space-y-8">
      {/* Hero Section */}
      <div className="relative overflow-hidden rounded-2xl gradient-hero p-8 md:p-12 border-4 border-primary">
        <div className="relative z-10">
          <span className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-primary text-primary-foreground text-sm font-bold mb-4">
            {Icons.search}
            Lead Discovery
          </span>
          <h1 className="text-3xl md:text-4xl font-bold mb-3 tracking-tight text-white dark:text-primary-foreground">
            Discover New <span className="text-primary">Hiring Leads</span>
          </h1>
          <p className="text-white/70 dark:text-primary-foreground/70 text-lg max-w-2xl">
            Search job boards to find private practices, PE-funded companies, and physician-owners 
            actively hiring PAs and NPs.
          </p>
        </div>
        {/* Decorative bee stripes */}
        <div className="absolute top-0 right-0 w-32 h-full opacity-10 bee-stripes"></div>
        <div className="absolute -bottom-20 -right-20 w-64 h-64 bg-primary/20 rounded-full blur-3xl"></div>
      </div>

      <div className="grid gap-8 lg:grid-cols-3">
        {/* Search Form */}
        <div className="lg:col-span-2">
          <Card className="shadow-card hover:shadow-card-hover transition-shadow duration-300">
            <CardHeader>
              <CardTitle className="flex items-center gap-3">
                <span className="w-10 h-10 rounded-xl gradient-bee flex items-center justify-center text-black">
                  {Icons.target}
                </span>
                Search Parameters
              </CardTitle>
              <CardDescription>
                Configure your search to find the best hiring opportunities
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSubmit} className="space-y-6">
                <div>
                  <label htmlFor="keywords" className="block text-sm font-bold text-foreground mb-2">
                    Keywords
                  </label>
                  <input
                    id="keywords"
                    type="text"
                    value={keywords}
                    onChange={(e) => setKeywords(e.target.value)}
                    className="w-full px-4 py-3.5 rounded-xl border-2 border-border bg-card text-foreground focus:border-primary focus:ring-4 focus:ring-primary/20 transition-all font-medium"
                    placeholder="Physician Assistant, Nurse Practitioner"
                  />
                  <p className="mt-2 text-sm text-muted-foreground">
                    Separate multiple keywords with commas
                  </p>
                </div>

                <div>
                  <label htmlFor="locations" className="block text-sm font-bold text-foreground mb-2">
                    Locations
                  </label>
                  <input
                    id="locations"
                    type="text"
                    value={locations}
                    onChange={(e) => setLocations(e.target.value)}
                    className="w-full px-4 py-3.5 rounded-xl border-2 border-border bg-card text-foreground focus:border-primary focus:ring-4 focus:ring-primary/20 transition-all font-medium"
                    placeholder="nationwide"
                  />
                  <p className="mt-2 text-sm text-muted-foreground">
                    Use "nationwide" for all locations, or specify cities/states
                  </p>
                </div>

                <div className="flex items-center gap-4 p-4 rounded-xl bg-secondary border-2 border-border">
                  <input
                    id="exclude-recruiters"
                    type="checkbox"
                    checked={excludeRecruiters}
                    onChange={(e) => setExcludeRecruiters(e.target.checked)}
                    className="w-5 h-5 rounded border-2 border-border text-primary focus:ring-primary focus:ring-offset-0 bg-card"
                  />
                  <label htmlFor="exclude-recruiters" className="text-sm font-semibold text-foreground">
                    Exclude recruiters and staffing agencies
                  </label>
                </div>

                <Button 
                  type="submit" 
                  disabled={searchMutation.isPending}
                  className="w-full py-6"
                >
                  {searchMutation.isPending ? (
                    <span className="flex items-center gap-2">
                      <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                      </svg>
                      Searching...
                    </span>
                  ) : (
                    <span className="flex items-center gap-2">
                      {Icons.rocket}
                      Start Search
                    </span>
                  )}
                </Button>
              </form>
            </CardContent>
          </Card>
        </div>

        {/* Status Panel */}
        <div className="space-y-6">
          {searchId && (
            <Card className="border-2 border-primary shadow-bee bg-primary/10">
              <CardContent className="pt-6">
                <div className="flex items-start gap-3">
                  <div className="w-12 h-12 rounded-xl gradient-bee flex items-center justify-center text-black">
                    {Icons.check}
                  </div>
                  <div>
                    <h3 className="font-bold text-foreground">Search Started!</h3>
                    <p className="text-sm text-muted-foreground mt-1">
                      Your search is running in the background.
                    </p>
                    <p className="text-xs text-muted-foreground mt-2 font-mono bg-secondary px-2 py-1 rounded">
                      ID: {searchId.slice(0, 8)}...
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}

          <Card className="shadow-card">
            <CardHeader>
              <CardTitle className="text-lg">How It Works</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {[
                { step: '1', title: 'Search', desc: 'We scan job boards for PA/NP positions', icon: Icons.search },
                { step: '2', title: 'Filter', desc: 'Remove recruiters, keep direct employers', icon: Icons.filter },
                { step: '3', title: 'Rank', desc: 'Score leads by urgency and potential', icon: Icons.star },
                { step: '4', title: 'Extract', desc: 'Find decision-maker contacts', icon: Icons.users },
              ].map((item, i) => (
                <div key={i} className="flex items-start gap-3">
                  <div className="w-10 h-10 rounded-xl gradient-bee flex items-center justify-center text-black font-bold shrink-0">
                    {item.step}
                  </div>
                  <div>
                    <h4 className="font-bold text-sm text-foreground">{item.title}</h4>
                    <p className="text-xs text-muted-foreground">{item.desc}</p>
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card className="shadow-card bg-gradient-to-br from-primary/10 to-accent/10">
            <CardContent className="pt-6">
              <div className="text-center">
                <div className="w-14 h-14 rounded-2xl gradient-bee flex items-center justify-center mx-auto text-black">
                  {Icons.lightbulb}
                </div>
                <h3 className="font-bold mt-3 text-foreground">Pro Tip</h3>
                <p className="text-sm text-muted-foreground mt-2">
                  Start with "nationwide" to get the most leads, then filter by location in the dashboard.
                </p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
