# ASDEFCON Web Application

Next.js frontend for the ASDEFCON Digital Contract Assembly Platform.

## Overview

Professional web application for Defence personnel to assemble compliant contracts with AI assistance.

## Features

- **Contract Workspace**: Three-panel layout for efficient contract assembly
- **Clause Library**: Searchable, filterable clause repository
- **Dependency Visualization**: React Flow graphs showing clause relationships
- **Real-time Collaboration**: Comments, reviews, and approval workflows
- **AI Recommendations**: Intelligent clause suggestions
- **Compliance Dashboard**: Real-time validation and issue tracking

## Tech Stack

- **Framework**: Next.js 15 (App Router)
- **UI**: React 18, TypeScript 5.6
- **Styling**: Tailwind CSS + shadcn/ui
- **State**: Zustand + TanStack Query
- **Visualization**: React Flow
- **Validation**: Zod + React Hook Form

## Quick Start

```bash
# Install dependencies
npm install

# Set up environment
cp .env.example .env.local

# Start development server
npm run dev
```

Access at http://localhost:3000

## Project Structure

```
src/
├── app/                    # Next.js App Router
│   ├── (auth)/            # Authentication pages
│   ├── (dashboard)/       # Main application
│   │   ├── contracts/     # Contract management
│   │   ├── clauses/       # Clause library
│   │   ├── templates/     # Templates
│   │   └── compliance/    # Compliance dashboard
│   ├── api/               # API routes (if needed)
│   └── layout.tsx         # Root layout
├── components/            # React components
│   ├── ui/               # shadcn/ui components
│   ├── contract/         # Contract-specific
│   ├── clause/           # Clause-specific
│   ├── collaboration/    # Comments, reviews
│   └── layout/           # Layout components
├── lib/                  # Utilities
│   ├── api/             # API clients
│   ├── auth/            # Authentication
│   ├── hooks/           # Custom hooks
│   └── utils/           # Utility functions
├── stores/              # Zustand stores
└── types/               # TypeScript types
```

## Key Components

### Contract Workspace
Three-panel layout:
- **Left**: Clause library with search and filters
- **Center**: Contract assembly canvas
- **Right**: Validation and details panel

### Dependency Graph
React Flow visualization showing:
- Clause dependencies (REQUIRES, CONFLICTS_WITH)
- Interactive node selection
- Zoom and pan navigation

### Validation Dashboard
Real-time compliance checking:
- Error and warning display
- Rule details
- Resolution guidance

## Development

### Commands

```bash
npm run dev          # Start dev server
npm run build        # Build for production
npm run start        # Start production server
npm run lint         # Lint code
npm run type-check   # Type check
npm run format       # Format code
npm test             # Run tests
npm run test:e2e     # Run E2E tests
```

### Code Style

- TypeScript strict mode
- Component composition over inheritance
- Custom hooks for reusable logic
- Zod schemas for validation
- TanStack Query for server state

## API Integration

The app communicates with backend services via:

1. **API Routes**: Next.js rewrites proxy to services
2. **Generated Clients**: From OpenAPI specs
3. **TanStack Query**: For caching and state management

Example:
```typescript
import { useQuery } from '@tanstack/react-query';
import { getDocument } from '@/lib/api/document-client';

function DocumentView({ id }: { id: string }) {
  const { data, isLoading } = useQuery({
    queryKey: ['document', id],
    queryFn: () => getDocument(id),
  });

  if (isLoading) return <LoadingSpinner />;
  return <DocumentDetails document={data} />;
}
```

## Styling

### Theme

ASDEFCON brand colors (professional blue palette):
- Primary: `#2C5F8D`
- Secondary: `#5A7C9B`
- 8px grid spacing system

### Components

Built with shadcn/ui:
- Consistent design system
- Accessible components
- Customizable with Tailwind

## State Management

### Server State (TanStack Query)
- API data caching
- Automatic refetching
- Optimistic updates

### Client State (Zustand)
- UI state (sidebar, modals)
- User preferences
- Draft contract state

## Testing

```bash
# Unit tests (Jest)
npm test

# E2E tests (Playwright)
npm run test:e2e
```

## Deployment

### Railway

```bash
railway up
```

### Docker

```bash
docker build -t asdefcon-web .
docker run -p 3000:3000 asdefcon-web
```

## Environment Variables

See `.env.example` for all configuration options.

## Performance

- Server Components by default
- Client Components only when needed
- Image optimization
- Route prefetching
- Code splitting

## Security

- JWT authentication
- CSRF protection
- XSS prevention
- Security headers
- Input sanitization

## Accessibility

- WCAG 2.1 AA compliant
- Keyboard navigation
- Screen reader support
- Focus management

## License

MIT
