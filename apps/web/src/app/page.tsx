export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-background via-background to-muted/20">
      {/* Navigation */}
      <nav className="glass border-b sticky top-0 z-50">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 rounded-lg bg-gradient-to-br from-primary to-primary/60 flex items-center justify-center">
                <span className="text-white font-bold text-sm">A</span>
              </div>
              <span className="text-lg font-semibold tracking-tight">
                ASDEFCON
              </span>
            </div>
            <div className="hidden md:flex items-center space-x-6">
              <button className="flex items-center gap-2 px-3 py-1.5 rounded-md border border-input bg-background text-sm text-muted-foreground hover:bg-accent hover:text-accent-foreground transition-colors group">
                <span className="text-xs">🔍</span>
                <span>Search</span>
                <kbd className="px-1.5 py-0.5 text-xs font-mono bg-muted text-muted-foreground rounded border group-hover:bg-background transition-colors">
                  ⌘K
                </kbd>
              </button>
              <a
                href="#features"
                className="text-sm font-medium text-muted-foreground hover:text-foreground transition-colors"
              >
                Features
              </a>
              <a
                href="#platform"
                className="text-sm font-medium text-muted-foreground hover:text-foreground transition-colors"
              >
                Platform
              </a>
              <a
                href="#security"
                className="text-sm font-medium text-muted-foreground hover:text-foreground transition-colors"
              >
                Security
              </a>
              <button className="btn-primary px-4 py-2">Get Started</button>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <main className="container mx-auto px-6 py-24">
        <div className="max-w-5xl mx-auto">
          {/* Hero Content */}
          <div className="text-center space-y-8 mb-16 stagger-fade-in">
            <div className="inline-flex items-center px-4 py-2 rounded-full bg-primary/10 border border-primary/20 text-sm font-medium text-primary">
              <span className="inline-block w-2 h-2 rounded-full bg-primary mr-2 animate-pulse"></span>
              Digital Contract Assembly Platform
            </div>

            <h1 className="text-5xl md:text-7xl font-bold tracking-tight">
              <span className="text-gradient">ASDEFCON</span>
              <br />
              <span className="text-foreground">Defence Contracting</span>
              <br />
              <span className="text-muted-foreground text-3xl md:text-5xl">
                Reimagined
              </span>
            </h1>

            <p className="text-xl text-muted-foreground max-w-2xl mx-auto leading-relaxed">
              Streamline contract management for Australian Defence with
              AI-powered analysis, intelligent workflows, and enterprise-grade
              security.
            </p>

            <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
              <button className="btn-primary px-6 py-3 text-base">
                Start Building
                <svg
                  className="ml-2 w-4 h-4"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M13 7l5 5m0 0l-5 5m5-5H6"
                  />
                </svg>
              </button>
              <button className="btn-secondary px-6 py-3 text-base">
                View Documentation
              </button>
            </div>
          </div>

          {/* Feature Cards */}
          <div
            id="features"
            className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-16"
          >
            {[
              {
                title: 'AI-Powered Analysis',
                description:
                  'Advanced Claude AI integration for intelligent contract analysis and clause extraction',
                icon: '🤖',
              },
              {
                title: 'Intelligent Workflows',
                description:
                  'Streamlined processes with real-time collaboration and automated compliance checks',
                icon: '⚡',
              },
              {
                title: 'Enterprise Security',
                description:
                  'Military-grade security with role-based access control and audit trails',
                icon: '🔒',
              },
            ].map((feature, index) => (
              <div
                key={index}
                className="card p-6 hover:shadow-lg transition-all duration-300 hover:-translate-y-1 group"
              >
                <div className="text-4xl mb-4 group-hover:scale-110 transition-transform">
                  {feature.icon}
                </div>
                <h3 className="text-lg font-semibold mb-2">{feature.title}</h3>
                <p className="text-sm text-muted-foreground leading-relaxed">
                  {feature.description}
                </p>
              </div>
            ))}
          </div>

          {/* Platform Overview */}
          <div
            id="platform"
            className="card p-8 md:p-12 mb-16 bg-gradient-to-br from-primary/5 to-primary/10 border-primary/20"
          >
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8 items-center">
              <div className="space-y-4">
                <h2 className="text-3xl font-bold tracking-tight">
                  Built for Scale
                </h2>
                <p className="text-muted-foreground leading-relaxed">
                  Modern microservices architecture designed for the demands of
                  defence contracting. From clause management to compliance
                  tracking, every service is built with security and
                  performance in mind.
                </p>
                <div className="space-y-3 pt-4">
                  {[
                    'Document Service',
                    'Clause Service',
                    'Compliance Service',
                    'Export Service',
                    'Collaboration Service',
                  ].map((service, index) => (
                    <div
                      key={index}
                      className="flex items-center space-x-3 text-sm"
                    >
                      <div className="w-1.5 h-1.5 rounded-full bg-primary"></div>
                      <span className="font-medium">{service}</span>
                    </div>
                  ))}
                </div>
              </div>
              <div className="relative">
                <div className="aspect-square rounded-lg bg-gradient-to-br from-primary/20 to-primary/5 border border-primary/20 flex items-center justify-center">
                  <div className="text-6xl">📊</div>
                </div>
              </div>
            </div>
          </div>

          {/* Security Section */}
          <div id="security" className="text-center space-y-6">
            <h2 className="text-3xl font-bold tracking-tight">
              Security First
            </h2>
            <p className="text-muted-foreground max-w-2xl mx-auto">
              Built with defence-grade security standards. Every interaction is
              logged, encrypted, and monitored.
            </p>
            <div className="flex flex-wrap justify-center gap-4 pt-4">
              {['OFFICIAL', 'PROTECTED', 'SECRET', 'TOP SECRET'].map(
                (level, index) => (
                  <div
                    key={index}
                    className="px-4 py-2 rounded-md border text-sm font-medium"
                    style={{
                      borderColor:
                        index === 0
                          ? '#10B981'
                          : index === 1
                            ? '#F59E0B'
                            : index === 2
                              ? '#EF4444'
                              : '#7C3AED',
                      color:
                        index === 0
                          ? '#10B981'
                          : index === 1
                            ? '#F59E0B'
                            : index === 2
                              ? '#EF4444'
                              : '#7C3AED',
                    }}
                  >
                    {level}
                  </div>
                ),
              )}
            </div>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t mt-24">
        <div className="container mx-auto px-6 py-8">
          <div className="flex flex-col md:flex-row justify-between items-center gap-4">
            <p className="text-sm text-muted-foreground">
              © 2024 ASDEFCON Platform. Built for Australian Defence.
            </p>
            <div className="flex gap-6">
              <a
                href="#"
                className="text-sm text-muted-foreground hover:text-foreground transition-colors"
              >
                Documentation
              </a>
              <a
                href="#"
                className="text-sm text-muted-foreground hover:text-foreground transition-colors"
              >
                API
              </a>
              <a
                href="#"
                className="text-sm text-muted-foreground hover:text-foreground transition-colors"
              >
                Support
              </a>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}
