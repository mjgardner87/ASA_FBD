'use client';

import { useEffect, useState, useMemo } from 'react';

interface Command {
  id: string;
  title: string;
  subtitle?: string;
  icon?: string;
  action: () => void;
  keywords?: string[];
}

export default function CommandBar() {
  const [isOpen, setIsOpen] = useState(false);
  const [search, setSearch] = useState('');
  const [selectedIndex, setSelectedIndex] = useState(0);

  // Define available commands
  const commands: Command[] = useMemo(
    () => [
      {
        id: 'home',
        title: 'Go to Home',
        subtitle: 'Navigate to homepage',
        icon: '🏠',
        action: () => {
          window.location.href = '/';
        },
        keywords: ['home', 'dashboard', 'main'],
      },
      {
        id: 'features',
        title: 'View Features',
        subtitle: 'See platform capabilities',
        icon: '⚡',
        action: () => {
          document.getElementById('features')?.scrollIntoView({ behavior: 'smooth' });
          setIsOpen(false);
        },
        keywords: ['features', 'capabilities', 'what'],
      },
      {
        id: 'platform',
        title: 'Platform Overview',
        subtitle: 'Learn about the architecture',
        icon: '📊',
        action: () => {
          document.getElementById('platform')?.scrollIntoView({ behavior: 'smooth' });
          setIsOpen(false);
        },
        keywords: ['platform', 'architecture', 'services'],
      },
      {
        id: 'security',
        title: 'Security Information',
        subtitle: 'View security standards',
        icon: '🔒',
        action: () => {
          document.getElementById('security')?.scrollIntoView({ behavior: 'smooth' });
          setIsOpen(false);
        },
        keywords: ['security', 'compliance', 'classification'],
      },
      {
        id: 'docs',
        title: 'Documentation',
        subtitle: 'Read the documentation',
        icon: '📚',
        action: () => {
          alert('Documentation coming soon!');
          setIsOpen(false);
        },
        keywords: ['docs', 'documentation', 'help', 'guide'],
      },
      {
        id: 'api',
        title: 'API Reference',
        subtitle: 'Explore API endpoints',
        icon: '🔌',
        action: () => {
          alert('API Reference coming soon!');
          setIsOpen(false);
        },
        keywords: ['api', 'endpoints', 'integration'],
      },
      {
        id: 'support',
        title: 'Get Support',
        subtitle: 'Contact support team',
        icon: '💬',
        action: () => {
          alert('Support portal coming soon!');
          setIsOpen(false);
        },
        keywords: ['support', 'help', 'contact'],
      },
      {
        id: 'theme-light',
        title: 'Switch to Light Mode',
        subtitle: 'Change theme to light',
        icon: '☀️',
        action: () => {
          document.documentElement.classList.remove('dark');
          setIsOpen(false);
        },
        keywords: ['theme', 'light', 'appearance'],
      },
      {
        id: 'theme-dark',
        title: 'Switch to Dark Mode',
        subtitle: 'Change theme to dark',
        icon: '🌙',
        action: () => {
          document.documentElement.classList.add('dark');
          setIsOpen(false);
        },
        keywords: ['theme', 'dark', 'appearance'],
      },
    ],
    [],
  );

  // Filter commands based on search
  const filteredCommands = useMemo(() => {
    if (!search) return commands;

    const searchLower = search.toLowerCase();
    return commands.filter(
      (cmd) =>
        cmd.title.toLowerCase().includes(searchLower) ||
        cmd.subtitle?.toLowerCase().includes(searchLower) ||
        cmd.keywords?.some((keyword) => keyword.includes(searchLower)),
    );
  }, [search, commands]);

  // Handle keyboard shortcuts
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Cmd+K (Mac) or Ctrl+K (Windows/Linux)
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        setIsOpen((prev) => !prev);
        setSearch('');
        setSelectedIndex(0);
      }

      // Close on Escape
      if (e.key === 'Escape' && isOpen) {
        setIsOpen(false);
        setSearch('');
        setSelectedIndex(0);
      }

      // Navigate with arrow keys
      if (isOpen) {
        if (e.key === 'ArrowDown') {
          e.preventDefault();
          setSelectedIndex((prev) =>
            prev < filteredCommands.length - 1 ? prev + 1 : prev,
          );
        }
        if (e.key === 'ArrowUp') {
          e.preventDefault();
          setSelectedIndex((prev) => (prev > 0 ? prev - 1 : 0));
        }
        if (e.key === 'Enter' && filteredCommands[selectedIndex]) {
          e.preventDefault();
          filteredCommands[selectedIndex].action();
        }
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, filteredCommands, selectedIndex]);

  // Reset selected index when search changes
  useEffect(() => {
    setSelectedIndex(0);
  }, [search]);

  if (!isOpen) return null;

  return (
    <>
      {/* Backdrop */}
      <div
        className="fixed inset-0 bg-background/80 backdrop-blur-sm z-50 animate-fade-in"
        onClick={() => setIsOpen(false)}
      />

      {/* Command Bar */}
      <div className="fixed top-[20%] left-1/2 -translate-x-1/2 w-full max-w-2xl z-50 px-4 animate-fade-in-up">
        <div className="card overflow-hidden shadow-2xl border-2">
          {/* Search Input */}
          <div className="flex items-center gap-3 p-4 border-b">
            <span className="text-xl">🔍</span>
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Type a command or search..."
              className="flex-1 bg-transparent outline-none text-base placeholder:text-muted-foreground"
              autoFocus
            />
            <kbd className="px-2 py-1 text-xs font-mono bg-muted text-muted-foreground rounded border">
              ESC
            </kbd>
          </div>

          {/* Commands List */}
          <div className="max-h-[400px] overflow-y-auto">
            {filteredCommands.length === 0 ? (
              <div className="p-8 text-center text-muted-foreground">
                <p className="text-sm">No commands found</p>
                <p className="text-xs mt-1">Try a different search term</p>
              </div>
            ) : (
              <div className="p-2">
                {filteredCommands.map((command, index) => (
                  <button
                    key={command.id}
                    onClick={() => command.action()}
                    onMouseEnter={() => setSelectedIndex(index)}
                    className={`w-full flex items-center gap-3 p-3 rounded-md text-left transition-all ${
                      index === selectedIndex
                        ? 'bg-accent text-accent-foreground'
                        : 'hover:bg-accent/50'
                    }`}
                  >
                    <span className="text-2xl">{command.icon}</span>
                    <div className="flex-1 min-w-0">
                      <div className="text-sm font-medium truncate">
                        {command.title}
                      </div>
                      {command.subtitle && (
                        <div className="text-xs text-muted-foreground truncate">
                          {command.subtitle}
                        </div>
                      )}
                    </div>
                    {index === selectedIndex && (
                      <kbd className="px-2 py-1 text-xs font-mono bg-primary/10 text-primary rounded border border-primary/20">
                        ↵
                      </kbd>
                    )}
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Footer with hint */}
          <div className="flex items-center justify-between px-4 py-2 border-t bg-muted/30 text-xs text-muted-foreground">
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-1">
                <kbd className="px-1.5 py-0.5 font-mono bg-background rounded border text-[10px]">
                  ↑
                </kbd>
                <kbd className="px-1.5 py-0.5 font-mono bg-background rounded border text-[10px]">
                  ↓
                </kbd>
                <span className="ml-1">Navigate</span>
              </div>
              <div className="flex items-center gap-1">
                <kbd className="px-1.5 py-0.5 font-mono bg-background rounded border text-[10px]">
                  ↵
                </kbd>
                <span className="ml-1">Select</span>
              </div>
              <div className="flex items-center gap-1">
                <kbd className="px-1.5 py-0.5 font-mono bg-background rounded border text-[10px]">
                  ESC
                </kbd>
                <span className="ml-1">Close</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
