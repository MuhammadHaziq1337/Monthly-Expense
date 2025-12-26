# Budget Tracker Frontend

Production-ready Next.js frontend for personal finance tracking.

## Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Authentication**: Supabase Auth
- **Styling**: Tailwind CSS
- **Charts**: Recharts
- **Forms**: React Hook Form + Zod
- **Icons**: Lucide React

## Project Structure

```
src/
├── app/
│   ├── auth/           # Login, Signup pages
│   ├── dashboard/      # Main dashboard
│   ├── transactions/   # Transaction management
│   ├── budgets/        # Budget tracking
│   ├── categories/     # Category management
│   └── analytics/      # Reports & charts
├── components/
│   ├── ui/             # Reusable UI components
│   ├── layout/         # Sidebar, Header
│   ├── charts/         # Chart components
│   └── forms/          # Form components
├── lib/
│   ├── supabase/       # Supabase clients
│   ├── api.ts          # API client
│   └── utils.ts        # Utilities
└── types/              # TypeScript types
```

## Setup

### 1. Install Dependencies

```bash
npm install
```

### 2. Configure Environment

```bash
cp .env.example .env.local
```

Edit `.env.local`:

```
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

### 3. Run Development Server

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## Pages

| Route | Description |
|-------|-------------|
| `/` | Landing page |
| `/auth/login` | Sign in |
| `/auth/signup` | Create account |
| `/dashboard` | Financial overview |
| `/transactions` | Manage transactions |
| `/budgets` | Set monthly budgets |
| `/categories` | Manage categories |
| `/analytics` | Reports & trends |

## Features

- Dark theme with glass morphism design
- Responsive layout with collapsible sidebar
- Real-time budget tracking with progress bars
- Interactive charts (line, pie)
- Pagination and filtering
- Modal forms for CRUD operations
- Loading skeletons
- Empty states

## Design System

### Colors

- Primary: Indigo (#6366f1)
- Accent: Green (#22c55e)
- Destructive: Red (#ef4444)
- Warning: Amber (#f59e0b)

### Typography

- Display: Space Grotesk
- Body: DM Sans

## Production Build

```bash
npm run build
npm start
```

## Deployment

Deploy to Vercel:

```bash
vercel
```

Set environment variables in Vercel dashboard.
